# dws contact +list-dept-members

kind: shortcut
completeness: full
usage: dws contact +list-dept-members
description: 查看部门成员（仅本部门，不含下级）
source: internal/shortcut/contact/contact.go:689
visible_flags: 1

## Flags
- --depts <StringSlice>: 部门 ID 列表，逗号分隔；每项为非零整数（根部门可为 -1），且不能重复

## Related
- dws contact +by-mobile
- dws contact +dept-members
- dws contact +friend-list
- dws contact +friend-remove
- dws contact +friend-request-accept
- dws contact +friend-request-list
