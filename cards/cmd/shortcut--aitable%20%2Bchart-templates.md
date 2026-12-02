# dws aitable +chart-templates

kind: shortcut
completeness: full
usage: dws aitable +chart-templates
description: 按类型读取结构化图表模板及服务端提供的原文说明
source: internal/shortcut/aitable/chart_templates.go:19
visible_flags: 3

## Flags
- --chart-types <StringSlice>: 需要的图表类型，使用大写 chartType，多个用逗号分隔
- --server-filter <Bool>: 默认发现能力后优先按类型读取；false 强制全量 JSONC 客户端投影，true 显式选择新接口
- --include-schema <Bool>: 同时读取指定类型的 Schema 和可绑定版本；缺少契约时停止，不回退全量模板

## Related
- dws aitable +advperm-disable
- dws aitable +advperm-enable
- dws aitable +attachment-put
- dws aitable +attachment-remove
- dws aitable +attachment-upload
- dws aitable +base-bootstrap
