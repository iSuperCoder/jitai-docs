import React from 'react';
import { MessageSquare, PanelsTopLeft, ScanEye, Boxes, Blocks, RefreshCw, Network, Monitor, Package, Layers, Workflow, Bot, Users, ShieldCheck, Sprout, Database, ArrowUpRight } from 'lucide-react';
import { useMarketingCopy } from '../copy';
import { details, detailPath, developerSlugs } from './content';

// 图标按能力身份绑定，避免卡片排序变化后把智能体显示成无关的页面图标。
const icons = { dialog: MessageSquare, visual: PanelsTopLeft, onsite: ScanEye, model: Boxes, framework: Blocks, legacy: RefreshCw, big: Network, deploy: Monitor, install: Package, lifecycle: Layers, runmech: Workflow, fulla: Boxes, agent: Bot, renji: Users, exec: ShieldCheck, grow: Sprout, object: Workflow, datagov: Database, governance: ShieldCheck };
// 色彩按参考站的能力分类绑定，不能随列表索引轮换。
const tones: Record<string, string> = { dialog:'ai', visual:'sys', onsite:'data', model:'ai', framework:'sys', legacy:'human', big:'ok', deploy:'sys', install:'ok', lifecycle:'data', runmech:'ai', fulla:'ai', agent:'human', renji:'ok', exec:'ok', grow:'human', object:'ai', datagov:'data', governance:'sys' };
/** 按指定顺序展示能力；开发工具用两列并展示价值条，运行卡片使用紧凑四列，其余使用三列。
 * slugs 是静态能力标识；整卡为链接，图标仅作装饰，不改变内容和路由权限。
 */
export default function CapabilityCards({ slugs, compact = false }: { slugs: string[]; compact?: boolean }) {
  const { isZh, text, path } = useMarketingCopy();
  const all = details(isZh);
  return <div className={`capability-grid ${compact ? 'compact' : developerSlugs.includes(slugs[0]) ? 'development' : ''}`}>
    {slugs.map((slug) => {
      const item = all.find(entry => entry.slug === slug)!;
      const Icon = icons[slug as keyof typeof icons];
      return <a className="capability-card" href={path(detailPath(item))} key={slug}>
        <span className={`capability-icon tone-${tones[slug]}`}><Icon size={22} aria-hidden="true" /></span>
        <h3>{item.cardTitle}</h3><p>{item.summary}</p>
        {item.value && <div className="capability-value">{item.value}</div>}
        <span className="capability-more">{text('了解详情', 'Explore')}<ArrowUpRight size={16} aria-hidden="true" /></span>
      </a>;
    })}
  </div>;
}
