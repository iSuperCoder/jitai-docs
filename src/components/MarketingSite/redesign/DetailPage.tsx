import React from 'react';
import MarketingLayout from '..';
import { useMarketingCopy, DEMO_URL, CONSOLE_URL } from '../copy';
import { details, detailPath } from './content';

/** 能力及使用详情共用文章版式；slug 由静态路由提供，正文只来自经过审阅的仓库内容。
 * 相关内容与行动入口由当前语言生成；使用详情保留参考站的小卡片与提示条结构，
 * 提示条中的占位入口替换为官网真实地址。能力文章仍沿用自身的推广区，不执行参考站脚本。
 */
export default function DetailPage({ slug }: { slug: string }) {
  const { isZh, text, path } = useMarketingCopy();
  const all = details(isZh);
  const item = all.find(page => page.slug === slug)!;
  const isUse = item.category === 'use';
  const category = item.category === 'application' ? text('JitAI应用', 'JitAI Applications') : isUse ? text('立即使用', 'Get started') : text('JitAI平台', 'JitAI Platform');
  const action = slug === 'get-cloud' ? CONSOLE_URL : slug === 'get-online' ? DEMO_URL : path(slug === 'get-server' ? '/download#server' : '/download');
  return <MarketingLayout route={detailPath(item)} title={item.title} description={item.summary}>
    <article className={`redesign-article${isUse ? ' use-article' : ''}`}>
      <nav className="article-breadcrumb" aria-label={text('面包屑', 'Breadcrumb')}><a href={path('/')}>JitAI</a><span>/</span>{isUse ? <><span>{category}</span><span>/</span><span aria-current="page">{item.title}</span></> : <a href={path(item.category === 'application' ? '/applications' : '/')}>{category}</a>}</nav>
      <p className="kicker">{category}</p><h1>{item.title}</h1>
      <div className="article-body" dangerouslySetInnerHTML={{ __html: item.body }} />
      {isUse ? <aside className="use-entry">
        <p>{text(slug === 'get-desktop' ? '下载 macOS 或 Windows 安装包，在自己的电脑上开始使用。' : slug === 'get-server' ? '查看服务器安装命令与环境要求，开始搭建企业自有环境。' : slug === 'get-cloud' ? '进入云控制台，选择并管理适合业务的专属云环境。' : '进入在线体验环境，在浏览器中了解 JitAI。', slug === 'get-desktop' ? 'Download the macOS or Windows package to get started on your computer.' : slug === 'get-server' ? 'View server installation commands and requirements to set up your own environment.' : slug === 'get-cloud' ? 'Open the cloud console to choose and manage a dedicated environment.' : 'Explore JitAI in the online demo, directly in your browser.')}</p>
        <a href={action} target={action.startsWith('https:') ? '_blank' : undefined} rel="noopener noreferrer">{text(slug === 'get-cloud' ? '进入云控制台' : slug === 'get-online' ? '立即在线体验' : slug === 'get-server' ? '查看安装指南' : '下载桌面版', slug === 'get-cloud' ? 'Open cloud console' : slug === 'get-online' ? 'Try online' : slug === 'get-server' ? 'View installation guide' : 'Download desktop')} <span aria-hidden="true">→</span></a>
      </aside> : <div className="article-action"><div><h2>{text('亲自体验，让想法开始运行', 'See your ideas take shape')}</h2><p>{text('从一个真实业务场景开始。', 'Start with one real business scenario.')}</p></div><div className="btn-row"><a className="btn btn-primary" href={DEMO_URL} target="_blank" rel="noopener noreferrer">{text('在线体验', 'Try online')}</a><a className="btn btn-ghost" href={path('/contact')}>{text('联系我们', 'Contact us')}</a></div></div>}
      <nav className="article-related" aria-label={text('相关内容', 'Related reading')}><h2>{text(isUse ? '相关内容：' : '继续了解', isUse ? 'Related:' : 'Explore more')}</h2>{item.related.map(slug => { const related = all.find(page => page.slug === slug)!; return <a key={slug} href={path(detailPath(related))}>{related.cardTitle} <span aria-hidden="true">→</span></a>; })}</nav>
    </article>
  </MarketingLayout>;
}
