# dws calendar +suggest-time

kind: shortcut
completeness: full
usage: dws calendar +suggest-time
description: 按姓名或 userId 推荐多人共同可用时段
source: internal/shortcut/smart/suggest_time.go:38
visible_flags: 4

## Flags
- --with <StringSlice>: 参与者姓名或 userId，逗号分隔
- --start <String>: 时间范围开始（ISO8601，如 2026-03-10T09:00:00+08:00）
- --end <String>: 时间范围结束（ISO8601，如 2026-03-10T18:00:00+08:00）
- --duration <String>: 会议时长（分钟，可选）

## Related
- dws calendar +agenda
- dws calendar +attendee-list
- dws calendar +book
- dws calendar +book-list
- dws calendar +book-search
- dws calendar +cancel-event
