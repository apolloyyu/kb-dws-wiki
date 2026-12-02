# dws report scheduled cancel

kind: command
completeness: partial
usage: dws report scheduled cancel
description: Cancel an unsent scheduled report by ID.
example: dws report scheduled cancel --report-id <reportId>
use_when: When the agent has confirmed cancellation of a specific pending report.
source: internal/helpers/report.go:853
visible_flags: 23
partial_reason: too_many_flags:23

## Flags
- --report-id <String> required: 要取消的定时日志 reportId (必填)；从 dws report scheduled list 获取
- --to-user-ids <String> required: 接收人 userId，逗号分隔 (必填)；无接收人的日志提交后对任何人都不可见
- --name <String>: 模版名称 (必填)
- --start <String>: 开始时间 ISO-8601 (如 2026-03-10T00:00:00+08:00) (必填)
- --end <String>: 结束时间 ISO-8601 (如 2026-03-10T23:59:59+08:00) (必填)
- --cursor <Int>: 分页游标（默认 0，翻页传返回的 cursor）
- --size <Int>: 每页条数（默认 20，最大 20）
- --sender-user-ids <StringSlice>: 发送人 staffId 列表，逗号分隔，用于过滤指定发送人的日志
- … 15 more; use dwsdoc cmd/short for full flags

## Related
- dws report scheduled list
