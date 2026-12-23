# dws chat search

kind: command
completeness: partial
usage: dws chat search [query]
description: Search group conversations the user belongs to by group name keyword; optional `--group-type INTERNAL/EXTERNAL/NORMAL` filter.
example: dws chat search --query "项目冲刺"
use_when: When the agent needs to resolve a group name to a conversation ID.
source: internal/helpers/chat.go:2344
visible_flags: 5
partial_reason: unverified_flags

## Flags
- --query <String>: 搜索关键词 (必填)
- --limit <Int>: 每页返回数量（默认 20）
- --cursor <String>: 分页游标（默认 \"0\"，翻页传 nextCursor）
- --exclude-muted <Bool>: 是否排除已设置免打扰的群聊（默认 false）
- --group-type <String>: 按群类型过滤：INTERNAL 内部群、EXTERNAL 外部群（含新旧外部群）、NORMAL 普通群；不传保持原范围

## Related
- dws chat +messages-resource-folder
- dws chat bot
- dws chat category
- dws chat chmod
- dws chat clear-all-red-point
- dws chat clear-messages
