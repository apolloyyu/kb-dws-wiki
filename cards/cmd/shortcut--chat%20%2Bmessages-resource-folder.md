# dws chat +messages-resource-folder

kind: shortcut
completeness: full
usage: dws chat +messages-resource-folder
description: 浏览钉盘文件夹内容
source: internal/shortcut/chat/messages_resource_folder.go:30
visible_flags: 2

## Flags
- --folder <String>: —
- --recursive <Bool>: true 时返回嵌套 children 树，默认 false 仅返回一层子项

## Related
- dws chat +at-me
- dws chat +bot-find
- dws chat +bot-search
- dws chat +broadcast
- dws chat +category-add-conversation
- dws chat +category-create
