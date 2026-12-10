# dws skill get

kind: command
completeness: full
usage: dws skill get
description: 获取技能压缩文件
example: dws skill get --skill-id <skillId>
source: internal/app/skill_command.go:309
visible_flags: 1

## Flags
- --skill-id <String> required: 技能 ID（必填）

## Related
- dws skill add
- dws skill find
- dws skill install
- dws skill search
- dws skill setup
- dws skill sync-installed
