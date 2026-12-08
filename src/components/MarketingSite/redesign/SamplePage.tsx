import React from 'react';
import MarketingLayout from '..';
import { useMarketingCopy } from '../copy';
import samples from './samples-zh.json';

/** 试读页只装载四篇获准公开的原文，上一篇／下一篇也只在白名单内循环推进。
 * 英文入口提供英文导航并标明中文原文，不伪造译本，也不链接完整参考书站。
 */
export default function SamplePage({ slug }: { slug: string }) {
  const { text, path } = useMarketingCopy();
  const index = samples.findIndex(item => item.slug === slug);
  const sample = samples[index];
  const next = samples[index + 1];
  return <MarketingLayout route={`/book/${slug}`} title={sample.title} description={text('《AI原生系统与组织》公开试读章节。', 'A sample chapter from AI-Native Systems & Organizations, in Chinese.')}>
    <article className="redesign-article book-sample"><nav className="article-breadcrumb"><a href={path('/book')}>{text('返回全书目录', 'Back to contents')}</a><span>/</span><span>{text('公开试读', 'Sample · Chinese original')}</span></nav><div lang="zh"><h1>{sample.title}</h1><div className="article-body" dangerouslySetInnerHTML={{ __html: sample.body }} /></div><nav className="sample-navigation" aria-label={text('试读章节导航', 'Sample navigation')}><a href={path(index > 0 ? `/book/${samples[index - 1].slug}` : '/book')}>{text(index > 0 ? '上一篇' : '返回目录', index > 0 ? 'Previous sample' : 'Contents')}</a><a href={path(next ? `/book/${next.slug}` : '/contact')}>{next ? text('下一篇', 'Next sample') : text('获取完整内容 · 联系我们', 'Contact us for the complete book')} →</a></nav></article>
  </MarketingLayout>;
}
