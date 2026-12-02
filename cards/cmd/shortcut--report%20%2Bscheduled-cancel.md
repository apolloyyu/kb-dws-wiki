# dws report +scheduled-cancel

kind: shortcut
completeness: full
usage: dws report +scheduled-cancel
description: 取消一条未发送的定时日志
source: internal/shortcut/report/scheduled.go:74
visible_flags: 1

## Flags
- --report-id <String>: 要取消的定时日志 reportId，不能为空；从 dws report +scheduled-list 获取稳定 reportId

## Related
- dws report +inbox-list
- dws report +outbox-list
- dws report +report-latest
- dws report +scheduled-list
- dws report +template-search
