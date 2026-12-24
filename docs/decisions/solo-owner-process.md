# Solo-owner review and merge

Haseeb Ul Haque selected this process on 16 September 2026 for APBRA-85 and APBRA-127. See [Confluence 22.05](https://arkitektz.atlassian.net/wiki/spaces/APBRA/pages/4391060) and the [repository controls](../engineering/repository-controls.md).

1. The author records the scope, source versions and evidence for a bounded change.
2. A fresh AI review examines the exact base and head against the requirements, diff and test results. Record the separate execution, findings, limits and recommendation. Recheck any change to either revision.
3. Verify required GitHub checks on the matching merge tree and resolve review threads.
4. Haseeb checks the evidence and manually merges the pull request.

The owner selected zero native approving reviews. A separate AI execution cannot approve as another human or use the owner's credentials to approve its own work. A change of role in the author's session cannot satisfy independent review. Never automate the merge, use a bypass or claim enterprise separation of duties.

The original readback of ruleset 23529228 showed an active default-branch rule, no bypass actors, required pull requests, resolved threads, strict status checks and protection against deletion and non-fast-forward writes. Verify the live configuration before release. A policy file alone cannot establish enforcement or independent review.

Public repository access confers no licence, paid usage, cloud activation, customer-data access or production approval. Check entitlements, limits and permissions before external work. Obtain authorisation for paid commitments and material security or scope changes.
