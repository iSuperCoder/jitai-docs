import React from 'react';
import MarketingLayout from '@site/src/components/MarketingSite';
import Agreement from '@site/src/components/LegalDocuments/cloud-console-enterprise-agreement-zh.mdx';

/**
 * 展示云服务控制台企业服务协议，复用现有协议页面的布局和阅读样式。
 * 正文保留提供文件的全部文字（含附件、加粗提示及待确认标注），不改写法律条款；
 * MDX 正文以 strong 表达原文加粗，避免中文标点旁的 Markdown ** 被当作普通文本。
 * 当前仅提供中文原文，因此两个语言入口均将正文明确标记为中文。
 * 无参数或运行时请求，构建时输出完整 HTML，禁用 JavaScript 也可阅读。
 */
export default function CloudConsoleEnterpriseAgreement() {
  return (
    <MarketingLayout
      route="/cloud-console-enterprise-agreement"
      title="JitAI 云服务控制台企业服务协议"
      description="JitAI 云服务控制台企业服务协议及云资源代部署与运维授权书。"
    >
      <article className="legal-copy" lang="zh">
        <Agreement />
      </article>
    </MarketingLayout>
  );
}
