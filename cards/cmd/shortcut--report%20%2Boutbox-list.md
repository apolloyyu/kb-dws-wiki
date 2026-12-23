# dws report +outbox-list

kind: shortcut
completeness: full
usage: dws report +outbox-list
description: 列出我发出的日志
source: internal/shortcut/report/report.go:138
visible_flags: 7

## Flags
- --cursor <Int>: —
- --size <Int>: —
- --start <String>: 创建开始时间 ISO-8601；创建时间范围必须有效且不得超过 180 天，按 20 天分窗
- --end <String>: 创建结束时间 ISO-8601；创建时间范围必须有效且不得超过 180 天，按 20 天分窗
- --modified-start <String>: 修改开始时间 ISO-8601；修改时间必须成对提供、范围有效且不得超过 180 天，按 20 天分窗
- --modified-end <String>: 修改结束时间 ISO-8601；修改时间必须成对提供、范围有效且不得超过 180 天，按 20 天分窗
- --template-name <String>: 日志模板名称

## Related
- dws report +inbox-list
- dws report +report-latest
- dws report +scheduled-cancel
- dws report +scheduled-list
- dws report +template-search
