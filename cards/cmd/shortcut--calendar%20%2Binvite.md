# dws calendar +invite

kind: shortcut
completeness: full
usage: dws calendar +invite
description: 按姓名或 userId 批量向已有日程添加参会人
source: internal/shortcut/smart/invite.go:35
visible_flags: 2

## Flags
- --event <String>: 已有日程的 eventId
- --with <String>: 参会人姓名或 userId，逗号分隔

## Related
- dws calendar +agenda
- dws calendar +attendee-list
- dws calendar +book
- dws calendar +book-list
- dws calendar +book-search
- dws calendar +cancel-event
