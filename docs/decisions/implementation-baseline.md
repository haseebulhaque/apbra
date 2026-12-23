# Product direction and implementation status

The first milestone is an ordinary signed-in request that returns an editable Power BI project through APBRA. The [report contract](https://arkitektz.atlassian.net/wiki/spaces/APBRA/pages/9404417) defines the intended behaviour. The [delivery checkpoint](https://arkitektz.atlassian.net/wiki/spaces/APBRA/pages/6422580) records what has actually been demonstrated.

## Current position

| Area | What is established | What remains open |
| --- | --- | --- |
| Application foundation | The repository contains a React/Vite web application, FastAPI, PostgreSQL, sessions, organisation settings, private requests and protected content storage. | Verify the complete journey with a fresh live response in the intended organisation. |
| Agent selection | [PR 229](https://github.com/haseebulhaque/apbra/pull/229) connected the tenant-selected Foundry route. [PR 231](https://github.com/haseebulhaque/apbra/pull/231) addressed supported response metadata. | Reconcile the existing file retrieval and save checks with the new download decision, then prove the result through the browser. |
| File delivery | The [released transport](https://github.com/haseebulhaque/apbra/blob/f5beefad944467b494b101844fdfd5f20af6c629/apps/api/src/apbra_api/foundry_v10_report_transport.py) still checks for exclusive writer evidence. This can block retrieval even when Foundry returns a file reference. | Align retrieval with the MVP decision below. Show that the same live attempt yields a saved original, a matching browser download and a repeat download after sign-in. |
| Power BI Desktop | A manually generated maintenance project opened, refreshed, accepted edits and reopened. | Repeat those checks on the actual APBRA download. |
| Collaboration | The requirements define private requests, equal co-ownership, full conversation history and version restore. | Verify each right and operation, including access after revocation. |

## Decisions for the next implementation

- APBRA owns accounts, permissions, organisation settings, request coordination, history, private storage and downloads.
- Foundry and its authorised tools clarify the requirement and build the complete editable project. The user evaluates the result and can request changes.
- Match the file to the authenticated request, session and response. The isolated MVP requires no additional exclusive-writer proof or AI quality judgement to release a download.
- A successful revision preserves the earlier original. A failed attempt must remain distinguishable from a saved version.
- The [maintenance and sales examples](../../MVP-ACCEPTANCE-CRITERIA.md) exercise one general product flow in the signed-in browser, with no seeded requests or direct API shortcuts. Customer data, chart choices, commercial settings and deployment selections do not belong in product constants.

## Authority

Confluence owns accepted requirements and decisions. [APBRA-160](https://arkitektz.atlassian.net/browse/APBRA-160) tracks delivery. [GitHub issue 193](https://github.com/haseebulhaque/apbra/issues/193) tracks repository alignment. Verify the actual protected branch, released code and current source versions when starting work.

A documentation change grants no authority to edit the runtime, deploy, change access, invoke a provider or merge. Any implementation needs its own issued scope, applicable tests, independent review, required CI and Haseeb’s manual merge. Deployment, entitlement, live identity, publishing and production readiness each need their own evidence.

[Engineering handoff](../engineering/codex-handoff.md) · [Architecture](../../ARCHITECTURE.md) · [Scope](https://arkitektz.atlassian.net/wiki/spaces/APBRA/pages/4063307)
