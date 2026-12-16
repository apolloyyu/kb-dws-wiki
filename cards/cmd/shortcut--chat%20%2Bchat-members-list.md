# dws chat +chat-members-list

kind: shortcut
completeness: full
usage: dws chat +chat-members-list
description: 列出群成员并把用户与机器人分桶（支持群名语义解析）
source: internal/shortcut/smart/group_members.go:113
visible_flags: 11

## Flags
- --group <String>: 群名称或 openConversationId
- --conversation-id <String>: 显式群 openConversationId
- --chat-query <String>: 按群名解析唯一 openConversationId
- --chat <String>: --conversation-id 的兼容别名
- --open-conversation-id <String>: --conversation-id 的兼容别名
- --member-types <StringSlice>: 成员类型；--member-types 仅接受 user/bot；不传则同时返回
- --cursor <String>: —
- --page-all <Bool>: 显式启用默认的用户成员自动翻页，遵守 --page-limit；与 --single-page 互斥
- --single-page <Bool>: 只读取一页用户成员，保留实际续页信息；与 --page-all 互斥
- --page-delay <Int>: —
- --page-limit <Int>: —

## Related
- dws chat +at-me
- dws chat +bot-find
- dws chat +bot-search
- dws chat +broadcast
- dws chat +category-add-conversation
- dws chat +category-create
