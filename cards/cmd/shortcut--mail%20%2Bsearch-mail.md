# dws mail +search-mail

kind: shortcut
completeness: full
usage: dws mail +search-mail
description: 按 KQL 条件或时间搜索邮件并投影列表（主题/发件人/时间/messageId）
source: internal/shortcut/smart/search_mail.go:49
visible_flags: 6

## Flags
- --query <String>: 纯关键词自动按主题或正文匹配，也支持 KQL 搜索表达式（如 subject:周报、from:alice、folderId:2），显式提供时不能为空；也可仅按时间搜索
- --start <String>: 邮件日期下界（含），显式提供时不能为空。支持 YYYY-MM-DD、本地日期时间或 RFC3339；无偏移使用本地时区，仅传日期时查当天
- --end <String>: 邮件日期上界（不含），显式提供时不能为空。支持 YYYY-MM-DD、本地日期时间或 RFC3339；无偏移使用本地时区，日期用次日零点
- --email <String>: 要搜索的邮箱地址（可选，默认取你绑定的第一个邮箱）
- --size <String>: 返回条数上限（可选，默认 20；显式提供时必须是 1-100 之间的整数）
- --cursor <String>: 分页游标，取自上一页 nextCursor

## Related
- dws mail +contact-list
- dws mail +draft-create
- dws mail +draft-edit
- dws mail +find-mail-user
- dws mail +folder-list
- dws mail +message
