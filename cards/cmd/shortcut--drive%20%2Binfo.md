# dws drive +info

kind: shortcut
completeness: full
usage: dws drive +info
description: 获取钉盘文件/文件夹元数据
source: internal/shortcut/drive/drive.go:124
visible_flags: 2

## Flags
- --node <String>: 节点 ID (dentryUuid) 或文档节点 URL，可用 --node-id 或 --url
- --space-id <String>: 节点所属空间 ID

## Related
- dws drive +copy
- dws drive +create-folder
- dws drive +create-shortcut
- dws drive +delete
- dws drive +download
- dws drive +find-file
