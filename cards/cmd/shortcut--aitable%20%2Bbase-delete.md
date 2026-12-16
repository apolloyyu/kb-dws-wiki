# dws aitable +base-delete

kind: shortcut
completeness: full
usage: dws aitable +base-delete
description: 删除整个 Base 及其中的所有数据表和记录（不可逆）
source: internal/shortcut/aitable/aitable.go:411
visible_flags: 2

## Flags
- --base-id <String>: 待删除 Base ID
- --reason <String>: 删除原因（可选）

## Related
- dws aitable +advperm-disable
- dws aitable +advperm-enable
- dws aitable +attachment-put
- dws aitable +attachment-remove
- dws aitable +attachment-upload
- dws aitable +base-bootstrap
