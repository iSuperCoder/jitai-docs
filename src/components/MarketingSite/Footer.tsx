import React from 'react';
import { useMarketingCopy, CONTACT_EMAIL, FORUM_URL, LOGO_DARK, NEWS_PATH } from './copy';

/** 官网页脚：深色页脚固定使用浅色 Logo；平台说明与首页统一解释 AI 参与开发和业务运行；白皮书暂不公开，资讯与论坛使用固定入口，其余链接按当前语言生成。 */
export default function Footer({ theme }: { theme: 'light' | 'dark' }) {
  const { text, path } = useMarketingCopy();
  const groups = [
    { title: text('产品与技术', 'Product & technology'), links: [
      ['/book', text('电子书与视频教程', 'Book & video courses')],
      ['/download', text('桌面端与服务器下载', 'Desktop & server downloads')],
    ] },
    { title: text('合作与场景', 'Partnerships & scenarios'), links: [
      ['/partners', text('渠道伙伴合作', 'Partner with JitAI')], ['/applications', text('JitAI应用', 'JitAI Applications')], ['/contact', text('商务交流', 'Talk to our team')],
      [NEWS_PATH, text('案例与资讯', 'Cases & News')],
    ] },
    { title: text('关于', 'About'), links: [
      ['/about', text('关于我们', 'About JitAI')], [FORUM_URL, text('论坛', 'Forum')], ['/privacy', text('隐私协议', 'Privacy policy')], ['/terms-of-service', text('服务条款', 'Terms of service')],
    ] },
  ];
  return <footer className="site-footer"><div className="wrap">
    <div className="footer-top">
      <div className="footer-brand">
        <a className="brand" href={path('/')}><img className="official-logo" src={LOGO_DARK} alt="JitAI" width="112" height="34" /></a>
        <p>{text('AI 原生应用平台，让 AI 参与系统开发与业务运行。', 'An AI-native application platform where AI helps build systems and run business operations.')}</p>
        <div className="tag-row mt-16"><span className="tag">{text('AI 参与业务运行', 'AI in business operations')}</span><span className="tag">{text('AI 参与系统开发', 'AI in system development')}</span></div>
      </div>
      {groups.map(group => <div className="footer-col" key={group.title}><h2 className="h5">{group.title}</h2><ul>{group.links.map(([url, label]) => <li key={url}><a href={url === NEWS_PATH ? NEWS_PATH : url.startsWith('/') ? path(url) : url}>{label}</a></li>)}</ul></div>)}
    </div>
    <div className="footer-bottom">
      <div>© {new Date().getFullYear()} JitAI. {text('保留所有权利。', 'All rights reserved.')}</div>
      <nav aria-label={text('联系与备案', 'Contact and registration')}>
        <a href={`mailto:${CONTACT_EMAIL}`}>{CONTACT_EMAIL}</a>
        <a href="https://beian.miit.gov.cn/" target="_blank" rel="noopener noreferrer">鄂ICP备18017077号-7</a>
      </nav>
    </div>
  </div></footer>;
}
