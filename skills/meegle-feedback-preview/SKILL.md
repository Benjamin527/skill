---
name: meegle-feedback-preview
description: Use when creating Feishu Project/Meegle customer feedback, deployment issue feedback, bug feedback, or any work item where the user provides screenshots or asks to submit feedback.
---

# Meegle Feedback Preview

Use this with the `meegle` skill. It captures the user's preferred workflow for creating feedback in `观测云产品使用管理`.

## Non-Negotiable Flow

1. Gather fields and attachments locally: customer, feedback type/template, title, description, app type, functional module, priority, receiving group (`承接小组`), high-priority reason when applicable, trace/link IDs, screenshots, videos, logs. Mark missing facts as pending; do not assign a default priority. Apply the standing deployment routing authorization below first; otherwise, for an unspecified receiving group, judge the appropriate group from current routing guidance and the issue's functional module, then propose it for user confirmation.
2. Resolve live metadata with `meegle` before drafting: project, work item type, enabled template option, customer work item ID, required roles, and field option IDs. Reuse the user-provided or saved local template body as described below; use CLI metadata to validate writable fields and option IDs. A template ID alone is not its body.
3. Upload screenshots as rich-text images with resource type `16`; use resource type `15` only for normal attachment files such as videos, logs, or archives.
4. Fill the selected template's sections with the user's evidence and inline rich-text screenshots. Include any separate rich-text fields required by that template; do not collapse them into `description`.
5. Prepare a complete preview before creating or updating the work item. Explicitly show feedback type, priority, receiving group, their confirmation status, all required fields, full body text, and image placement.
6. Obtain explicit approval of this concrete preview. Priority and receiving group must both have concrete, user-confirmed values before submission; follow the confirmation rules below. An incomplete preview is a draft, not a submission request.
7. After approval, create/update only the approved values and verify them by reading the item back, including template, priority, receiving group, roles, and rich-text images. If the template, priority, receiving group, or substantive content changes after approval, refresh the affected metadata/body and obtain approval of the revised preview before submission.

## Reuse the Selected Template

Read [references/template-discovery.md](references/template-discovery.md) for saved template sections and verified CLI commands. Use the `meegle` auth guard and CLI metadata for the project, work item type, enabled template option, customer ID, required roles, writable fields, and option IDs; reuse metadata already verified in this task.

- Template body precedence: the user's supplied or approved template for this request, then the saved matching local template. Reuse its headings and prompts directly; no browser verification or template rediscovery is needed for routine submission.
- Distinguish the work item type (`反馈`) from the feedback type (`template`, such as `Studio Bug`). Do not reuse a different feedback type's body or a disabled option.
- CLI metadata validates fields and options; it need not return the template body. A null description default or missing template-specific metadata does not invalidate a supplied or saved template and is not a reason to open a browser or block an otherwise complete submission.
- Do not open a browser to inspect templates, verify forms, upload attachments, or submit feedback. Use supported CLI/API commands; browser work requires a separate explicit user request.
- If no matching body is supplied or saved, use a supported template API/CLI if available, or ask only for the missing template content while preserving the prepared facts. Do not borrow another customer's description or invent a template.
- If the server explicitly rejects a field or requirement, report the exact missing item and retain the draft. For a timeout or unknown outcome, query for the item before any retry; do not fall back to the browser or create duplicates.
- When the feedback type changes, use the corresponding supplied/saved template and refresh only the affected field metadata and preview.

## Priority and Receiving Group Confirmation

`优先级` and `承接小组` require user confirmation even if the UI preselects values, the API does not mark them required, or a similar past feedback used them. The standing authorization below counts as receiving-group confirmation for deployment issues.

- **Standing user authorization (2026-11-27): `部署问题` feedback always binds to `SRE 组` (also called `SRE小组`).** Resolve the currently enabled SRE option from live metadata; the verified field/option was `field_8f323e=crv4bsnf9`. Show SRE in the preview as confirmed by standing preference and do not ask for receiving-group confirmation again. This rule applies to deployment-issue feedback, does not automatically change an existing feedback template, and does not set a default priority. A later explicit user instruction takes precedence. If SRE is unavailable, report the metadata mismatch rather than substituting another group.

- Fetch their current field keys, enabled options, and help text. `承接小组` is its own routing field, not `功能模块`, `客户支持`, or a role owner.
- For an unspecified receiving group, independently judge the best match using the issue's functional module and current group responsibilities. Put one concrete recommendation and a short reason in the completed preview, then ask the user to confirm it. Do not ask an open-ended “which group?” question when the metadata supports a clear choice. For example, when current guidance assigns 故障中心 to 平台能力组: `承接小组建议平台能力组（负责故障中心），请确认。` The recommendation remains pending until accepted.
- If ownership is genuinely ambiguous, state the relevant candidate groups and the ambiguity, then ask only for the missing clarification. Do not select `其他`/a fallback group automatically or omit the field to rely on a server default. If priority is missing, ask the user to choose; do not invent P2.
- User-specified values earlier in this request count as confirmed; preserve them and show them in the preview without asking the same question again. Values merely visible in a screenshot or copied from an existing item are not confirmation.
- One explicit approval can confirm both values and submission when the complete preview clearly states the exact priority and group and explicitly asks to confirm both. For example: `本次拟提交：优先级 P2，承接小组 平台能力组；请确认这两项及以上完整内容是否可以提交。` This is a confirmation pattern, not a default choice.
- A reply such as `确认` or `可以提交` does not resolve a blank value, multiple alternatives, or an unmentioned group. If either is unresolved, ask only for the missing choice and retain the completed draft.
- For P0/P1, follow current template guidance and collect any required reason, impact, and urgency. Do not infer high priority solely from emphatic wording.

