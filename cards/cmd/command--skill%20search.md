# dws skill search

kind: command
completeness: full
usage: dws skill search
description: 从钉钉技能市场搜索技能
example: dws skill search --query 关键词
source: internal/app/skill_command.go:323
visible_flags: 3

## Flags
- --query <String> required: 搜索关键词（必填）
- --source <String>: 查询范围，空格分隔。备选值：DingtalkMarket（钉钉市场）、OrgInternal（企业内部）
- --scopes <String>: 查询范围（已废弃，请使用 --source）

## Related
- dws skill add
- dws skill find
- dws skill get
- dws skill install
- dws skill setup
- dws skill sync-installed
