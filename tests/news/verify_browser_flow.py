"""浏览器验收：真实官网构建入口 → 独立生成列表 → 新标签页详情，全程不访问线上。

先执行 pnpm build，再用工作区指定 Python 运行本文件。依赖已有 Playwright 与本机
Chrome；不安装浏览器或前端依赖。官网域名请求映射到本地 build/ 和临时资讯发布目录，
所有其他请求阻断；测试结束关闭浏览器、HTTP 内容源并删除临时发布数据。
"""

import base64
import json
import shutil
from pathlib import Path
import unittest
from urllib.parse import unquote, urlsplit

from playwright.sync_api import sync_playwright
import test_sync_news as fixtures


class BrowserFlowTests(unittest.TestCase):
    """在真实 Chrome 中检验入口、交互和静态降级，资源来自实际同步器生成的快照。"""

    @classmethod
    def setUpClass(cls):
        """准备独立内容源及两篇可筛选文章，真实生成发布快照；启动已有 Chrome。"""
        cls.build = Path(__file__).resolve().parents[2] / 'build'
        if not (cls.build / 'zh/index.html').is_file():
            raise RuntimeError('请先构建中英文官网')
        cls.fixture = fixtures.NewsSyncTests()
        cls.fixture.setUp()
        cls.addClassCleanup(cls.fixture.tearDown)
        # 单像素 PNG 是合法图片，浏览器必须实际解码，不能仅断言 URL 字符串正确。
        png = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRZkAAAAASUVORK5CYII=')
        for name in ('image.png', 'background.png'):
            cls.fixture.resources['/' + name] = (png, 'image/png')
        cls.fixture.feed['items'][0].update(tags=['制造', 'AI', '客户案例'], _section='案例')
        cls.fixture.feed['items'][1].update(tags=['企业管理'], _section='观点')
        cls.fixture.save_feed()
        cls.fixture.build_publish()
        # 在临时副本中走正式案例投影，与部署后的 HTML 一致；原始构建目录不被测试改写。
        from cases_projection import prepare_case_pages, case_page_transaction
        cls.case_site = cls.fixture.root / 'case-site'
        for name in ('cases.html', 'zh/cases.html'):
            target = cls.case_site / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(cls.build / name, target)
        with case_page_transaction(prepare_case_pages(cls.case_site, cls.fixture.root / 'live', 'https://official.example')):
            pass
        cls.playwright = sync_playwright().start()
        cls.addClassCleanup(cls.playwright.stop)
        cls.browser = cls.playwright.chromium.launch(channel='chrome', headless=True)
        cls.addClassCleanup(cls.browser.close)

    def setUp(self):
        """每例独立浏览器上下文，隔离存储和计时器；只允许映射后的本地网页及资源。"""
        self.context = self.browser.new_context(viewport={'width': 1440, 'height': 1000})
        self.addCleanup(self.context.close)
        # 明确英文偏好，使 / 真正检查英文首页，避免默认跳转 /zh 后误报两种语言均已验证。
        self.context.add_init_script("if (location.origin === 'https://official.example') localStorage.setItem('jitai-preferred-language', 'en')")
        self.missing = []
        self.errors = []
        self.context.route('**/*', self.serve_local)
        self.context.on('page', lambda page: page.on('pageerror', lambda error: self.errors.append(str(error))))
        self.page = self.context.new_page()

    def serve_local(self, route):
        """将官网请求路由到真实构建或发布产物，其他域名拒绝；模拟 nginx 的 .html/目录查找。"""
        parsed = urlsplit(route.request.url)
        if parsed.netloc != 'official.example':
            route.abort(); return
        path = unquote(parsed.path)
        if path.startswith('/zh/news/'):
            target = self.fixture.root / 'live' / path.removeprefix('/zh/news/')
        elif path.rstrip('/') in ('/cases', '/zh/cases'):
            target = self.case_site / path.strip('/')
        else:
            target = self.build / path.lstrip('/')
        candidates = [target, target.with_name(target.name + '.html'), target / 'index.html']
        match = next((candidate for candidate in candidates if candidate.is_file()), None)
        if match:
            route.fulfill(path=str(match))
        else:
            self.missing.append(path)
            route.fulfill(status=404, body='Not found')

    def assert_clean(self):
        """所有官网内资源必须可读取，增强脚本不能产生未捕获异常。"""
        self.assertEqual(self.missing, [])
        self.assertEqual(self.errors, [])

    def test_home_navigation_list_and_new_tab_detail(self):
        """中英文官网均有资讯入口，点击进入列表，再点击文章在新标签页打开官网镜像。"""
        for home in ('/', '/zh/'):
            self.page.goto('https://official.example' + home)
            self.assertEqual(self.page.locator('html').get_attribute('lang'), 'en' if home == '/' else 'zh')
            link = self.page.locator('.site-header a[href="/zh/news/"]')
            self.assertEqual(link.count(), 1)
            self.assertEqual(self.page.locator('.site-footer a[href="/zh/news/"]').count(), 1)
            link.click()
            self.page.locator('#cards .cover').first.wait_for()
            self.assertEqual(self.page.url, 'https://official.example/zh/news/')
            with self.page.expect_popup() as opened:
                self.page.locator('#cards a.article-link').first.click()
            article = opened.value
            article.wait_for_load_state()
            self.assertEqual(article.url, 'https://official.example/zh/news/articles/one/')
            self.assertIn('原始正文不重排', article.locator('article').inner_text())
            self.assertTrue(article.locator('img').evaluate_all('(imgs) => imgs.every(img => img.complete && img.naturalWidth > 0)'))
            self.assertEqual(article.locator('link[rel="canonical"]').get_attribute('href'), article.url)
            article.close()
        self.assert_clean()

    def test_cases_route_remains_available_without_whitepaper_entry(self):
        """白皮书暂时下线后案例导航仍可用，且只显示标签包含“案例”的文章。"""
        self.page.goto('https://official.example/zh/')
        self.assertEqual(self.page.locator('a[href*="whitepaper"]').count(), 0)
        # 旧案例库保留兼容地址，顶级导航已改为应用栏目。
        self.page.goto('https://official.example/zh/cases')
        # 占位也复用推荐位样式；必须等真实数据完成后再断言正文，不能把骨架当成案例。
        self.page.locator('.case-library[aria-busy="false"] .case-feature').wait_for()
        self.assertEqual(self.page.locator('.case-feature').count(), 1)
        self.assertEqual(self.page.locator('.case-row').count(), 0)
        self.assertIn('文章', self.page.locator('.case-feature').inner_text())
        self.page.locator('.site-header a[href="/zh/news/"]').click()
        self.assertEqual(self.page.url, 'https://official.example/zh/news/')
        self.assert_clean()

    def test_deferred_image_loads_official_copy_only_after_author_interaction(self):
        """真实生成与 Chrome 验证：镜像图首屏不请求，作者按钮激活后从官网加载并解码。"""
        from io import BytesIO
        from PIL import Image
        from bs4 import BeautifulSoup
        source = fixtures.NewsSyncTests()
        source.setUp()
        self.addCleanup(source.tearDown)
        picture = BytesIO()
        Image.new('RGB', (2, 2), (20, 80, 160)).save(picture, format='PNG')
        source.resources['/zoom.png'] = (picture.getvalue(), 'image/png')
        body, kind = source.resources['/one.html']
        source.resources['/one.html'] = (body.replace(b'</article>',
            b'<button id="open-zoom" onclick="const image=document.getElementById(\'zoom\');image.hidden=false;image.src=image.dataset.src">open</button>'
            b'<img id="zoom" hidden data-src="zoom.png" width="2" height="2"></article>'), kind)
        report = source.build_publish()
        output = BeautifulSoup((Path(report['release']) / 'articles/one/index.html').read_text(), 'html.parser')
        reference = output.find(id='zoom')['data-src']
        self.assertTrue(reference.startswith('/zh/news/assets/'))
        # 本用例覆盖实例的静态响应目录，类级其他浏览器用例仍使用原独立 fixture。
        self.fixture = source
        requested = []
        self.page.on('request', lambda request: requested.append(urlsplit(request.url).path))
        self.page.goto('https://official.example/zh/news/articles/one/', wait_until='networkidle')
        self.assertNotIn(reference, requested)
        self.assertIsNone(self.page.locator('#zoom').get_attribute('src'))
        self.page.locator('#open-zoom').click()
        self.page.wait_for_function('document.getElementById("zoom").naturalWidth === 2')
        self.assertEqual(requested.count(reference), 1)
        self.assertEqual(self.page.locator('#zoom').get_attribute('src'), reference)
        self.assert_clean()

    def test_whitepaper_is_absent_from_build_and_public_entries(self):
        """双语构建不含白皮书 HTML、正文或入口；独立资讯同样移除导航、页脚及空页阅读链接。"""
        for path in self.build.rglob('*.html'):
            self.assertNotIn('whitepaper', path.name)
            document = path.read_text()
            self.assertNotIn('/whitepaper', document, str(path))
            self.assertNotIn('wp-article', document, str(path))
        for locale in ('', 'zh/'):
            for relative in ('whitepaper.html', 'agent-products.html', 'low-code-platform.html', 'capabilities/active-hub.html'):
                self.assertFalse((self.build / locale / relative).exists())
        for route in ('/', '/zh/', '/zh/news/', '/zh/feature-auto'):
            self.page.goto('https://official.example' + route)
            self.assertEqual(self.page.locator('a[href*="whitepaper"]').count(), 0, route)
        self.assert_clean()

    def test_platform_hero_and_capability_links(self):
        """新版首屏提供真实体验与下载入口，七项开发和四项运行能力均有可访问详情。"""
        for locale in ('', '/zh'):
            self.page.goto('https://official.example' + locale + '/')
            self.assertEqual(self.page.locator('.platform-hero h1').count(), 1)
            self.assertEqual(self.page.locator('.platform-hero a').evaluate_all('(nodes) => nodes.map(n => n.getAttribute("href"))'),
                             ['https://demo.jit.pro', locale + '/download'])
            self.assertEqual(self.page.locator('.capability-card').count(), 11)
            first = self.page.locator('.capability-card').first
            first.click()
            self.assertTrue(self.page.url.endswith('/platform/dialog'))
            self.assertGreater(self.page.locator('.article-body figure').count(), 0)
        self.assert_clean()

    def test_book_samples_and_locked_entries(self):
        """仅三篇推荐序与前言进入正文，其他章节和所有课程目录都链接当前语言联系我们。"""
        for locale in ('', '/zh'):
            self.page.goto('https://official.example' + locale + '/book')
            links = self.page.locator('.book-part a').evaluate_all('(nodes) => nodes.map(n => n.getAttribute("href"))')
            self.assertEqual([u for u in links if '/book/' in u], [locale + '/book/' + slug for slug in ('ch_rec','ch_rec2','ch_rec3','ch00')])
            self.assertTrue(all(u == locale + '/contact' or '/book/' in u for u in links))
            self.page.locator('.book-part a').first.click()
            self.assertTrue(self.page.locator('.book-sample h1').is_visible())
            self.page.goto('https://official.example' + locale + '/courses')
            self.assertEqual(self.page.locator('.course-module').count(), 6)
            self.assertEqual(self.page.locator('.course-module li').count(), 24)
            self.assertTrue(all(u == locale + '/contact' for u in self.page.locator('.course-module a').evaluate_all('(nodes) => nodes.map(n => n.getAttribute("href"))')))
        self.assert_clean()

    def test_mobile_menu_covers_content_and_restores_interaction(self):
        """主站与独立资讯菜单覆盖剩余视口；背景不可滚动/聚焦，关闭或跨桌面断点恢复原状态。

        用屏幕底部命中测试识别旧半屏菜单，不能仅凭 z-index 或展开属性断言遮挡正确。
        短屏允许菜单内部滚动，不能把最后一个云入口裁掉。
        """
        for route in ('/zh/', '/zh/news/'):
            for width, height in ((320, 568), (390, 844), (768, 600), (1024, 768)):
                with self.subTest(route=route, width=width):
                    self.page.set_viewport_size({'width': width, 'height': height})
                    self.page.goto('https://official.example' + route)
                    if route == '/zh/': self.page.locator('[data-reveal-ready="true"]').wait_for()
                    # 在非零阅读位置打开，防止只测页首掩盖移动滚动锁导致的回顶问题。
                    self.page.evaluate('scrollTo({top: 300, behavior: "instant"})')
                    reading_position = self.page.evaluate('scrollY')
                    button = self.page.locator('.redesign-menu-toggle' if route == '/zh/' else '#menu')
                    button.click()
                    self.page.wait_for_timeout(250)
                    self.assertTrue(self.page.evaluate('!!document.elementFromPoint(innerWidth / 2, innerHeight - 4)?.closest(".nav, .redesign-nav")'))
                    self.assertTrue(self.page.locator('main').evaluate('e => e.inert'))
                    y = self.page.evaluate('scrollY')
                    self.page.mouse.move(width / 2, height - 4)
                    self.page.mouse.wheel(0, 600)
                    self.page.wait_for_timeout(100)
                    self.assertEqual(self.page.evaluate('scrollY'), y)
                    self.page.get_by_role('button', name='立即使用', exact=False).click()
                    cloud = self.page.locator('#nav-use a, #news-use a').last
                    cloud.scroll_into_view_if_needed()
                    box = cloud.bounding_box()
                    self.assertLessEqual(box['y'] + box['height'], height)
                    button.focus()
                    self.page.keyboard.press('Tab')
                    self.assertTrue(self.page.evaluate('!!document.activeElement.closest(".site-header")'))
                    self.page.keyboard.press('Escape')
                    self.page.keyboard.press('Escape')
                    self.assertEqual(button.get_attribute('aria-expanded'), 'false')
                    self.assertFalse(self.page.locator('main').evaluate('e => e.inert'))
                    self.assertTrue(button.evaluate('e => e === document.activeElement'))
                    self.assertEqual(self.page.evaluate('scrollY'), reading_position)
                    button.click()
                    self.page.set_viewport_size({'width': 1440, 'height': 900})
                    self.page.wait_for_function('!document.querySelector("main").inert')
                    self.assertEqual(button.get_attribute('aria-expanded'), 'false')
        self.assert_clean()

    def test_use_dropdown_and_real_destinations(self):
        """四个使用入口先解释使用方式，再进入现有下载、演示或云控制台；导航顺序一致。"""
        self.page.goto('https://official.example/zh/')
        self.page.get_by_role('button', name='立即使用', exact=True).click()
        self.assertEqual(self.page.locator('#nav-use a').evaluate_all('(nodes) => nodes.map(n => n.getAttribute("href"))'),
                         ['/zh/get-started/' + name for name in ('desktop','server','cloud','online')])
        for slug, destination in [('desktop','/zh/download'),('server','/zh/download#server'),
                                  ('cloud','https://console.jit.pro/whwy/jitcloud'),('online','https://demo.jit.pro')]:
            self.page.goto('https://official.example/zh/get-started/' + slug)
            link = self.page.locator('.article-action .btn-primary')
            self.assertEqual(link.get_attribute('href'), destination)
            if destination.startswith('https:'):
                self.assertEqual(link.get_attribute('target'), '_blank')
                self.assertIn('noopener', link.get_attribute('rel'))
        self.assert_clean()

    def test_dropdowns_support_keyboard_and_escape(self):
        """键盘打开子目录，Escape 仅关闭该组并归还焦点，收起链接不能继续获得焦点。"""
        for route in ('/zh/', '/zh/news/'):
            self.page.goto('https://official.example' + route)
            trigger = self.page.get_by_role('button', name='《AI原生组织》', exact=False)
            trigger.focus(); self.page.keyboard.press('Enter')
            self.assertEqual(trigger.get_attribute('aria-expanded'), 'true')
            panel = self.page.locator('#' + trigger.get_attribute('aria-controls'))
            self.assertTrue(panel.locator('a').first.is_visible())
            self.page.keyboard.press('Tab'); self.page.keyboard.press('Escape')
            self.assertEqual(trigger.get_attribute('aria-expanded'), 'false')
            self.assertFalse(panel.is_visible())
            self.assertTrue(trigger.evaluate('n => n === document.activeElement'))
        self.assert_clean()

    def test_filters_and_list_layout_keep_official_article_links(self):
        """卡片主题按钮只筛选，切到列表后仍保留正确新标签链接，空搜索可恢复。"""
        self.page.goto('https://official.example/zh/news/')
        self.page.locator('#cards .cover').first.wait_for()
        self.page.locator('#cards [data-topic="制造"]').first.click()
        self.assertEqual(len(self.context.pages), 1)
        self.assertEqual(self.page.locator('#cards article').count(), 1)
        self.page.locator('[data-layout="list"]').click()
        self.assertIn('list-view', self.page.locator('#cards').get_attribute('class'))
        self.assertEqual(self.page.locator('#cards a.article-link').get_attribute('target'), '_blank')
        self.page.locator('#clear-filters').click()
        self.page.locator('#search').fill('没有这篇文章')
        self.assertEqual(self.page.locator('#cards article').count(), 0)
        self.assertIn('暂无匹配文章', self.page.locator('#status').inner_text())
        self.page.locator('#clear-filters').click()
        self.assertEqual(self.page.locator('#cards article').count(), 2)
        self.page.locator('[data-category="观点"]').click()
        self.assertEqual(self.page.locator('#cards article').count(), 1)
        self.assertEqual(self.page.locator('#cards article').get_attribute('data-id'), 'two')
        self.assert_clean()

    def test_reduced_motion_and_hover_pause_rotation(self):
        """减少动态效果默认暂停；普通模式悬停暂停，移开后重新给满 12 秒阅读时间。"""
        self.page.clock.install()
        self.page.emulate_media(reduced_motion='reduce')
        self.page.goto('https://official.example/zh/news/')
        self.page.locator('#feature-slot article').wait_for()
        first = self.page.locator('#feature-slot article').get_attribute('data-id')
        self.page.clock.run_for(25000)
        self.assertEqual(self.page.locator('#feature-slot article').get_attribute('data-id'), first)
        self.page.emulate_media(reduced_motion='no-preference')
        self.page.reload()
        self.page.locator('#feature-slot article').wait_for()
        self.page.locator('#feature-slot article').hover()
        first = self.page.locator('#feature-slot article').get_attribute('data-id')
        self.page.clock.run_for(25000)
        self.assertEqual(self.page.locator('#feature-slot article').get_attribute('data-id'), first)
        self.page.mouse.move(0, 0)
        self.page.clock.run_for(12100)
        self.assertNotEqual(self.page.locator('#feature-slot article').get_attribute('data-id'), first)
        self.assert_clean()

    def test_carousel_rotates_and_pauses_without_reordering_list(self):
        """模拟浏览器时间验证 12 秒轮播与明确暂停，下方完整列表顺序始终稳定。"""
        self.page.clock.install()
        self.page.goto('https://official.example/zh/news/')
        self.page.locator('#feature-slot article').wait_for()
        self.page.locator('#feature-carousel').scroll_into_view_if_needed()
        self.page.mouse.move(0, 0)
        self.page.wait_for_timeout(100)
        first = self.page.locator('#feature-slot article').get_attribute('data-id')
        listing = self.page.locator('#cards').inner_text()
        self.page.clock.run_for(12100)
        second = self.page.locator('#feature-slot article').get_attribute('data-id')
        self.assertNotEqual(first, second)
        self.assertEqual(self.page.locator('#cards').inner_text(), listing)
        self.page.locator('#rotation-toggle').click()
        self.page.locator('#page-title').click()
        self.page.mouse.move(0, 0)
        self.page.clock.run_for(25000)
        self.assertEqual(self.page.locator('#feature-slot article').get_attribute('data-id'), second)
        self.assert_clean()

    def test_responsive_entry_and_list(self):
        """四种宽度检查官网与资讯页无横向溢出，手机菜单能够进入资讯列表。"""
        for width in (320, 768, 1024, 1440):
            self.page.set_viewport_size({'width': width, 'height': 1000})
            self.page.goto('https://official.example/zh/')
            # 等待真实 React effect 的标记，再操作客户端菜单；SSR 链接本身无需等待 hydration。
            self.page.locator('[data-reveal-ready="true"]').wait_for()
            if width < 1280:
                self.page.locator('.redesign-menu-toggle').click()
            self.page.locator('.site-header a[href="/zh/news/"]').wait_for(state='visible')
            self.assertTrue(self.page.evaluate('document.documentElement.scrollWidth <= innerWidth'))
            self.page.locator('.site-header a[href="/zh/news/"]').click()
            self.page.locator('#cards .cover').first.wait_for()
            self.assertTrue(self.page.evaluate('document.documentElement.scrollWidth <= innerWidth'))
        self.assert_clean()

    def test_news_header_matches_navigation_and_breakpoints(self):
        """两套渲染保持六项导航、子入口和 1280px 断点；桌面和手机都不产生横向溢出。"""
        for width in (320, 768, 1024, 1279, 1280, 1440):
            self.page.set_viewport_size({'width':width,'height':1000})
            for route, nav, button in [('/zh/','.redesign-nav','.redesign-menu-toggle'),('/zh/news/','#site-nav','#menu')]:
                self.page.goto('https://official.example' + route)
                self.assertEqual(self.page.locator(button).is_visible(), width < 1280)
                if width < 1280: self.page.locator(button).click()
                labels = self.page.locator(nav).locator(':scope > a, :scope > div > button').evaluate_all('(nodes) => nodes.map(n => n.textContent.replace("⌄", "").trim())')
                self.assertEqual(labels,['JitAI平台','JitAI应用','案例与资讯','《AI原生组织》','联系我们','立即使用'])
                self.assertLessEqual(self.page.evaluate('document.documentElement.scrollWidth'),width)
                self.assertAlmostEqual(self.page.locator('.site-header').bounding_box()['height'],73,delta=1)
        self.assert_clean()

    def test_news_mobile_menu_matches_marketing_actions_and_dismissal(self):
        """移动菜单展开四个使用方式，Escape 先关子目录再关菜单；跨断点清除移动状态。"""
        self.page.set_viewport_size({'width':768,'height':1000})
        self.page.goto('https://official.example/zh/news/')
        menu = self.page.locator('#menu'); menu.click()
        trigger = self.page.get_by_role('button', name='立即使用',exact=False); trigger.click()
        self.assertEqual(self.page.locator('#news-use a').evaluate_all('(links) => links.map(a => new URL(a.href).pathname)'),
                         ['/zh/get-started/' + name for name in ('desktop','server','cloud','online')])
        self.page.keyboard.press('Escape')
        self.assertEqual(trigger.get_attribute('aria-expanded'),'false')
        self.assertEqual(menu.get_attribute('aria-expanded'),'true')
        self.page.keyboard.press('Escape')
        self.assertEqual(menu.get_attribute('aria-expanded'),'false')
        self.assertTrue(menu.evaluate('node => node === document.activeElement'))
        menu.click(); self.page.set_viewport_size({'width':1440,'height':1000})
        self.page.wait_for_function('document.getElementById("menu").getAttribute("aria-expanded") === "false"')
        self.page.set_viewport_size({'width':768,'height':1000})
        self.assertFalse(self.page.locator('.nav > a').first.is_visible())
        self.assert_clean()

    def test_news_english_link_overrides_previous_chinese_preference(self):
        """资讯独立外壳应保存英文选择，避免根首页依据旧中文偏好立即跳回中文。"""
        self.page.goto('https://official.example/zh/')
        self.page.goto('https://official.example/zh/news/')
        self.page.get_by_role('link', name='Switch to English', exact=True).click()
        self.page.locator('html[lang="en"]').wait_for()
        self.assertEqual(self.page.url, 'https://official.example/')
        self.assert_clean()

    def test_no_javascript_still_exposes_static_article_links(self):
        """禁用 JS 仍可从生成列表读标题和摘要并打开详情，搜索引擎不依赖客户端渲染。"""
        context = self.browser.new_context(java_script_enabled=False)
        try:
            context.route('**/*', self.serve_local)
            page = context.new_page()
            page.goto('https://official.example/zh/news/')
            self.assertEqual(page.locator('#cards a[target="_blank"]').count(), 2)
            self.assertIn('摘要', page.locator('#cards').inner_text())
            self.assertEqual(page.locator('#cards a').first.get_attribute('href'), 'https://official.example/zh/news/articles/one/')
        finally:
            context.close()
        self.assert_clean()

    def test_cases_without_javascript_keep_full_list_and_schema(self):
        """双语案例原文都有当前案例、摘要、普通详情链接和完整 schema，不需执行轮播或 Fetch。"""
        context = self.browser.new_context(java_script_enabled=False)
        try:
            context.route('**/*', self.serve_local)
            page = context.new_page()
            for route in ('/cases', '/zh/cases'):
                page.goto('https://official.example' + route)
                self.assertEqual(page.locator('#case-static .case-row').count(), 1)
                self.assertTrue(page.locator('#case-static .case-row').is_visible())
                self.assertEqual(page.locator('#case-static h3 a').get_attribute('href'), 'https://official.example/zh/news/articles/one/')
                self.assertIn('摘要', page.locator('#case-static').inner_text())
                self.assertFalse(page.locator('.case-loading').is_visible())
                data = json.loads(page.locator('#case-list-schema').text_content())
                self.assertEqual(data['mainEntity']['numberOfItems'], 1)
        finally:
            context.close()
        self.assert_clean()

    def test_empty_library_works_with_and_without_javascript(self):
        """已配置 Feed 但首次 HTTP 404 的空候选仍是正常页面，不显示无效控件或运维错误。"""
        config = fixtures.sync.Config({**self.fixture.env, 'NEWS_FEED_URL': self.fixture.source + '/missing-feed.json',
                                       'NEWS_WORK_DIR': str(self.fixture.root / 'empty-browser')})
        report = fixtures.sync.collect_available(config)
        release = Path(report['release'])

        def serve_empty(route):
            """仅将本用例空快照映射至资讯路径，其余网页沿用本地官网构建。"""
            path = unquote(urlsplit(route.request.url).path).removeprefix('/zh/news/')
            target = release / path
            if target.is_dir(): target = target / 'index.html'
            if target.is_file(): route.fulfill(path=str(target))
            else: route.fulfill(status=404, body='Not found')

        for javascript in (True, False):
            context = self.browser.new_context(java_script_enabled=javascript, viewport={'width': 390, 'height': 900})
            try:
                context.route('**/*', self.serve_local)
                context.route('**/zh/news/**', serve_empty)
                page = context.new_page()
                page.on('pageerror', lambda error: self.errors.append(str(error)))
                response = page.goto('https://official.example/zh/news/?q=anything&topic=missing')
                self.assertEqual(response.status, 200)
                self.assertTrue(page.locator('#empty-library').is_visible())
                self.assertIn('好内容，正在路上', page.locator('#empty-library').inner_text())
                self.assertFalse(page.locator('.library-tools').is_visible())
                self.assertFalse(page.locator('#view-switch').is_visible())
                self.assertFalse(page.locator('#feature-carousel').is_visible())
                self.assertEqual(page.locator('#cards article').count(), 0)
                self.assertNotIn('NEWS_FEED_URL', page.locator('body').inner_text())
                self.assertTrue(page.evaluate('document.documentElement.scrollWidth <= innerWidth'))
            finally:
                context.close()
        self.assert_clean()


if __name__ == '__main__':
    unittest.main(verbosity=2)
