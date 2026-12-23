# dws attendance +check-result

kind: shortcut
completeness: full
usage: dws attendance +check-result
description: 查询用户打卡结果（迟到/早退/缺卡等）
source: internal/shortcut/attendance/attendance.go:218
visible_flags: 5

## Flags
- --users <StringSlice>: 省略时查询当前登录用户本人；显式指定时，用户 ID 列表不能为空，逗号分隔，最多 100 个且不能重复；兼容 --user，两种写法不可同时提供
- --start <String>: --start 必须是 YYYY-MM-DD
- --end <String>: --end 必须是 YYYY-MM-DD，不能早于 --start，且与 --start 跨度不超过 1 个月
- --offset <Int>: —
- --limit <Int>: —

## Related
- dws attendance +boss-check
- dws attendance +calculate-approve-duration
- dws attendance +check-companion-schedules
- dws attendance +check-record
- dws attendance +create-class
- dws attendance +create-group
