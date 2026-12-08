import React from 'react';
import MarketingLayout from '@site/src/components/MarketingSite';
import { useMarketingCopy } from '@site/src/components/MarketingSite/copy';
import CapabilityCards from '@site/src/components/MarketingSite/redesign/CapabilityCards';
import LatestCases from '@site/src/components/MarketingSite/redesign/LatestCases';
import { applicationSlugs } from '@site/src/components/MarketingSite/redesign/content';

/** 应用栏目介绍八种 AI 原生系统能力，案例由 Feed 持续同步，不在源码固化客户或数量。 */
export default function Applications() {
  const { text } = useMarketingCopy();
  return <MarketingLayout route="/applications" title={text('JitAI应用', 'JitAI Applications')} description={text('了解 JitAI 中的 AI 原生系统、智能体和最新业务实践。', 'Explore AI-native systems, agents and real business applications built with JitAI.')}>
    <section className="redesign-section redesign-subpage"><div className="wrap"><div className="redesign-section-heading"><p className="kicker">AI-NATIVE APPLICATIONS</p><h1>{text('JitAI应用：JitAI中的AI原生系统长什么样？', 'What does an AI-native application look like in JitAI?')}</h1><p>{text('业务系统内所有模块都是 AI 原生的规范化元素，智能体能看见、看懂并调用授权范围内的全部要素。', 'Business modules are standardized AI-native elements. Agents can discover, understand and use the elements within their authorized scope.')}</p></div><h2 className="sr-only">{text('AI 原生应用能力', 'AI-native application capabilities')}</h2><CapabilityCards slugs={applicationSlugs} /></div></section>
    <LatestCases />
  </MarketingLayout>;
}
