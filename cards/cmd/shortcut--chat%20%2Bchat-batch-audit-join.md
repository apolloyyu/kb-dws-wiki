# dws chat +chat-batch-audit-join

kind: shortcut
completeness: full
usage: dws chat +chat-batch-audit-join
description: 批量审批入群验证（同一群 1-50 条，通过/拒绝）
source: internal/shortcut/chat/chat_group.go:1344
visible_flags: 2

## Flags
- --group <String>: 群 openConversationId
- --items <String>: JSON array（1-50 项）或 @相对文件；每项含 applyRecordId（int64 正整数，去重）、status（AuditApprove/AuditRefuse）、可选 auditDescription；身份字段二选一且同

## Related
- dws chat +at-me
- dws chat +bot-find
- dws chat +bot-search
- dws chat +broadcast
- dws chat +category-add-conversation
- dws chat +category-create
