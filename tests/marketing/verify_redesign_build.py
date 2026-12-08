"""检查真实双语构建的导航、路由、学习内容边界和元信息；不执行浏览器或发布操作。

运行前需构建官网。此检查读实际 HTML 与 bundle，独立于 React 渲染逻辑，失败抛 AssertionError。
"""
from pathlib import Path
import json
import math
import re
from urllib.parse import urlsplit

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / 'build'
CONTENT = ROOT / 'src/components/MarketingSite/redesign'


def verify_loop_clearance(svg, target):
    """检查四节点闭环的实际弧线与节点间隙，而非只数箭头。

    从输出 SVG 读取圆心、半径、弧端点和矩形边界，逐段采样；弧线须离全部节点
    至少 6 个坐标单位，且两端距离对应节点不超过 12，防止遮挡或连接悬空。
    箭头尖端必须落在路径终点，不能因 marker 参照点偏移伸入目标节点。
    """
    view = list(map(float, svg['viewbox'].split()))
    cx, cy = view[0] + view[2] / 2, view[1] + view[3] / 2
    boxes = [tuple(float(node[k]) for k in ('x', 'y', 'width', 'height')) for node in svg.select('.diagram-node')]
    for index, arc in enumerate(svg.select('path[marker-end]')):
        values = list(map(float, re.findall(r'-?\d+(?:\.\d+)?', arc['d'])))
        x1, y1, rx, ry, rotation, large, sweep, x2, y2 = values
        assert rx == ry and (rotation, large, sweep) == (0, 0, 1), target
        start, end = math.atan2(y1 - cy, x1 - cx), math.atan2(y2 - cy, x2 - cx)
        span = (end - start) % (2 * math.pi)
        assert 0 < span < math.pi, target
        for step in range(101):
            angle = start + span * step / 100
            x, y = cx + rx * math.cos(angle), cy + ry * math.sin(angle)
            distances = [math.hypot(max(bx - x, 0, x - bx - bw), max(by - y, 0, y - by - bh)) for bx, by, bw, bh in boxes]
            assert min(distances) >= 5.9, (target, index, 'arc obscured by node', step)
            if step in (0, 100):
                node_index = index if step == 0 else (index + 1) % len(boxes)
                assert distances[node_index] <= 12, (target, index, 'detached connector')
        marker = svg.find(id=arc['marker-end'][5:-1])
        assert marker['refx'] == '10' and marker['markerunits'] == 'userSpaceOnUse', (target, 'arrow tip offset')


