# dws mail +triage

kind: shortcut
completeness: full
usage: dws mail +triage
description: 列出或筛选邮件摘要，自动解析邮箱与收件箱
source: internal/shortcut/smart/triage_mail.go:19
visible_flags: 4

## Flags
- --query <String>: 可选 KQL 条件或纯关键词（匹配主题或正文）；不传时列出收件箱
- --email <String>: 邮箱地址；不传时自动取当前身份首个邮箱
- --limit <Int>: —
- --cursor <String>: 分页游标

## Related
- dws mail +contact-list
- dws mail +draft-create
- dws mail +draft-edit
- dws mail +find-mail-user
- dws mail +folder-list
- dws mail +message
