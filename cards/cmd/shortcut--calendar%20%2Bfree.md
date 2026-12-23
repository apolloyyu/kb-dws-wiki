# dws calendar +free

kind: shortcut
completeness: full
usage: dws calendar +free
description: 按姓名或 userId 查询单人的忙闲状态
source: internal/shortcut/smart/freebusy.go:36
visible_flags: 3

## Flags
- --who <String>: 要查询的姓名、花名或 userId
- --start <String>: 开始时间（ISO8601，如 2026-03-10T14:00:00+08:00）
- --end <String>: 结束时间（ISO8601，如 2026-03-10T18:00:00+08:00）

## Related
- dws calendar +agenda
- dws calendar +attendee-list
- dws calendar +book
- dws calendar +book-list
- dws calendar +book-search
- dws calendar +cancel-event
