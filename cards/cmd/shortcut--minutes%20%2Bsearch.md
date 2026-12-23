# dws minutes +search

kind: shortcut
completeness: full
usage: dws minutes +search
description: 按范围、标题关键词和时间搜索听记，无条件默认列最近听记
source: internal/shortcut/minutes/alignment.go:32
visible_flags: 8

## Flags
- --query <String>: 标题关键词；无条件默认列最近听记，shortcut 会对后端结果再次精确包含过滤
- --scope <String>: —
- --start <String>: 开始时间（YYYY-MM-DD、本地日期时间或 RFC3339，无偏移使用本地时区）；仅传日期时查询本地当天
- --end <String>: 结束时间（YYYY-MM-DD、本地日期时间或 RFC3339，无偏移使用本地时区）；日期包含本地当天
- --limit <Int>: —
- --cursor <String>: 起始 nextToken
- --page-all <Bool>: 自动翻页，--scope all 时分别读取 mine 和 shared。
- --page-limit <Int>: —

## Related
- dws minutes +action-items
- dws minutes +apply-permission
- dws minutes +detail
- dws minutes +download
- dws minutes +export-pack
- dws minutes +latest
