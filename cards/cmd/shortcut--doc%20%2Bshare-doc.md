# dws doc +share-doc

kind: shortcut
completeness: full
usage: dws doc +share-doc
description: 按姓名或稳定 ID 私信发送文档链接
source: internal/shortcut/smart/share_doc.go:38
visible_flags: 3

## Flags
- --to <String>: 收件人姓名、userId 或 openDingTalkId，逗号分隔
- --url <String>: 文档链接
- --note <String>: 附言（可选）

## Related
- dws doc +access-change
- dws doc +access-grant
- dws doc +access-revoke
- dws doc +background-delete
- dws doc +background-update
- dws doc +checkpoint-update
