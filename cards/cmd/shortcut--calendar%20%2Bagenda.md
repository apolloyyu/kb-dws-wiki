# dws calendar +agenda

kind: shortcut
completeness: full
usage: dws calendar +agenda
description: 查询日程列表（不传时间默认查询今天）
source: internal/shortcut/calendar/calendar.go:43
visible_flags: 5

## Flags
- --start <String>: 开始时间 ISO-8601；支持日期、本地日期时间、RFC3339 或秒/毫秒时间戳，且 end 晚于 start；默认今天 00:00
- --end <String>: 结束时间 ISO-8601；支持日期、本地日期时间、RFC3339 或秒/毫秒时间戳，且 end 晚于 start；默认今天 23:59
- --calendar-id <String>: 日历 ID (默认 primary 主日历)
- --cursor <String>: 分页游标 (上一次返回的 nextCursor)
- --limit <Int>: 每页返回条数（服务端默认 100）；limit 必须在 1-100 之间

## Related
- dws calendar +attendee-list
- dws calendar +book
- dws calendar +book-list
- dws calendar +book-search
- dws calendar +cancel-event
- dws calendar +conflicts
