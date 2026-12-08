import React from 'react';
import { ArrowRight } from 'lucide-react';
import { useMarketingCopy, DEMO_URL } from '../copy';
import CapabilityCards from '../redesign/CapabilityCards';
import { developerSlugs, runtimeSlugs } from '../redesign/content';

/** 平台首页沿参考站组织首屏、七项开发能力和四项运行能力；实际体验与下载沿用正式入口。 */
export default function Home() {
  const { text, path } = useMarketingCopy();
  return <>
    <section className="platform-hero">
      <div className="wrap">
        <p className="hero-label"><span />{text('AI 原生开发平台', 'AI-NATIVE DEVELOPMENT PLATFORM')}</p>
        <h1>{text('构建', 'Build')} <span>{text('AI 原生系统', 'AI-native systems')}</span><br />{text('打造下一代智能组织', 'Shape the next intelligent organization')}</h1>
        <p className="hero-description">{text('不会编程，也能用“说话”建出AI原生的企业级系统与智能体', 'Build enterprise AI-native systems and agents through conversation, even without programming skills.')}</p>
        <div className="btn-row"><a className="btn btn-primary" href={DEMO_URL} target="_blank" rel="noopener noreferrer">{text('立即在线体验', 'Try JitAI online')}</a><a className="btn btn-ghost" href={path('/download')}>{text('下载桌面版', 'Download for desktop')}</a></div>
        <ul className="hero-tags">{[
          text('“说话”即开发', 'Build through conversation'), text('全要素 AI 原生', 'AI-native at every layer'), text('开发运行一体', 'Build and run together'), text('企业级治理', 'Enterprise governance'), text('规范化vibe coding', 'Structured vibe coding'),
        ].map(tag => <li key={tag}>{tag}</li>)}</ul>
      </div>
    </section>
    <section className="redesign-section"><div className="wrap">
      <div className="redesign-section-heading"><p className="kicker">JITAI PLATFORM</p><h2>{text('一体化AI 原生应用平台', 'One platform to build and run AI-native applications')}</h2><p>{text('JitAI是AI原生系统的开发和运行一体化平台。在JitAI，AI智能体运行在AI原生的业务系统内，看得见系统的一切，AI智力真正成为开发系统和驱动业务的核心生产力。', 'JitAI is an integrated platform for developing and running AI-native systems. In JitAI, AI agents operate within AI-native business systems and can see every part of the system, making AI intelligence a core productive force for building systems and driving business operations.')}</p></div>
      <h2 className="redesign-group-title">{text('应用开发工具', 'Application development tools')}</h2>
      <CapabilityCards slugs={developerSlugs} />
      <h2 className="redesign-group-title runtime-heading">{text('应用运行容器', 'Application runtime')}<span>{text('开箱即用', 'Ready to use')}</span></h2>
      <CapabilityCards slugs={runtimeSlugs} compact />
    </div></section>
    <section className="redesign-next"><div className="wrap"><div><p className="kicker">AI-NATIVE APPLICATIONS</p><h2>{text('这样的系统，运行起来是什么样？', 'What does an AI-native system look like in practice?')}</h2></div><a className="btn btn-primary" href={path('/applications')}>{text('了解JitAI应用', 'Explore JitAI applications')}<ArrowRight size={18} aria-hidden="true" /></a></div></section>
  </>;
}