## Current User and Default Role Assignment

Resolve the current Meegle login for each feedback task after passing the `meegle` auth guard:

```bash
meegle user me --format json
```

- Read `user_key`, `name_cn` / `name_en`, and `email` from the live response. Use this authenticated identity for the submitter shown in the preview; do not infer it from the OS username, installation path, Git identity, or a previous task. Do not save a resolved person's identity as a reusable skill default.
- For a new item, when the user has not specified `客户支持`, use the current login's `user_key` as its default owner. Resolve the role key from live `meta-roles` (`role_customersuccess` was previously verified). Show the resolved name and user key in the preview, labeled `默认：当前 Meegle 登录用户`.
- If the user explicitly specifies `客户支持`, resolve that person through `meegle user search` and use that value instead. This role assignment does not change the authenticated submitter. When updating an existing item, preserve its role owner unless the user requests a change.
- If the current identity cannot be resolved, retain the draft and resolve the login issue; never fall back to a named person or submit an unresolved owner. Reuse the verified identity within the task, but after a login/account change resolve it again and refresh the preview before approval and submission.
- Let Meegle record the system creator from the authenticated request; do not write a creator field to impersonate the role owner.

For creation, serialize the resolved role and owner into `role_owners`. The identifiers below are placeholders to replace with live values, not literal payload values:

```json
{"field_key":"role_owners","field_value":"[{\"role\":\"<CUSTOMER_SUPPORT_ROLE_KEY>\",\"owners\":[\"<RESOLVED_SUPPORT_USER_KEY>\"]}]"}
```

## Rich-Text Image Rule

Screenshots belong in the body field, not in comments.

Upload each screenshot with:

```bash
meegle attachment +upload "$IMAGE" \
  --resource-type 16 \
  --project-key "$PROJECT_KEY" \
  --work-item-type "$WORK_ITEM_TYPE" \
  --filename "$NAME" \
  --content-type "$MIME" \
  --format json
```

For an existing work item, use `--work-item-id "$WORK_ITEM_ID"` instead of `--work-item-type`.

Embed the returned values in the relevant template body field (`description` or the appropriate separate rich-text field):

```markdown
![](https://project.feishu.cn/goapi/v5/platform/file/stream/download/<file_token>)<!-- <file_token> -->
```

If the upload response includes `file_url`, prefer:

```markdown
![](<file_url>)<!-- <file_token> -->
```

## Description Follows the Reused Template

There is no universal description shape. Preserve the selected supplied or saved template's headings, order, warnings, and required prompts; replace entry placeholders with supported facts. Place each screenshot in the section it supports. Do not force requirements, deployment issues, SDK bugs, and Studio bugs into the same two-section structure.

Keep observations, expected behavior, and unverified hypotheses distinct. Mark missing required facts as pending rather than inventing them. Include template-specific separate fields (for example, an expectation field) in the draft and preview when applicable.

Do not put initial evidence screenshots in `comment add`. Comments are only for later discussion, mentions, or follow-up notes after the work item exists.

## Source code evidence

When a new or updated feedback item involves source code, include a “源码定位” subsection in the relevant template section. Verify the source against the version or commit examined. Cite the package, relative file path and line range for each short, language-tagged code block. Explain the triggering conditions and how the calls lead to the observed behavior. Distinguish the tested version from the customer's version if different or unknown.

Omit secrets and unrelated code. If the source cannot be verified, state the gap and avoid invented snippets or line numbers. Include the snippets in the approval preview and check them against the saved body after submission.

## Preview Checklist

Before asking for approval, show:

- Work item type, selected feedback template label and ID, and the source of the reused body (user-provided or local reference).
- Customer name and resolved customer ID.
- Title.
- Current authenticated submitter, and required role assignments such as `客户支持`, including resolved names/user keys and whether the owner was user-specified or defaulted to the current login.
- Priority and receiving group: exact labels, resolved field/option IDs, whether user-confirmed or awaiting confirmation, and any required high-priority reason.
- Other field values with labels and option IDs when useful; distinguish user values, proposed values, and permitted defaults.
- Full description and any separate body fields, preserving the selected template, including image placeholders or embedded Markdown lines.
- Files that will be uploaded and whether they are rich-text images or normal attachments.

If required information is missing, label the preview incomplete and collect it before submission. The documented customer-support role default and standing deployment-to-SRE authorization are permitted; neither authorizes a default priority or a receiving-group default outside deployment issues. Never use `--ignore-required` to bypass required facts, or confirmation of those two fields.
