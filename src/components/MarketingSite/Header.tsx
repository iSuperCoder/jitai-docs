import React, { useEffect, useRef, useState } from 'react';
import { ChevronDown, Menu, X, Sun, Moon, Languages } from 'lucide-react';
import { useMarketingCopy, LOGO_DARK, LOGO_LIGHT, NEWS_PATH } from './copy';

/** 全站六项导航；学习与使用为可键盘操作的展开区，语言切换保持当前站内路径。
 * active 是不带语言前缀的路由；移动菜单开启时锁定背景，关闭或卸载时恢复。
 * 所有入口使用真实链接，Escape 先关闭子菜单，再关闭移动导航并归还焦点。
 */
export default function Header({ active, theme, toggleTheme }: {
  active: string; theme: 'light' | 'dark'; toggleTheme: () => void;
}) {
  const { text, path, isZh } = useMarketingCopy();
  const [open, setOpen] = useState(false);
  const [expanded, setExpanded] = useState<string | null>(null);
  const header = useRef<HTMLElement>(null);
  const menuButton = useRef<HTMLButtonElement>(null);
  useEffect(() => {
    if (!open) return;
    const roots = [document.documentElement, document.body];
    const position = { left: window.scrollX, top: window.scrollY };
    const overflow = roots.map(node => node.style.overflow);
    const content = Array.from(header.current?.closest('.marketing-site')?.querySelectorAll<HTMLElement>('main, footer') || []);
    const inert = content.map(node => node.inert);
    roots.forEach(node => { node.style.overflow = 'hidden'; });
    content.forEach(node => { node.inert = true; });
    return () => {
      roots.forEach((node, index) => { node.style.overflow = overflow[index]; });
      content.forEach((node, index) => { node.inert = inert[index]; });
      window.scrollTo({ ...position, behavior: 'instant' });
    };
  }, [open]);
  useEffect(() => {
    /** 移动端焦点留在导航内；子菜单关闭后焦点回到触发按钮，不落入隐藏链接。 */
    const onKey = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        if (expanded) { header.current?.querySelector<HTMLButtonElement>(`[aria-controls="nav-${expanded}"]`)?.focus(); setExpanded(null); }
        else if (open) { setOpen(false); menuButton.current?.focus(); }
      }
      if (event.key === 'Tab' && open) {
        const controls = Array.from(header.current?.querySelectorAll<HTMLElement>('a[href], button') || []).filter(node => node.getClientRects().length);
        const first = controls[0], last = controls[controls.length - 1];
        if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last?.focus(); }
        if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first?.focus(); }
      }
    };
    const outside = (event: PointerEvent) => { if (!header.current?.contains(event.target as Node)) setExpanded(null); };
    const media = window.matchMedia('(min-width: 1280px)');
    const resize = () => { if (media.matches) setOpen(false); };
    document.addEventListener('keydown', onKey);
    document.addEventListener('pointerdown', outside);
    media.addEventListener('change', resize);
    return () => { document.removeEventListener('keydown', onKey); document.removeEventListener('pointerdown', outside); media.removeEventListener('change', resize); };
  }, [open, expanded]);
  const groups = [
    { id: 'learn', title: text('《AI原生组织》', 'AI-Native Organizations'), links: [
      ['/book', text('电子书', 'E-book')], ['/courses', text('视频教程', 'Video courses')],
    ] },
    { id: 'use', title: text('立即使用', 'Get started'), links: [
      ['/get-started/desktop', text('桌面版', 'Desktop')], ['/get-started/server', text('服务器版', 'Server')],
      ['/get-started/cloud', text('云托管版', 'Managed cloud')], ['/get-started/online', text('在线体验', 'Try online')],
    ] },
  ];
  /** 渲染一组静态导航链接；hidden 使关闭状态同时退出键盘与读屏访问。 */
  const dropdown = (group: typeof groups[number]) => <div className={`redesign-dropdown ${group.id}`} key={group.id}>
    <button type="button" className={group.id === 'use' ? 'redesign-start' : ''} aria-expanded={expanded === group.id} aria-controls={`nav-${group.id}`} onClick={() => setExpanded(expanded === group.id ? null : group.id)}>{group.title}<ChevronDown size={14} aria-hidden="true" /></button>
    <div className="redesign-dropdown-panel" id={`nav-${group.id}`} hidden={expanded !== group.id}>
      {group.links.map(([route, label]) => <a key={route} href={path(route)} aria-current={active === route ? 'page' : undefined}>{label}</a>)}
    </div>
  </div>;
  return <header ref={header} className="site-header redesign-header" data-menu-open={open}>
    <div className="wrap redesign-header-inner">
      <a className="brand" href={path('/')} aria-label={text('JitAI 首页', 'JitAI home')}><img src={theme === 'dark' ? LOGO_DARK : LOGO_LIGHT} alt="JitAI" width="112" height="34" /></a>
      <nav className="redesign-nav" id="marketing-navigation" aria-label={text('主导航', 'Main navigation')} data-open={open} onClick={event => { if ((event.target as Element).closest('a')) { setOpen(false); setExpanded(null); } }}>
        <a href={path('/')} aria-current={active === '/' || active.startsWith('/platform/') ? 'page' : undefined}>{text('JitAI平台', 'JitAI Platform')}</a>
        <a href={path('/applications')} aria-current={active.startsWith('/applications') ? 'page' : undefined}>{text('JitAI应用', 'JitAI Applications')}</a>
        <a href={NEWS_PATH}>{text('案例与资讯', 'Cases & News')}</a>
        {dropdown(groups[0])}
        <a href={path('/contact')} aria-current={active === '/contact' ? 'page' : undefined}>{text('联系我们', 'Contact us')}</a>
        {dropdown(groups[1])}
      </nav>
      <div className="redesign-utilities">
        <a href={isZh ? active : `/zh${active === '/' ? '/' : active}`} lang={isZh ? 'en' : 'zh'} aria-label={text('Switch to English', '切换到中文')}><Languages size={17} aria-hidden="true" /><span>{isZh ? 'EN' : '中'}</span></a>
        <button type="button" onClick={toggleTheme} aria-label={text(theme === 'dark' ? '切换浅色主题' : '切换深色主题', theme === 'dark' ? 'Switch to light theme' : 'Switch to dark theme')}>{theme === 'dark' ? <Sun size={18} /> : <Moon size={18} />}</button>
        <button ref={menuButton} type="button" className="redesign-menu-toggle" aria-expanded={open} aria-controls="marketing-navigation" aria-label={text(open ? '关闭导航' : '展开导航', open ? 'Close navigation' : 'Open navigation')} onClick={() => { setOpen(!open); setExpanded(null); }}>{open ? <X size={22} /> : <Menu size={22} />}</button>
      </div>
    </div>
  </header>;
}
