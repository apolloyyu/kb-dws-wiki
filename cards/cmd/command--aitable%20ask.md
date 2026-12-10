# dws aitable ask

kind: command
completeness: full
usage: dws aitable ask
description: Answer a natural-language question with read-only analysis.
use_when: When the user needs a calculation or aggregation over AI Table data.
source: internal/helpers/aitable_ask.go:59
visible_flags: 4

## Flags
- --database (-d) <String>: AI 表格 Base ID（必填）
- --question (-q) <String>: 用户的原始问题，原样传入，不要改写或拆解（与 --ask-id 二选一，不超过 500 字）
- --table-id <StringSlice>: 可选：限定参与问数的数据表 ID，最多 6 个；Base 内超过 6 张表时必填
- --ask-id <String>: 可选：上次返回 pending 时的 askId，传入后继续等待该次问数（与 --question、--table-id 互斥）

## Related
- dws aitable advperm
- dws aitable app
- dws aitable attachment
- dws aitable base
- dws aitable chart
- dws aitable comment
