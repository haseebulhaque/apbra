# Engineering handoff

## Current goal

Demonstrate one live maintenance report from **Create report** through browser download. The agent selected in the organisation’s **Tenant settings** clarifies the requirement and compiles the complete editable Power BI project. APBRA handles permissions, conversation history, storage and delivery. Follow the [engineering contract](../../AGENTS.md) before changing any files.

Run both acceptance examples through the signed-in browser. Start each request in the UI and use the file picker, conversation, confirmation, generation and download controls. No test-specific logic, seeded state or direct backend calls may substitute for this journey. Keep automated checks and Power BI Desktop results separate.

## Start with the current sources

| Source | What to verify |
| --- | --- |
| [Confluence report contract](https://arkitektz.atlassian.net/wiki/spaces/APBRA/pages/9404417) and [scope](https://arkitektz.atlassian.net/wiki/spaces/APBRA/pages/4063307) | Owner decisions and current requirements |
| [Acceptance scenarios](https://arkitektz.atlassian.net/wiki/spaces/APBRA/pages/3932402) and [delivery checkpoint](https://arkitektz.atlassian.net/wiki/spaces/APBRA/pages/6422580) | What still needs a real run |
| [Jira APBRA-160](https://arkitektz.atlassian.net/browse/APBRA-160) | Current delivery intent, permitted work and dependencies |
| [GitHub issue 193](https://github.com/haseebulhaque/apbra/issues/193) and [implementation baseline](../decisions/implementation-baseline.md) | Repository alignment, actual merged behaviour and review evidence |

Read the live sources and record their versions. Verify protected main, ordered merge parents and the reviewed tree. A previous implementation task describes the scope of that change. Obtain current path authority for new work.

## Next engineering work after documentation

1. **Check the gap.** Tenant routing and response metadata support have merged. Trace the remaining retrieval and protected save checks against the current report contract. Do not mark the browser download complete from the merge alone.
2. **Keep one flow.** Resolve the organisation’s selected agent on the server. Send internal IDs and the complete permitted request history. Use a new generation ID and separate session for each attempt. Link the returned response and file to that attempt. Preserve the exact original in APBRA.
3. **Protect users.** Recheck current access at dispatch, storage and download. Test isolation, withdrawal, an unrelated response, a failed transfer and recovery of the prior version. Leave content accuracy to the user.
4. **Exercise the real application.** Use the [acceptance steps](../../MVP-ACCEPTANCE-CRITERIA.md) with approved synthetic inputs and an authorised connection. Download the maintenance original, verify the saved bytes, sign in again and check repeat download. Record the Desktop outcome separately. Only then use the sales example through the same workflow.

Use isolated test resources. Preserve existing previews, their data and the shared agent route. Never start paid work or alter Azure access from a documentation task. Keep private request content, account references, credentials, provider file references and temporary URLs out of public evidence.

## Handoff and release

Keep current product guidance concise. Record the exact base, head, changed paths, tested merge tree, evidence, pending checks and outstanding decisions in the appropriate delivery record. Separate local tests, manual Foundry results, live APBRA delivery, Desktop verification and production status.

Follow the [solo-owner process](../decisions/solo-owner-process.md) and [repository controls](repository-controls.md). A new base or changed content needs fresh qualification. A documentation approval grants no authority to change the application, bypass a check or merge a pull request.
