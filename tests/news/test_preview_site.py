"""本地预览路由回归：栏目首页与详情目录共存时，直接访问和尾斜线都不能泄露目录列表。"""
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path
import tempfile
import threading
import unittest
from urllib.request import urlopen

from preview_site import PreviewHandler


class PreviewRoutingTests(unittest.TestCase):
    """真实 HTTP 服务验证文件选择顺序，同时保留独立资讯目录与详情 URL 解析。"""

    def test_category_html_precedes_same_named_directory(self):
        """两种栏目 URL 返回同一首页，子详情和独立资讯仍各自取正确文件。"""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            build, news = root / 'build', root / 'news'
            (build / 'zh/applications').mkdir(parents=True)
            news.mkdir()
            (build / 'zh/applications.html').write_text('application landing')
            (build / 'zh/applications/agent.html').write_text('agent detail')
            (news / 'index.html').write_text('independent news')
            server = ThreadingHTTPServer(('127.0.0.1', 0), partial(PreviewHandler, build_dir=build, news_dir=news))
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                for route, expected in [('/zh/applications', 'application landing'),
                                        ('/zh/applications/', 'application landing'),
                                        ('/zh/applications/agent', 'agent detail'),
                                        ('/zh/news/', 'independent news')]:
                    with self.subTest(route=route), urlopen(f'http://127.0.0.1:{server.server_port}' + route) as response:
                        self.assertEqual(response.read().decode(), expected)
            finally:
                server.shutdown()
                server.server_close()
                thread.join()
