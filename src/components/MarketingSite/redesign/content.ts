import zh from './pages-zh.json';
import en from './pages-en.json';

/** 新官网详情的静态内容协议；body 是经审阅的仓库 HTML，不接收远端或用户输入。 */
export type Detail = typeof zh[number];
export const developerSlugs = ['dialog', 'visual', 'onsite', 'model', 'framework', 'legacy', 'big'];
export const runtimeSlugs = ['deploy', 'install', 'lifecycle', 'runmech'];
export const applicationSlugs = ['fulla', 'agent', 'renji', 'exec', 'grow', 'object', 'datagov', 'governance'];
/** 返回当前语言内容；两种语言的稳定 slug 一致，路由与正文不能隐式回退为中文。 */
export function details(isZh: boolean): Detail[] { return isZh ? zh : en; }
/** 将稳定内容身份映射到公开 URL；部署形态只说明使用方式，不表示自动跨环境发布。 */
export function detailPath(item: Pick<Detail, 'slug' | 'category'>): string {
  return item.category === 'use' ? `/get-started/${item.slug.slice(4)}` : `/${item.category === 'application' ? 'applications' : 'platform'}/${item.slug}`;
}
