# dws chat message send

kind: command
completeness: partial
usage: dws chat message send
description: Send a message into a group chat or single chat as the authenticated user.
example: dws chat message send --conversation-id <openconversation_id> --content "hello"
use_when: When the agent needs to relay a response to a user or notify a group on behalf of the human operator.
source: internal/helpers/chat.go:4264
visible_flags: 15
partial_reason: unverified_flags,too_many_flags:15,empty_flag_name

## Flags
- --conversation-id <String>: 群聊 openconversation_id（群聊时必填）
- --user <String>: 单聊接收人 userId（直传发送，无需先解析 openDingTalkId；单聊时与 --open-dingtalk-id 二选一）
- --open-dingtalk-id <String>: 单聊接收人 openDingTalkId（单聊时与 --user 二选一）
- --title <String>: 消息标题，显示在消息列表（可选，未指定时使用消息内容）
- --at-all <Bool>: @所有人（仅群聊时生效，可选）,设置时，消息内容中一定要包含对应的占位符<@all>
- --at-open-dingtalk-ids <String>: @指定成员的 openDingTalkId 列表，逗号分隔（仅群聊时生效，可选）,设置--at-open-dingtalk-ids openDingTalkId1,openDingTalkId2时，消息内容中一定要包含对应格式的占位符<@openDingTalkId1> <@openDingTalkId2>
- --要 @ 的群身份 ID，逗号分隔（仅群聊文本或 Markdown）；正文须有对应的 <@openGroupRoleId> <StringSlice>: —
- --media-id <String>: 上游已提供的图片 mediaId（仅独立 msgType=image；Markdown 内联本地图片请写在 --content 中）
- … 7 more; use dwsdoc cmd/short for full flags

## Related
- dws chat message add-emoji
- dws chat message add-favorite
- dws chat message add-text-emotion
- dws chat message combine-forward
- dws chat message create-text-emotion
- dws chat message download-media
