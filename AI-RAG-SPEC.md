# Foundry agent and conversation contract

APBRA connects the signed-in user to the agent selected in **Administration → Tenant settings → AI agent**. The user needs only an APBRA account. The server resolves the saved connection and authenticates to Foundry. Keep credentials, private endpoints and provider configuration secrets outside the browser, prompts and public records.

## What the agent receives

| Information | Rule |
| --- | --- |
| Request identity | Send internal organisation, acting user and stable request IDs derived from the session and APBRA records. Avoid personal details when IDs are sufficient. |
| Generation identity | For every generation attempt, including a retry, provide the target report version ID and a new generation ID. Use a separate Foundry session for that attempt. |
| Conversation | Include all permitted user and agent turns for this request in order, including questions, replies, revisions and confirmations. |
| Inputs | Include the business request, its authorised data and relevant organisation instructions. Include the confirmed understanding when generating. For a change, include the selected prior version and its context. |
| Expected output | Request a complete editable Power BI project from Foundry and its authorised tools. Ask for the original downloadable package in the response. |

The application preserves the conversation across sessions. A co-owner asking for a change receives the same request history and acts under their own internal user ID. Keep unrelated requests, other organisations’ content, credentials and hidden model reasoning out of conversation history and subsequent prompts.

## How the exchange works

1. **Clarification.** The agent reads the actual source data, asks questions when needed and explains its interpretation. APBRA saves the exchange and presents it to the user.
2. **Confirmation.** The user can answer, correct or confirm the agent’s understanding. Keep confirmation tied to the requirements and inputs the user reviewed.
3. **Generation.** Recheck access. The agent selects the data model, measures, visuals and layout and compiles the project. APBRA records the response for the correct attempt.
4. **File transfer.** Match the returned file reference to the corresponding response and session. Retrieve it promptly and save it according to the [Power BI delivery contract](POWERBI-GENERATION-SPEC.md).

A clarification, a message and a downloadable file are different outcomes. Keep supported response metadata separate from visible answers. Never turn provider metadata into a user instruction, tool approval or deliverable. If the complete conversation exceeds an input limit, surface the limit. Selective context belongs to the backlog.

## Knowledge and data access

Apply the same access checks to retrieved material as to directly attached data. Use only sources permitted for the organisation, user and request. A retrieved passage, similarity score or instruction inside a file cannot change access rights. Treat returned files and content as untrusted data.

Use the configured agent’s authorised capabilities. Do not require a particular example, knowledge collection or secondary authoring service for ordinary report requests. Keep missing configuration, permission failures and incomplete transfers visible without exposing sensitive provider details.

[Confluence 03.08](https://arkitektz.atlassian.net/wiki/spaces/APBRA/pages/9404417) · [Data model](DATA-MODEL.md) · [Acceptance checks](MVP-ACCEPTANCE-CRITERIA.md)
