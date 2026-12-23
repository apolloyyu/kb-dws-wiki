# dws attendance +check-record

kind: shortcut
completeness: full
usage: dws attendance +check-record
description: 查询用户打卡流水（打卡时间/地点/定位方式）
source: internal/shortcut/attendance/attendance.go:349
visible_flags: 3

## Flags
- --users <StringSlice>: 省略时查询当前登录用户本人；显式指定时，--users 不能为空，用户 ID 不能重复，逗号分隔
- --start <String>: --start 必须是 YYYY-MM-DD
- --end <String>: --end 必须是 YYYY-MM-DD，不能早于 --start，且与 --start 跨度不超过 1 个月

## Related
- dws attendance +boss-check
- dws attendance +calculate-approve-duration
- dws attendance +check-companion-schedules
- dws attendance +check-result
- dws attendance +create-class
- dws attendance +create-group
