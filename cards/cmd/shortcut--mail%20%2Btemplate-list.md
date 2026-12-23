# dws mail +template-list

kind: shortcut
completeness: full
usage: dws mail +template-list
description: 列出指定邮箱的所有邮件模板
source: internal/shortcut/mail/mail.go:410
visible_flags: 3

## Flags
- --email <String>: 邮箱地址，省略时取当前登录身份首个邮箱
- --limit <String>: 每页返回数量，必须是 1-100 之间的整数
- --cursor <String>: 分页游标，取自响应中的 nextCursor

## Related
- dws mail +contact-list
- dws mail +draft-create
- dws mail +draft-edit
- dws mail +find-mail-user
- dws mail +folder-list
- dws mail +message
