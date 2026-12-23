# Report ownership and history

This logical model describes the data APBRA needs to keep. It does not prescribe table names or claim every capability already exists.

## What belongs together

| Record | Responsibility |
| --- | --- |
| User and organisation | A stable internal user identity may have membership in several organisations. The active organisation sets the boundary for each operation. |
| Tenant settings | Versioned organisation settings identify the configured Foundry connection. Protected credentials stay separate from request content and public configuration. |
| Report request | A stable request ID links the organisation, creator, business goal, conversation, authorised inputs, confirmations, generation attempts and report versions. |
| Request access | The creator starts with private access. A colleague explicitly added from the same organisation becomes an equal co-owner of this request. |
| Conversation | Preserve all permitted user and agent exchanges in order, including questions, answers, revisions and confirmations. Exclude hidden reasoning and secrets. |
| Input and confirmation | Link each authorised source and the confirmed understanding to the request state used for generation. Preserve the selected prior version for changes. |
| Generation attempt | Use a new generation ID and a separate Foundry session for every attempt. Retain the internal acting user, organisation, request and target version IDs, response association, file reference and outcome. |
| Report version | Link the saved original to its request, responsible user, successful attempt and prior version where applicable. Keep filename, byte count, digest and protected storage reference. |

## Example of a correction

A creator confirms a request and downloads version 1. A co-owner opens that same request and asks for a different visual. APBRA sends the complete conversation, permitted inputs, selected version and the co-owner’s internal ID. A new attempt targets version 2. If it fails, version 1 remains available. A retry gets its own generation ID. Once version 2 is saved, both originals remain downloadable.

Restoring an earlier version preserves the later versions. The user can continue working from the selected version without losing the intervening history.

## Boundaries

- Derive identity on the server. Check current membership and request access for the conversation, underlying data, changes, restores and downloads.
- Keep internal IDs stable within the request and never infer permissions from their presence in a message.
- Keep the complete conversation and original files in APBRA under the applicable retention policy. A provider session can expire without removing the saved report.
- Keep provider file references private. The browser obtains the authorised copy from APBRA.
- Distinguish attempts from saved report versions. A failed attempt cannot replace a successful file.

The [backlog](REQUIREMENTS.md#backlog) includes user-facing change attribution, concurrent editing, selective context, differentiated permissions and the treatment of externally edited files.

[Architecture](ARCHITECTURE.md) · [Confluence report contract](https://arkitektz.atlassian.net/wiki/spaces/APBRA/pages/9404417)
