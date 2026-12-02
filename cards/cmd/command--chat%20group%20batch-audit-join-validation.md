# dws chat group batch-audit-join-validation

kind: command
completeness: partial
usage: dws chat group batch-audit-join-validation
description: Approve or reject 1–50 pending requests for the same group.
example: dws chat group batch-audit-join-validation --conversation-id <openConversationId> --items '[{"applyRecordId":123,"status":"AuditApprove","applicantUserId":"1001","inviterUserId":"2002"}]'
use_when: When the agent needs ordered per-request results for a batch.
source: internal/helpers/chat.go:10579
visible_flags: 1
partial_reason: unverified_flags

## Flags
- --items <String>: (必填)

## Related
- dws chat group audit-join-validation
- dws chat group bots
- dws chat group create
- dws chat group dismiss
- dws chat group get-by-group-id
- dws chat group get-info-by-invite-url
