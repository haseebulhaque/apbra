# APBRA API

The API authenticates users, resolves their organisation and checks private request access. It coordinates the conversation with the agent selected under **Administration → Tenant settings → AI agent**. Foundry and its authorised tools generate and compile the editable project.

Read the [report contract](../../REQUIREMENTS.md) and [implementation status](../../docs/decisions/implementation-baseline.md) before changing the service. The signed-in browser retrieved both live originals and downloaded identical copies after signing back in. [PR 238](https://github.com/haseebulhaque/apbra/pull/238) merged the integration for configured development and test environments. See the [delivery record](https://arkitektz.atlassian.net/wiki/spaces/APBRA/pages/6422580) for the tested revision.

## Request handling

- Derive internal user and organisation IDs from the current session and membership. Check request rights before disclosure, saving a result and serving a download.
- Keep one request ID, the complete user-facing conversation and versioned input references. Send the full permitted conversation, confirmed requirements, authorised source data and internal identifiers. Create a separate session and generation ID for each attempt, including retries.
- Resolve the tenant connection on the server. Match the returned file to this response and attempt. Fetch it immediately. Protect the original bytes, length, digest and version. A failed transfer preserves previous versions.
- A user may download the original independently of business-quality or publication decisions. The current interface offers View and Edit. Equal co-ownership of explicitly shared requests remains an MVP requirement.

## Tenant connection

Tenant settings and version history expose non-secret configuration. The credential operation returns masked status. Keep the deployment keyring and provider secrets outside source control, browser responses and logs. Deployment defaults can seed a new development tenant. Subsequent ordinary operations use its saved settings.

## Local setup

These instructions start the base API. The existing report demo uses an explicitly configured service and a separate database. The clean migration through 20261108_18 did not create the report history table. Clean installation, migration and operational recovery are [post-MVP work](https://arkitektz.atlassian.net/wiki/spaces/APBRA/pages/4063868). Preserve the existing demo and its data.

Follow the [isolated local setup](../../README.md#run-the-local-application) in a fresh shell. Keep its unique Compose project name and environment for the commands below. The health endpoint checks database reachability. Use separate disposable data for automated tests. Do not reset developer or stakeholder volumes.

## Synthetic identities

The local issuer offers five selectors through the normal authorization-code + PKCE redirect path:

- `owner`: active owner in Acme Synthetic; can issue invitations.
- `member`: active member in Acme Synthetic; has no automatic access to the owner's private cases.
- `uninvited`: authenticated identity without membership; may accept an invitation addressed to its exact subject.
- `creator`: separate authenticated identity without membership, reserved for deterministic first-company creation tests.
- `foreign`: owner in Beta Synthetic; cannot discover Acme private cases.

`GET /api/auth/providers` advertises safe labels and these selectors only when the server runs in development/test. Browser hostname is not the control. Selectors do not inject an actor into API requests; the API validates the redirect transaction and provider response, creates a protected APBRA session, and resolves current membership on every protected request.

## Qualified hosted identity profile

Deployment-owned `APBRA_OIDC_PROFILES_JSON` is an exact list of qualified profiles. Each entry has a stable `profile_id`, truthful `display_label`, `provider_kind` (`ENTRA_EXTERNAL_ID` in this first package), exact `issuer`, HTTPS `discovery_url`, application `client_id`, minimal `scopes` (`openid`, `profile`, optionally `email`), `enabled`, optional server-side `credential_env` reference and any separately qualified additional HTTPS endpoint origins. A Company Owner, Tenant Settings value, browser parameter, token header or invitation cannot add an issuer or JWKS trust root. The old standalone `APBRA_OIDC_ISSUER`/static `APBRA_OIDC_JWKS_JSON` fields do not qualify a hosted profile and cannot start hosted mode by themselves.

Use the actual External ID external-tenant authority and discovery document, not an invented generic Microsoft issuer. The server checks exact metadata issuer, allowed authorization/token/JWKS endpoints, RS256 keys and bounded metadata/key caches; an unknown key triggers one trusted refresh. It sends authorization code plus PKCE S256, state and nonce, and validates the signed ID token before binding `profile_id` + issuer + subject. Never use email, UPN, domain, Entra tenant or IdP group as membership authority. No Graph, Power BI/Fabric or Azure Resource Manager scopes are requested for basic login. A protected deployment credential may be injected into the referenced environment variable outside source control; do not put a real secret in this repository or in the profile JSON. Certificate/private-key client authentication and managed-secret operations need separate qualification if required by the chosen live deployment.

`GET /api/auth/login?profile_id=...` selects only an enabled server-qualified profile. `GET /api/auth/callback` consumes its browser-bound one-use transaction and establishes a new opaque APBRA session; provider tokens are neither returned to browser code nor retained. `GET /api/auth/session` returns only safe APBRA identity, CSRF, membership and company-selection state, with no provider subject. `POST /api/auth/select-company` accepts only an existing active membership of the authenticated identity. `POST /api/auth/logout` revokes the local APBRA session and clears the HttpOnly cookie; it does not guarantee sign-out from the external provider or revoke that provider's browser session. Mutating APIs require the session-bound CSRF token and protected operations recheck current membership and exact private-resource grants. A no-membership session reports `COMPANY_CREATION_AVAILABLE`; the bounded first-company flow requires a current authenticated session and rechecks eligibility at submission.

## First-company and membership lifecycle

An authenticated identity with no active company membership can call `POST /api/companies` with a validated display name and `Idempotency-Key`. The server derives the creator from the APBRA session. The browser cannot choose the company ID, identity, role, issuer, provider subject or initial settings. A single PostgreSQL transaction creates the company, its first `COMPANY_OWNER` membership, immutable Tenant Settings version 1 and current pointer, a durable identity-scoped replay record, creation audit and the selected session membership. The same identity, key and canonical name return the committed result on retry; a different command with the same identity/key conflicts. Concurrent first-company requests serialize on the identity. A company name is presentation data, not evidence of legal ownership, domain authority or external tenant control.

A new organisation starts with its own versioned settings. Configure the authorised agent in Tenant settings before using a live connection. Keep development and test seed values separate from ordinary organisation configuration. An agent selection never grants report access.

`GET/PATCH /api/profile` exposes and updates only the authenticated identity's mutable display name. Provider profile, issuer and subject stay immutable security identity. Company-scoped membership management cannot use a browser-supplied role or membership ID to cross company boundaries. A `COMPANY_ADMIN` cannot deactivate or promote a `COMPANY_OWNER`, and an ordinary deactivation cannot leave a company without an active owner. Membership does not grant access to every private case: exact case grants remain independently checked. Invitation replay cannot reactivate an inactive membership, and a stale selected membership must be recomputed from current active memberships before a company is presented.

This is a bounded local/CI product implementation. It does not establish legal company ownership, public signup safety, live Entra qualification, production recovery, cloud hosting, paid generation, Power BI Desktop validation or connected publishing.

The migration labels older identities and sessions `legacy-unqualified` without guessing an Entra mapping. Only the exact local/test issuer may reuse a legacy identity during deterministic bootstrap compatibility. Existing session rows expire under their existing TTL and continue to require current identity, membership and resource checks; there is no blanket session-revocation migration. Live Entra configuration, credentials, actual user flow, hosted infrastructure and provider runtime behavior remain unverified until separately approved and exercised.

## OIDC response-issuer policy

Development and test use `APBRA_OIDC_RESPONSE_ISSUER_POLICY=required`: the callback must contain exactly one non-empty `iss` value matching the transaction-bound issuer. A hosted provider can be qualified offline with `single_issuer_compatibility` only when that deployment is configured for one exact trusted upstream issuer and trusted provider metadata does not advertise or require the RFC 9207 authorization-response issuer parameter. This is an explicit provider profile, not an automatic consequence of using the hosted application profile.

Every login transaction is bound to the initiating browser, qualified profile, issuer, client ID, redirect URI, nonce, PKCE verifier, trusted discovery configuration and response-issuer policy. A relevant configuration change invalidates the transaction. Any callback `iss` that is present must still be unique, non-empty and an exact match. Signed ID-token algorithm, issuer, audience/applicable authorized party, nonce, expiry and subject validation remains mandatory in both policies. Compatibility mode is accepted only when exactly one qualified profile is enabled.

The bounded compatibility path has deterministic offline coverage using controlled provider metadata, signed test tokens and a substituted token transport through the real callback. It is not live Microsoft Entra External ID interoperability evidence, and it does not authorize a hosted service, real credentials or cloud spend.

## Protected content storage (APBRA-173A)

Evidence, reference images and generated candidate ZIPs use behavior-level
`EvidenceObjectStore` and `ArtifactObjectStore` contracts. The application
constructs hardened local adapters only in development/test. A hosted runtime
must inject separately qualified durable adapters through `create_app`; without
them, protected content operations fail closed. APBRA-173A does not implement an
Azure Blob adapter or qualify hosted durability.

The database remains authoritative for company, case, evidence, attempt and
artifact identity. Services authorize against current membership and private
resource grants before resolving an opaque storage key. A key is never a
download credential. Returned bytes are checked against database-bound SHA-256
digests and artifact size even when an adapter reports a successful read.
Writes are verified before metadata commit. On a database failure, uncommitted
bytes are deleted on a best-effort basis; a process failure may leave unreachable
bytes for later governed cleanup. This is not a distributed transaction. Exact
evidence/reference restoration retains the original database identity and
digest. No public object URLs, browser storage credentials or Tenant Settings
storage secrets are introduced.

Existing storage keys and database columns remain unchanged, so this package
has no database migration or third-party dependency. Local filesystem adapters
remain development/test-only and retain private-root, no-symlink and integrity
checks. Hosted backup, object lifecycle and recovery qualification are separate
APBRA-173 work.

## Backend verification

Use the committed lock and a real PostgreSQL 17 database. SQLite and in-memory persistence are not substitutes for these tests.

Backend tests reset only a dedicated loopback database named `apbra_test`. It must be distinct from both the manual preview database (`apbra`) and the browser database (`apbra_e2e`). Target-changing libpq environment variables and connection query options are rejected before Alembic can connect or run DDL.

```sh
docker compose --env-file apps/api/.env.example exec postgres createdb -U apbra apbra_test
export APBRA_TEST_DATABASE_URL="postgresql+psycopg://apbra:${APBRA_POSTGRES_PASSWORD}@127.0.0.1:54321/apbra_test"
uv --directory apps/api lock --check
uv --directory apps/api sync --frozen --python 3.13
uv --directory apps/api run --frozen ruff check .
uv --directory apps/api run --frozen mypy
APBRA_DATABASE_URL="$APBRA_TEST_DATABASE_URL" uv --directory apps/api run --frozen alembic upgrade head
uv --directory apps/api run --frozen pytest
```

## Provider activation

Keep bridge timeouts, storage roots, input policies and generation settings within their issued scope. A configuration read does not establish runtime access or file retrieval. A provider call requires the applicable authority, current tenant access and usage limits. Never expose provider credentials to the browser or promote a test route into shared configuration.
