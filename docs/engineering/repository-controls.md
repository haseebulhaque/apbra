# Repository controls

Use the [engineering instructions](../../AGENTS.md), [security policy](../../SECURITY.md) and [solo-owner process](../decisions/solo-owner-process.md) for each change.

## Before publication

- Check the actual protected main revision and issued task. Keep edits on an isolated branch with an exact list of permitted paths. Retain failed attempts and resolve differences against the current base.
- Compare GitHub’s live default-branch rule with the [policy mirror](../../.github/rulesets/main-protection.json). The recorded ruleset is 23529228. Require a pull request, resolved conversations, strict up-to-date status checks and protection against deletion and non-fast-forward pushes. No bypass actors are permitted.
- The selected process has zero native approving reviews. Code-owner and last-push approvals are off. CODEOWNERS assists routing. Require separate AI review of the actual base and head and Haseeb’s manual merge. A workflow result cannot attest to an independent reviewer.

## Checks and evidence

Read the [workflow](../../.github/workflows/bootstrap.yml) for the current jobs. Verify **APBRA Bootstrap Checks** from GitHub Actions integration 15368 and all its required jobs on the exact proposed merge. Check complete governance coverage, API and web results, browser checks and the pinned Linux secret scan. Missing, skipped, timed-out or failed mandatory steps leave the change unqualified. Preserve the entire test inventory and all job limits.

Use standard ephemeral public GitHub-hosted Ubuntu runners with read-only repository access and no persisted checkout credentials. Keep workflow actions and the standalone scanner pinned. Do not use privileged PR execution, deployments, cloud credentials, production-connected runners, paid runners or automatic merge. Run the scanner over full fetched history and the tracked tree with redacted results. Never upload raw findings.

The [policy checker](../../scripts/check_ci_policy.py) checks required commands and workflow structure. Maintain negative tests for missing or bypassed checks. The [scope checker](../../scripts/check_bootstrap.py) requires a valid task and bounded paths. A documentation change cannot waive either control.

## Before merge

Record the base, head, tested tree, review execution, hosted run, limitations and open findings. Requalify changed revisions. Check the live rule again if it changed. Repository files and past runs cannot prove current GitHub settings or certify a deployment.

Check actual service permissions, licensing, quotas and cost before adopting external features. Obtain authorisation for material changes or new spend. Publishing source does not select a licence or grant access to Azure, model calls or customer data.