def verify():
    """逐页核对公开契约，限定只有四个试读正文且中英文详情结构一致；返回验证的页面数。"""
    zh = json.loads((CONTENT / 'pages-zh.json').read_text())
    en = json.loads((CONTENT / 'pages-en.json').read_text())
    samples = json.loads((CONTENT / 'samples-zh.json').read_text())
    assert [s['slug'] for s in samples] == ['ch_rec', 'ch_rec2', 'ch_rec3', 'ch00']
    routes = ['/', '/applications', '/book', '/courses', '/contact', '/download']
    routes += ['/book/' + s['slug'] for s in samples]
    for z, e in zip(zh, en):
        assert z['slug'] == e['slug'] and z['related'] == e['related']
        zs, es = [BeautifulSoup(item['body'], 'html.parser') for item in (z, e)]
        # 每个内容段落及图示均有对应译文，不允许英文默默缩成摘要或回退中文。
        for selector in ('h2', 'p', 'figure', '.article-compare'):
            assert len(zs.select(selector)) == len(es.select(selector)), (z['slug'], selector)
        assert not re.search('[\u4e00-\u9fff]', es.get_text()), e['slug']
        group = 'get-started' if z['category'] == 'use' else 'applications' if z['category'] == 'application' else 'platform'
        slug = z['slug'][4:] if z['category'] == 'use' else z['slug']
        routes.append('/' + group + '/' + slug)
    for locale in ('', '/zh'):
        for route in routes:
            target = BUILD / (locale.lstrip('/') + route).lstrip('/')
            target = target / 'index.html' if route == '/' else target.with_suffix('.html')
            assert target.is_file(), target
            page = BeautifulSoup(target.read_text(), 'html.parser')
            assert len(page.select('main h1')) == 1, target
            assert page.select_one('meta[name="description"]')['content'], target
            assert page.select_one('link[rel="canonical"]')['href'] == ('https://jit.pro' + locale + route).rstrip('/'), target
            # 图形关系是内容契约：流程必须连接相邻节点，闭环必须闭合，分层编号不能丢失。
            # 检查构建后的真实 HTML，可检出此前把所有图误转为通用列表的回归；视觉尺寸另由浏览器验证。
            ids = [node['id'] for node in page.select('.article-diagram [id]')]
            assert len(ids) == len(set(ids)), (target, 'duplicate diagram IDs')
            for figure in page.select('.article-diagram.flow,.article-diagram.loop,.article-diagram.stack,.article-diagram.hub'):
                svg = figure.find('svg')
                assert svg and svg.get('role') == 'img' and svg.find('title'), target
                nodes = svg.select('.diagram-node')
                arrows = svg.select('[marker-end]')
                if 'flow' in figure['class']:
                    assert len(arrows) == len(nodes) - 1, target
                elif 'loop' in figure['class']:
                    assert len(arrows) == len(nodes), target
                    verify_loop_clearance(svg, target)
                elif 'hub' in figure['class']:
                    assert len(svg.find_all('line')) == len(nodes), target
                elif route == '/platform/big':
                    assert [g.find('text').get_text() for g in svg.select('.diagram-item')] == ['4', '3', '2', '1'], target
                for arrow in arrows:
                    assert svg.find(id=arrow['marker-end'][5:-1]), (target, 'missing arrow marker')
            for link in page.select('.marketing-site a[href]'):
                href = link['href']; parsed = urlsplit(href)
                if parsed.scheme or not parsed.path.startswith('/') or parsed.path.startswith('/zh/news'): continue
                path = BUILD / parsed.path.lstrip('/')
                assert path.is_file() or path.with_suffix('.html').is_file() or (path / 'index.html').is_file(), (target, href)
            if locale:
                labels = [n.get_text(strip=True) for n in page.select('.redesign-nav > a, .redesign-nav > div > button')]
                assert labels == ['JitAI平台', 'JitAI应用', '案例与资讯', '《AI原生组织》', '联系我们', '立即使用'], target
        book = BeautifulSoup((BUILD / (locale.lstrip('/') + '/book.html').lstrip('/')).read_text(), 'html.parser')
        hrefs = [a['href'] for a in book.select('.book-part a')]
        assert [u for u in hrefs if '/book/' in u] == [locale + '/book/' + s['slug'] for s in samples]
        assert all(u == locale + '/contact' or u in [locale + '/book/' + s['slug'] for s in samples] for u in hrefs)
        course = BeautifulSoup((BUILD / (locale.lstrip('/') + '/courses.html').lstrip('/')).read_text(), 'html.parser')
        assert len(course.select('.course-module')) == 6
        assert len(course.select('.course-module li')) == 24
        assert all(a['href'] == locale + '/contact' for a in course.select('.course-module a'))
        assert {p.stem for p in (BUILD / locale.lstrip('/') / 'book').glob('*.html')} == {s['slug'] for s in samples}
    exact = '内置AI开发智能体按需求开发代码后，自动编译打包加载，即时生效运行；运行反馈持续回流，系统越用越懂业务。'
    assert exact in BeautifulSoup((BUILD / 'zh/platform/runmech.html').read_text(), 'html.parser').get_text()
    # 参考站完整电子书与远程代码不能被引入构建包；正文只存在于白名单 JSON。
    for folder in (CONTENT, BUILD / 'assets', BUILD / 'zh/assets'):
        for path in folder.rglob('*'):
            if path.is_file() and path.suffix in ('.json', '.js', '.tsx'):
                assert 'app_17jv6dzf70t' not in path.read_text(), path
    return len(routes) * 2


if __name__ == '__main__':
    print(f'双语构建验证通过：{verify()} 个页面；导航、内部链接、试读边界与正文结构一致。')
