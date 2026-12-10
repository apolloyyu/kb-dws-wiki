# dws aitable chart update

kind: command
completeness: full
usage: dws aitable chart update
description: Update an existing chart's configuration (type, dimensions, metrics, style).
example: dws aitable chart update --base-id BASE_ID --dashboard-id DASHBOARD_ID --chart-id CHART_ID
use_when: When the agent iterates on a chart's visualization after reviewing the initial result.
source: internal/helpers/aitable.go:8425
visible_flags: 7

## Flags
- --base-id <String>: 所属 Base ID (必填)
- --dashboard-id <String>: 所属 Dashboard ID (必填)
- --chart-id <String>: 目标 Chart ID (必填)
- --config <String>: 图表配置 JSON (必填)
- --layout <String>: 图表布局更新 JSON
- --is-app-mode <Bool>: 只读应用模式上下文：仅已确认应用模式且更新 layout 时传 --is-app-mode=true，强制按 48 列校验；不写入图表配置
- --component-contract-version <String>: 可选，显式绑定当前 MCP contracts.version；写前只读确认版本和类型支持，旧 MCP 不支持时停止，不自动降级

## Related
- dws aitable chart create
- dws aitable chart delete
- dws aitable chart get
- dws aitable chart share
- dws aitable chart widgets-example
