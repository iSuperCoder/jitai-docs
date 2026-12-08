import React, { useEffect, useState } from 'react';
import { ArrowUpRight } from 'lucide-react';
import { NEWS_PATH, useMarketingCopy } from '../copy';

/** 仅消费资讯同步器的公开快照；链接和封面已经由服务端映射为本站公开资源。 */
type CaseItem = { id: string; title: string; summary?: string; image?: string; image_alt?: string; date_published?: string; tags?: string[]; url: string };
/** 最新案例入口按发布时间选择三篇，不把修改时间当作首次发布；不足三篇展示实际数量。
 * 服务端通过原有投影槽提供无 JavaScript 内容；浏览器请求失败时提供明确重试，不冒充空列表。
 */
export default function LatestCases() {
  const { text } = useMarketingCopy();
  const [items, setItems] = useState<CaseItem[]>([]);
  const [state, setState] = useState<'loading' | 'ready' | 'error'>('loading');
  const [retry, setRetry] = useState(0);
  useEffect(() => {
    const controller = new AbortController();
    setState('loading');
    fetch(NEWS_PATH, { signal: controller.signal }).then(response => {
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      return response.text();
    }).then(html => {
      const snapshot = new DOMParser().parseFromString(html, 'text/html').getElementById('feed-snapshot')?.textContent;
      if (!snapshot) throw new Error('Missing feed snapshot');
      const data = JSON.parse(snapshot);
      if (!Array.isArray(data.items)) throw new Error('Invalid feed snapshot');
      // Feed 为同步器已验证的数据，边界只检查公开列表结构；日期无效时排在有效发布时间之后。
      const cases: CaseItem[] = data.items.filter((item: CaseItem) => item.tags?.some(tag => tag.includes('案例')));
      cases.sort((a, b) => (Date.parse(b.date_published || '') || 0) - (Date.parse(a.date_published || '') || 0));
      setItems(cases.slice(0, 3)); setState('ready');
    }).catch(() => { if (!controller.signal.aborted) setState('error'); });
    return () => controller.abort();
  }, [retry]);
  return <section className="latest-cases redesign-section"><div className="wrap">
    <div className="latest-cases-heading"><div><p className="kicker">LATEST CASES</p><h2>{text('最新案例', 'Latest case studies')}</h2></div><a className="textlink" href={NEWS_PATH}>{text('浏览更多案例', 'Browse more cases')} <ArrowUpRight size={17} aria-hidden="true" /></a></div>
    <div className="case-live" aria-busy={state === 'loading'}>
      {state === 'loading' && <><p role="status" className="sr-only">{text('正在加载最新案例…', 'Loading the latest cases…')}</p><div className="latest-case-grid" aria-hidden="true">{[0, 1, 2].map(index => <div className="latest-case-skeleton" key={index}><div /><span /><span /></div>)}</div></>}
      {state === 'error' && <div role="status"><p>{text('案例暂时无法加载，请稍后重试。', 'Cases could not be loaded. Please try again.')}</p><button className="btn btn-ghost" type="button" onClick={() => setRetry(retry + 1)}>{text('重新加载', 'Try again')}</button></div>}
      {state === 'ready' && !items.length && <p>{text('新的实践，陆续呈现。', 'More stories are on the way.')}</p>}
      <div className="latest-case-grid">{items.map(item => <article className="latest-case-card" key={item.id} lang="zh">
        <div className="latest-case-image">{item.image ? <img src={item.image} alt={item.image_alt || ''} loading="lazy" /> : <span>JitAI / CASE</span>}</div>
        <div className="latest-case-copy"><time dateTime={item.date_published}>{item.date_published?.slice(0, 10)}</time><h3><a href={item.url} target="_blank" rel="noopener noreferrer">{item.title}<span className="sr-only">{text('（在新窗口打开）', ' (opens in a new window)')}</span></a></h3><p>{item.summary}</p><span className="capability-more">{text('阅读案例', 'Read case')}<ArrowUpRight size={16} aria-hidden="true" /></span></div>
      </article>)}</div>
    </div>
    <noscript id="case-static" suppressHydrationWarning><p>{text('请前往案例与资讯阅读最新案例。', 'Visit Cases & News for the latest stories.')}</p><a href={NEWS_PATH}>{text('浏览更多案例', 'Browse more cases')}</a></noscript>
    <script id="case-list-schema" type="application/ld+json" suppressHydrationWarning dangerouslySetInnerHTML={{ __html: JSON.stringify({ '@context': 'https://schema.org', '@type': 'CollectionPage', name: text('JitAI应用', 'JitAI Applications'), mainEntity: { '@type': 'ItemList', numberOfItems: items.length, itemListElement: items.map((item, index) => ({ '@type': 'ListItem', position: index + 1, name: item.title, url: item.url })) } }).replace(/</g, '\\u003c') }} />
  </div></section>;
}
