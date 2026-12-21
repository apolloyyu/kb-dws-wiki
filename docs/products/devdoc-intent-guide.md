---
source_path: "skills/multi/dingtalk-misc/references/devdoc-intent-guide.md"
source_commit: "6a854d44c"
layer: mirror   # 逐字镜像,正文与上游一致,勿手工修改
---

# devdoc 局部意图消歧

本文件从单 Skill `intent-guide.md` 拆分而来，仅保留与本产品相关的跨产品消歧规则。

| 用户说... | 真实意图 | 应该用 | 不要用 | 理由 |
|---|---|---|---|---|
| "搜一下 OAuth2 接入文档" | 搜索开发文档 | `devdoc` | `doc search` | 搜索开放平台技术文档，不是钉钉内部内容 |
