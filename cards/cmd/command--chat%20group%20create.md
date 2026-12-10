# dws chat group create

kind: command
completeness: full
usage: dws chat group create
description: Create a new internal group chat with a set of initial members.
example: dws chat group create --name "Q1 项目冲刺群" --users userId1,userId2,userId3
use_when: When the agent needs to spin up a dedicated group for a new project, incident, or discussion thread.
source: internal/helpers/chat.go:3650
visible_flags: 3

## Flags
- --name <String> required: 群名称 (必填)
- --users <String> required: 成员 userId 或 openDingTalkId（可混传），逗号分隔 (必填)
- --type <String>: 群类型: INTERNAL(内部群,默认)/EXTERNAL(外部群)/NORMAL(普通群)

## Related
- dws chat group audit-join-validation
- dws chat group batch-audit-join-validation
- dws chat group bots
- dws chat group dismiss
- dws chat group get-by-group-id
- dws chat group get-info-by-invite-url
