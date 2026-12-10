# dws aitable chart create

kind: command
completeness: full
usage: dws aitable chart create
description: Create a new chart inside a Base, bound to a datasheet and view with a given configuration.
example: dws aitable chart create --base-id BASE_ID --dashboard-id DASHBOARD_ID
use_when: When the agent is building analytics on top of a datasheet and needs to materialize a chart visualization.
source: internal/helpers/aitable.go:8342
visible_flags: 6

## Flags
- --base-id <String>: 所属 Base ID (必填)
- --dashboard-id <String>: 所属 Dashboard ID (必填)
- --config <String>: 图表配置 JSON，结构参考 chart widgets-example (必填)
- --layout <String>: 图表布局 JSON，如 {\"x\":0,\"y\":0,\"w\":6,\"h\":4} (必填)
- --is-app-mode <Bool>: 只读应用模式上下文：仅已确认应用模式时传 --is-app-mode=true，强制按 48 列校验；不写入图表配置
- --component-contract-version <String>: 可选，显式绑定当前 MCP contracts.version；写前只读确认版本和类型支持，旧 MCP 不支持时停止，不自动降级

## Related
- dws aitable chart delete
- dws aitable chart get
- dws aitable chart share
- dws aitable chart update
- dws aitable chart widgets-example
