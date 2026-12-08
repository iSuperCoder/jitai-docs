import React from 'react';
import { ArrowUpRight } from 'lucide-react';
import MarketingLayout from '..';
import { useMarketingCopy } from '../copy';
import learning from './learning.json';
import samples from './samples-zh.json';

/** 电子书与课程只展示公开目录；允许试读的四篇由显式白名单决定，不按标题猜测权限。
 * 目录及原文目前为中文，英文外壳明确标记语言；未开放正文不进入此模块或构建产物。
 */
export default function LearningPage({ course = false }: { course?: boolean }) {
  const { text, path } = useMarketingCopy();
  return <MarketingLayout route={course ? '/courses' : '/book'} title={text(course ? '视频教程' : '《AI原生系统与组织》', course ? 'Video courses' : 'AI-Native Systems & Organizations')} description={text('从技术演进到组织变革，理解 AI 原生系统如何落地。', 'From technology to organizational change: understand AI-native systems and how to put them to work.')}>
    <section className="redesign-section redesign-subpage"><div className="wrap learning-layout">
      <header className={`learning-cover ${course ? 'course-cover' : 'book-cover'}`}>
        <span className="learning-badge">{text(course ? '6 模块 · 24 讲' : '在线试读', course ? '6 modules · 24 lessons' : 'Read sample chapters')}</span>
        <p className="learning-cover-kicker">{course ? 'Hands-on Course' : 'AI-Native Organization'}</p>
        <h1>{text(course ? '《企业 AI 转型落地实战》' : '《AI 原生系统与组织》', course ? 'Putting Enterprise AI into Practice' : 'AI-Native Systems & Organizations')}</h1>
        <p className="learning-description">{text(course ? '从真实业务场景出发，手把手走完“说话建系统”全流程：建模、生成、校验、纠错、上线与治理。' : '从技术演进到组织变革，讲清 AI 原生是什么、为什么、怎么落地——帮你把零散的概念，拼成一张完整的认知地图。', course ? 'Work through modeling, generation, validation, correction and governance with real business scenarios. The course is currently offered in Chinese.' : 'Understand what AI-native means, why it matters and how to implement it. The book and sample chapters are currently available in Chinese.')}</p>
      </header><div className="learning-content">
      <nav className="learning-tabs" aria-label={text('学习内容', 'Learning resources')}><a href={path('/book')} aria-current={!course ? 'page' : undefined}>{text('电子书', 'E-book')}</a><a href={path('/courses')} aria-current={course ? 'page' : undefined}>{text('视频教程', 'Video courses')}</a></nav>
      <p className="learning-note">{text(course ? '了解课程内容与学习安排，请联系我们。' : '三篇推荐序与前言可在线试读。获取其他章节，请联系我们。', course ? 'Contact us for course access and learning arrangements.' : 'Read the three forewords and preface online. Contact us for access to the other chapters.')}</p>
      <h2>{text(course ? '视频目录' : '书籍目录', course ? 'Course outline' : 'Contents')}</h2>
      <div lang="zh" className={course ? 'course-outline' : 'book-outline'}>{course ? learning.course.map((module, index) => <section className="course-module" key={module.t}><h3><a href={path('/contact')}><span>{String(index + 1).padStart(2, '0')}</span>{module.t}<ArrowUpRight size={16} aria-hidden="true" /></a></h3><ul>{module.les.map(lesson => <li key={lesson}><a href={path('/contact')}>{lesson}<ArrowUpRight size={15} aria-hidden="true" /></a></li>)}</ul><a className="course-practice" href={path('/contact')}>实战练习：{module.pract}<ArrowUpRight size={15} aria-hidden="true" /></a></section>) : learning.book.map(part => <section className="book-part" key={part.part}><h3>{part.part}</h3><ul>{part.ch.map(([slug, title]) => {
        const available = samples.some(sample => sample.slug === slug);
        return <li key={slug}><a href={path(available ? `/book/${slug}` : '/contact')}><span>{title}</span><span className={`chapter-action ${available ? 'available' : ''}`}>{text(available ? '在线试读' : '联系我们', available ? 'Read sample' : 'Contact us')}<ArrowUpRight size={14} aria-hidden="true" /></span></a></li>;
      })}</ul></section>)}</div>
    </div></div></section>
  </MarketingLayout>;
}
