# dws mail +tag-list

kind: shortcut
completeness: full
usage: dws mail +tag-list
description: 列出指定邮箱下的所有邮件标签
source: internal/shortcut/mail/mail.go:238
visible_flags: 1

## Flags
- --email <String>: 邮箱地址，省略时取当前登录身份首个邮箱

## Related
- dws mail +contact-list
- dws mail +draft-create
- dws mail +draft-edit
- dws mail +find-mail-user
- dws mail +folder-list
- dws mail +message
