# dws attendance +list-approve

kind: shortcut
completeness: full
usage: dws attendance +list-approve
description: 查询用户考勤审批单（补卡/加班/请假/出差外出）
source: internal/shortcut/attendance/attendance.go:443
visible_flags: 4

## Flags
- --users <StringSlice>: 省略时查询当前登录用户本人；显式指定时，--users 不能为空，用户 ID 不能重复，逗号分隔
- --types <StringSlice>: --types 不能为空，映射后的审批类型不能重复；overtime/加班、trip/travel/出差/外出、leave/请假、patch/补卡
- --start <String>: 开始日期：
- --end <String>: 结束日期：

## Related
- dws attendance +boss-check
- dws attendance +calculate-approve-duration
- dws attendance +check-companion-schedules
- dws attendance +check-record
- dws attendance +check-result
- dws attendance +create-class
