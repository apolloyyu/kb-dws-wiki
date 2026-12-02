# dws report scheduled list

kind: command
completeness: full
usage: dws report scheduled list
description: List the authenticated user's unsent scheduled reports.
example: dws report scheduled list --cursor 0 --size 20
use_when: When the agent needs to verify a schedule or find the ID for cancellation.
source: internal/helpers/report.go:798
visible_flags: 2

## Flags
- --cursor <Int>: 分页游标，首次传 0 (默认 0)
- --size <Int>: 每页条数（默认 20，最大 20）

## Related
- dws report scheduled cancel
