# dws attendance +get-checkin-record

kind: shortcut
completeness: full
usage: dws attendance +get-checkin-record
description: 查询指定员工一段时间内的签到记录
source: internal/shortcut/attendance/attendance.go:2712
visible_flags: 5

## Flags
- --operator-corp-id <String>: 当前 profile 的企业 ID（auth status 的 corp_id）
- --operator-staff-id <String>: 当前 profile 的操作者员工 ID（auth status 的 user_id）
- --staff-ids <StringSlice>: 目标员工 ID 列表，逗号分隔，最多 100 人
- --start <String>: 开始时间：
- --end <String>: 结束时间：

## Related
- dws attendance +boss-check
- dws attendance +calculate-approve-duration
- dws attendance +check-companion-schedules
- dws attendance +check-record
- dws attendance +check-result
- dws attendance +create-class
