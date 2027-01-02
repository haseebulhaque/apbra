# Product direction and implementation status

The [report contract](https://arkitektz.atlassian.net/wiki/spaces/APBRA/pages/9404417) defines the target. The [delivery record](https://arkitektz.atlassian.net/wiki/spaces/APBRA/pages/6422580) identifies the tested local build and the two original downloads. The live browser run and the release checks are separate evidence.

## Current position

| Area | What is established | What remains open |
| --- | --- | --- |
| Application | [PR 238](https://github.com/haseebulhaque/apbra/pull/238) merged the report flow for configured development and test environments. | Continue testing in that environment. Preserve the demo and its saved versions. |
| Agent selection | Foundry and its Code Interpreter generated the complete editable projects. APBRA managed permission checks, conversation and original files. | Verify the configured route on the released build. Keep the shared agent active. |
| File delivery | A signed-in user downloaded maintenance v3 and sales v1 and retrieved identical bytes after signing back in. | Verify the same journey after input handling changes. |
| Request inputs | The goal and clarification messages reached the agent. Additional saved instructions were missing in offline tests. [PR 243](https://github.com/haseebulhaque/apbra/pull/243) registered proposed files only. | Include saved instructions exactly once. Keep selected files through loading, explain CSV support and allow a retry of just the failed uploads. |
| Power BI Desktop | The model reader parsed both APBRA downloads. A different, manually generated project passed a Windows edit test. | Open, refresh, edit, save and reopen both APBRA originals on Windows. |
| Collaboration | A separate offline browser test verified restoration without losing later versions, editor download and denial after revocation. | Verify changes based on a chosen earlier version. Implement and test equal co-ownership, including sharing rights. |

## After the MVP

Defer clean installation, database migrations and upgrades, configuring other environments and full operational recovery. The [backlog](https://arkitektz.atlassian.net/wiki/spaces/APBRA/pages/4063868) separates those deployment tasks from restoring report versions in the MVP.

## Report delivery decisions

- APBRA owns accounts, permissions, organisation settings, request coordination, history, private storage and downloads.
- Foundry and its authorised tools clarify the requirement and build the complete editable project. The user evaluates the result and can request changes.
- Match the file to the authenticated request, session and response. The isolated MVP requires no additional exclusive-writer proof or AI quality judgement to release a download.
- A successful revision preserves the earlier original. A failed attempt must remain distinguishable from a saved version.
- The [maintenance and sales examples](../../MVP-ACCEPTANCE-CRITERIA.md) exercise one general product flow in the signed-in browser, with no seeded requests or direct API shortcuts. Customer data, chart choices, commercial settings and deployment selections do not belong in product constants.

## Authority

Confluence owns accepted requirements and decisions. [APBRA-160](https://arkitektz.atlassian.net/browse/APBRA-160) tracks delivery. [GitHub issue 193](https://github.com/haseebulhaque/apbra/issues/193) tracks repository alignment. Verify the actual protected branch, released code and current source versions when starting work.

A documentation change grants no authority to edit the runtime, deploy, change access, invoke a provider or merge. Any implementation needs its own issued scope, applicable tests, independent review, required CI and Haseeb’s manual merge. Deployment, entitlement, live identity, publishing and production readiness each need their own evidence.

[Engineering handoff](../engineering/codex-handoff.md) · [Architecture](../../ARCHITECTURE.md) · [Scope](https://arkitektz.atlassian.net/wiki/spaces/APBRA/pages/4063307)
