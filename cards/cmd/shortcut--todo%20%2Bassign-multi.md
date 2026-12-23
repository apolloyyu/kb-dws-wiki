# dws todo +assign-multi

kind: shortcut
completeness: full
usage: dws todo +assign-multi
description: 按姓名或 userId 将一条待办指派给多人
source: internal/shortcut/smart/assign_multi.go:49
visible_flags: 2

## Flags
- --to <StringSlice>: 执行人姓名、花名或 userId，逗号分隔
- --task <String>: 待办标题

## Related
- dws todo +assign
- dws todo +comment
- dws todo +create
- dws todo +created-todos
- dws todo +due-today
- dws todo +get
