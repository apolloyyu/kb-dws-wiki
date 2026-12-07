# dws chat group get-mute-config

kind: command
completeness: full
usage: dws chat group get-mute-config
description: 查询群用户禁言配置
example: dws chat group get-mute-config --conversation-id <openConversationId>
source: internal/helpers/chat.go:8771
visible_flags: 2

## Flags
- --conversation-id <String>: 群聊 openConversationId (必填)
- --group <String>: --conversation-id 的别名

## Related
- dws chat group audit-join-validation
- dws chat group batch-audit-join-validation
- dws chat group bots
- dws chat group create
- dws chat group dismiss
- dws chat group get-by-group-id
