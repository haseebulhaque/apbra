# Security and public-data policy

APBRA is in development. This repository is public. Never publish real secrets or customer data in code, branches, old commits, PRs, issues, screenshots, logs, build artifacts or generated Power BI files.

## Private requests and reports

Use the authenticated organisation and actor to authorise each request. Start private. An explicit share gives a current colleague in the same organisation equal rights to that request, including its inputs, conversation and versions. Recheck current rights before sending data, saving a response or delivering a file.

Pass internal identifiers and the complete permitted conversation for that request to the configured agent. Keep credentials, hidden reasoning and unrelated conversations out of the exchange. Match each returned file to its request, generation attempt, session and response. Store the original bytes privately. Serve downloads through APBRA and handle missing files, mismatches and revoked rights explicitly. Users decide whether the report answers their question.

See [report requirements](REQUIREMENTS.md) and [delivery status](docs/decisions/implementation-baseline.md) for the distinction between intended behaviour and demonstrated controls.

## Prevent accidental publication

Use synthetic data and documented placeholders. Keep local credentials outside Git. `.gitignore` blocks common environment, key, state and database files but cannot protect a tracked file or old revision. Review `git diff --cached` before every push. Do not commit authenticated download links, signed storage URLs, raw connector responses, exported tenant credentials, tokens or full private transcripts. Public usernames, requirement IDs and access-controlled documentation links are not authentication credentials.

GitHub documents automatic free secret scanning for public repositories. Its native alert state must be checked by an authorized owner. This connection has not verified those alerts. The additional Gitleaks CLI check scans fetched history and the tracked tree, redacts findings and fails on detection or incomplete execution. No ignore baseline or broad suppression is authorized. A passing detector is not proof of the absence of every possible secret.

## Report a concern safely

Do not paste a secret into a public issue or comment. Use the repository's private security-reporting option if the owner has enabled it. Otherwise contact the owner through an existing private channel. This file does not claim private reporting has been enabled. Provide affected paths/commit IDs and impact without repeating credential values.

## Respond to an actual exposure

1. Notify the owner privately and revoke or rotate the affected credential at its issuer. Treat a valid public credential as compromised. Do not test it against production.
2. Remove the value from current files and replace it with a non-secret configuration reference. Check other branches, PR text, logs and artifacts.
3. Identify affected historical commits and refs. Plan any history rewrite with the owner, account for collaborators and PR references, and use GitHub's sensitive-data removal guidance. Do not force-push unrelated history just to hide a failed test.
4. Coordinate removal of cached or forked copies where possible. Deleting the latest file, closing a PR or changing visibility cannot recall existing clones or guarantee cache removal.
5. Rerun scanning, record only safe incident metadata, and add a regression control. Never declare an incident resolved merely because a current-file scan passes.

## CI boundary

Only standard GitHub-hosted ephemeral runners for public PRs. No production-connected self-hosted runner, cloud secret, privileged pull_request_target execution, deployment, automatic merge or write token for the scanner. Downloaded tooling is version/checksum pinned. Keep evidence small and retention bounded. Never upload raw secret findings as a public artifact.

### References

- Https://docs.github.com/en/code-security/concepts/secret-security/secret-scanning
- Https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository
- Https://github.com/gitleaks/gitleaks/blob/v8.30.1/LICENSE

## Identity and self-service company onboarding

Keep identity providers behind a common interface. Qualify each live provider before relying on it. External authentication proves the provider identity only. APBRA remains authoritative for company membership, capabilities and exact private-resource grants.

Apply these safeguards.

- Validate the qualified provider protocol/tokens according to the provider profile. Never trust client-supplied issuer, tenant, role or company claims.
- Persist a stable issuer-plus-subject/object identity binding (or equivalent qualified provider key). Mutable email/UPN is not the durable authorization key.
- Do not silently merge accounts from different issuers/providers because their email addresses match.
- Resolve active APBRA membership or an eligible invitation before offering self-service company creation.
- Create a new company/workspace and its initial `COMPANY_OWNER` membership in one server-authoritative, idempotent/auditable transaction.
- Email domain, UPN suffix, external tenant ID or IdP group membership never automatically grants company ownership, membership or resource access.
- Authentication, company membership, private-resource access, commercial entitlement, Power BI/Fabric consent and Azure management authority are distinct checks.
- Verified-domain join, enterprise SSO and SCIM/JIT require explicit company policy and separate qualification. Customer-admin action may be required for those enterprise integrations.
- Development/test identity mechanisms must fail closed outside their authorised local/test profile.

Merged APBRA-151/172 provide bounded local/CI company lifecycle and provider-neutral session implementation. APBRA-173A provides a portable protected-content storage foundation. This repository documentation does not prove live Entra integration, public signup, Azure Blob or hosted durability/recovery, hosted isolation or production session security. Those require separate APBRA-173 qualification and exact evidence.
