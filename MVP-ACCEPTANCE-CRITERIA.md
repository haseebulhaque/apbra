# MVP acceptance checks

**Current evidence.** The [local integration](https://arkitektz.atlassian.net/wiki/spaces/APBRA/pages/6422580) passed generation and original download for both examples, including repeat downloads after signing back in. The integration merged in [PR 238](https://github.com/haseebulhaque/apbra/pull/238) for configured development and test use. Use the existing configured environment for MVP testing. Verify Windows editing on the exact APBRA downloads. Users judge accuracy.

**Input regression checks.** Delay opening the request and confirm the picker only appears when ready. Select two files and interrupt the second upload. Confirm the saved first file stays visible and only the failed file needs retrying. Save an extra requirement, reopen the request, and verify it reaches review and generation exactly once. These cases exposed failures on the merged build. Verify that ordinary business labels survive the journey without introducing a scenario-specific rule.

Use the ordinary **Create report** journey for both examples. The organisation’s configured Foundry agent performs the analysis, generation and compilation. Keep example data and expected results in test material only.

## How to run both examples

Use a signed-in browser from request creation through download. Choose the organisation, use the file picker, converse with the agent, confirm, generate and download through the normal controls. Do not seed a request, call an API directly, precompute an answer or switch to a special agent for either example. No filename, sample value, chart choice or other test identifier may trigger special behaviour in APBRA or the agent.

Observe the request and download in the UI. Use private logs only to corroborate that same attempt. Compare the downloaded file separately and open it in Power BI Desktop. Automated engineering checks remain required and cannot establish browser acceptance.

## First test · maintenance

1. Sign in, choose the intended organisation and create a private report request. Choose the authorised six-row maintenance file in the browser, add it to the request and save. Reopen the request and confirm that the goal and source survived.
2. Request AI review. Answer a question, correct the understanding and explicitly confirm the revised request. Verify that the agent received the full permitted conversation in order.
3. Select **Generate** once. Match the attempt to the configured agent version, its session, the returned response and its file reference. Record a failure accurately if no project arrives.
4. Download the original in the browser. Compare its file size and digest with the file retrieved from Foundry and saved in APBRA. Sign out, sign back in, reopen the request and download the same version again.
5. Open that download in Power BI Desktop. Refresh if needed. Check the total completed against 33, the three monthly values against 11, 9 and 13, and the category totals against 15 and 18. Edit a visual title, save and reopen the project.
6. In APBRA, request a change based on the saved version. Verify a new attempt and a new successful version. Download and restore the earlier version without losing the later version.

## Second test · sales

After maintenance succeeds, start a separate request with the three authorised synthetic sales CSVs. Ask for a horizontal bar chart and a pie chart. Review the agent’s proposed joins, measures and categories before confirmation. Use the same generation and download steps. Compare the values with independent calculations from the inputs and edit both visuals in Power BI Desktop.

## Access and recovery

| Case | Expected result |
| --- | --- |
| Creator opens a private request | The creator can read the conversation and data, request changes and download versions. |
| Uninvited colleague or user from another organisation attempts access | No private request, source, conversation or file is disclosed, including through a copied link. |
| Creator shares with an active colleague in the same organisation | The colleague receives equal co-owner rights on that request only, including modifications and restore. |
| Membership or request access is withdrawn | The next protected operation checks current rights and refuses unauthorised access. |
| A response belongs to a different attempt or the file is missing or inaccessible | APBRA identifies the failed attempt, preserves earlier originals and offers a recovery action. |
| The report needs a correction | The original remains downloadable. The user can continue the same conversation and request a revision. |

## Evidence to record

Record the tested revision, selected agent version, browser steps, result of the byte comparison, outcome after reopening, and Desktop results separately. Keep identifiers, source data, prompts, credentials and provider file references private. Distinguish local tests, manual Foundry results, live APBRA downloads, Desktop checks and production readiness. A successful check in one category cannot establish another.

[Confluence acceptance criteria](https://arkitektz.atlassian.net/wiki/spaces/APBRA/pages/3932402) · [Current status](https://arkitektz.atlassian.net/wiki/spaces/APBRA/pages/6422580) · [Report contract](https://arkitektz.atlassian.net/wiki/spaces/APBRA/pages/9404417)
