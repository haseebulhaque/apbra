# APBRA product requirements

The first outcome is a real, editable Power BI project downloaded from APBRA by the signed-in person who requested it. These requirements describe the agreed product. [Delivery status](docs/decisions/implementation-baseline.md) and [acceptance evidence](MVP-ACCEPTANCE-CRITERIA.md) are tracked separately.

## Accounts and organisations

- A person can create an account, verify it, sign in, recover access and return to an authorised organisation workspace.
- A new organisation starts with a Company Owner. An invitation requires explicit acceptance by the intended verified account. A matching address domain grants no membership.
- An authorised owner or administrator manages the organisation’s agent connection under **Administration → Tenant settings → AI agent**. Users can request reports without managing Foundry or seeing connection secrets.
- Changing organisation changes the available requests, data and settings. A role in one organisation grants no access in another.

## Create report

Use one workflow for every business question. Derive the report from the current authorised inputs, conversation and confirmed request. No example may determine product logic, agent configuration or a default report. Run [product acceptance](MVP-ACCEPTANCE-CRITERIA.md) through the signed-in browser without direct backend calls.

| User action | Required outcome |
| --- | --- |
| Describe the goal | APBRA saves a private request the creator can reopen. The user can start before attaching files. |
| Add sources | The user can identify the authorised data for this request. The agent can use multiple sources when the request requires them. |
| Ask for AI review | The configured agent analyses the request and source data, clarifies uncertainties and presents its understanding in business language. |
| Confirm | The user confirms what should be built. If the requirements or inputs change, the user sees the updated understanding before generating. |
| Generate | Foundry and its authorised tools generate and compile a complete editable Power BI project using that confirmed understanding. |
| Download | APBRA retrieves the original immediately, saves it against the correct request and lets authorised users download it again later. |
| Correct or refine | The user continues the conversation. The agent receives the complete request history. A successful revision adds a new version and preserves previous files. |

One flow serves different businesses. Data sources, joins, measures, wording and visual choices come from the actual request, its inputs and clarification. No specific example, filename, dataset, chart combination or customer may be required by the product.

## Access and collaboration

Requests start private. Sharing is an explicit decision about one request. The recipient must be a current colleague in the same organisation and becomes an equal co-owner of that request.

Co-owners can see the complete conversation and underlying data, request changes, download and restore versions, and share the request on the same terms as the creator. Sharing conveys no organisation administration rights. Users who lose membership or request access can no longer retrieve the protected content.

## History and corrections

APBRA keeps the complete user and agent conversation for each request, including clarifications and answers. Each generation attempt has a unique ID. Failed attempts produce no invented report and leave earlier versions available. Restoring an earlier version preserves the intervening history.

Users judge whether an AI-generated report answers the business question. A perceived mistake in the report must not prevent downloading the original or asking for a correction. A missing file or interrupted transfer must be reported accurately, with a clear next step.

## Backlog

- Send selected conversation context once full histories become impractical.
- Add finer sharing permissions alongside co-ownership.
- Decide how a Power BI Desktop file edited outside APBRA can become the basis of future changes.
- Show who requested each modification and when.
- Prevent simultaneous edits by co-owners from overwriting each other.
- Decide on wording for a brief AI interpretation notice without delaying downloads.

[Confluence report contract](https://arkitektz.atlassian.net/wiki/spaces/APBRA/pages/9404417) · [Delivery tracking](https://arkitektz.atlassian.net/browse/APBRA-160)
