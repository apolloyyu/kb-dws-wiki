# dws conference member list

kind: command
completeness: partial
usage: dws conference member list
description: —
source: internal/helpers/conference_member.go:91
visible_flags: 4
partial_reason: missing_description

## Flags
- --room-code <String>: 会议号（自动忽略空格与连字符；与 --conference-id、--next-token 至少提供其一）
- --conference-id <String>: 会议实例 ID（可选，可与会议事件的 room_id 串接；与 --room-code、--next-token 至少提供其一）
- --next-token <String>: 分页游标，翻页时原样回传上一页返回的 meta.pagination.next_token
- --max-results <Int>: 每页返回条数，范围 1~100，默认 50

## Related
- none
