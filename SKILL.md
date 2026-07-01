---
name: publish-workorder
description: Publish a Lark @ mention as a public pending draft task in the Xibu SM field log app. Use when an internal Lark group message asks the West CES delivery assistant to create an onsite task for a restaurant/store issue.
---

# Publish Workorder

Use this skill when the West CES delivery assistant is mentioned in an internal Lark group and the message contains an onsite-support request that should become a draft task in the Xibu SM field log app.

This skill only creates a public-pool `pending` draft. It must not promise a visit, assign an SM, create or update Salesforce, or respond to the merchant as if the task is confirmed.

## Required Runtime Secrets

The skill runner must provide these values outside of GitHub:

- `WORKORDER_API_URL`: default is `https://swszion.work:886/api/tasks/from-bot`.
- `WORKORDER_BOT_TOKEN`: bearer token for the app endpoint.

Never write `WORKORDER_BOT_TOKEN` into this repository, chat transcripts, logs, or Lark messages.

## Input Contract

Before calling the script, extract only the fields visible in the Lark message:

- `store_name`: required. If missing or uncertain, ask for clarification instead of creating a task.
- `store_address`: optional.
- `store_mid`: optional.
- `case_types`: optional. Use `["现场支持"]` when the message is a break/fix onsite support request and no better type is explicit.
- `source_message`: the original Lark message text, with private unrelated chatter removed when safe.
- `notes`: optional concise summary of the problem.
- `source`: use `lark_mention`.

If the request looks like a question, FYI, sales discussion, refund/pricing dispute, or non-onsite issue, do not create a task.

## Command

Call:

```bash
python3 scripts/publish_workorder.py \
  --store-name "<store name>" \
  --store-address "<address if present>" \
  --source-message "<original Lark message>" \
  --notes "<concise issue summary>"
```

For JSON input:

```bash
python3 scripts/publish_workorder.py --json '{"store_name":"Example","source_message":"@助手 Example printer issue"}'
```

## Success Criteria

On success, report the created task id, store name, status, and that it is pending in the public pool for SM review.

On failure, report the HTTP status and the app error message. Do not retry repeatedly; the app endpoint has rate limiting.
