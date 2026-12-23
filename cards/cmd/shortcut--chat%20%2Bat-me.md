# dws chat +at-me

kind: shortcut
completeness: full
usage: dws chat +at-me
description: 查最近 @我 的消息（自动算时间窗，投影发送人/时间/内容/会话）
source: internal/shortcut/smart/at_me.go:61
visible_flags: 10

## Flags
- --group <String>: 仅查看指定群；可传 openConversationId 或群名
- --chat-query <String>: --group 的旧版自然名称入口
- --group-query <String>: --chat-query 的兼容别名
- --days <Int>: 回溯天数（默认 7）；--days 必须在 1-3650 之间
- --start <String>: 搜索起点（YYYY-MM-DD、本地日期时间或 RFC3339），终点为当前时间；无偏移时使用本地时区
- --limit <Int>: 每页返回数量（默认 50）；--limit 必须大于 0
- --cursor <String>: 分页游标，翻页传上次的 nextCursor
- --page-all <Bool>: 沿 nextCursor 自动读取全部 @我 消息；--page-limit 仅与 --page-all 一起使用且范围 1-500；--max-items/--page-delay 仅与 --page-all 一起使用；值必须大于等于 0
- --page-limit <Int>: —
- --no-reactions <Bool>: 不输出消息 reaction（默认输出）

## Related
- dws chat +bot-find
- dws chat +bot-search
- dws chat +broadcast
- dws chat +category-add-conversation
- dws chat +category-create
- dws chat +category-delete
