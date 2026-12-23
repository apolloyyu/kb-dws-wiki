# dws drive +search-docs

kind: shortcut
completeness: full
usage: dws drive +search-docs
description: 搜索文档空间文档
source: internal/shortcut/drive/drive.go:367
visible_flags: 3

## Flags
- --query <String>: 搜索关键词
- --limit <Int>: 每页数量 1-30，省略时使用服务端默认值
- --cursor <String>: 分页游标，去除首尾空白后传给 pageToken

## Related
- dws drive +copy
- dws drive +create-folder
- dws drive +create-shortcut
- dws drive +delete
- dws drive +download
- dws drive +find-file
