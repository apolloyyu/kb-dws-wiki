# dws calendar +book

kind: shortcut
completeness: full
usage: dws calendar +book
description: 创建日程并按姓名或 userId 邀请参会人
source: internal/shortcut/smart/book.go:41
visible_flags: 4

## Flags
- --title <String>: 日程标题
- --start <String>: 开始时间（ISO8601，如 2026-03-10T14:00:00+08:00）
- --end <String>: 结束时间（ISO8601，如 2026-03-10T15:00:00+08:00）
- --with <String>: 参会人姓名或 userId，逗号分隔（可选）

## Related
- dws calendar +agenda
- dws calendar +attendee-list
- dws calendar +book-list
- dws calendar +book-search
- dws calendar +cancel-event
- dws calendar +conflicts
