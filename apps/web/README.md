# APBRA web application

Use **Create report** to describe a business goal, review the agent’s understanding and download the editable project. The local integration passed the signed-in browser journey with live Foundry responses. See the [delivery checkpoint](https://arkitektz.atlassian.net/wiki/spaces/APBRA/pages/6422580) for the scope of that test and the [acceptance checklist](../../MVP-ACCEPTANCE-CRITERIA.md) for outstanding checks.

## User journey

1. Sign in and select the organisation. Start a private request from **Create report**.
2. Include all initial requirements in the goal. Wait until the request has finished loading before attaching UTF-8 CSV files. Export each workbook sheet you need as a separate CSV. Save files individually and check each filename before review. If a file fails, check what has already been saved before selecting the missing file again. Use **Request changes** for corrections. Notes under **Add more requirements** may be missing from the agent’s request.
3. Ask the organisation’s Foundry agent for its understanding. Review questions and answers in the conversation. Correct the interpretation and explicitly confirm the request.
4. Generate and download the original project from APBRA. When needed, show a short first-open instruction to refresh the data in Power BI Desktop.
5. Request changes in the same conversation and return to earlier versions for download or restore.

The current interface offers View and Edit. Before introducing equal co-ownership, explain that sharing will give the colleague access to the complete conversation, source data, versions, modifications, downloads, restore and sharing controls.

The server resolves **Administration → Tenant settings → AI agent**. Users need no Foundry account or provider credentials. A user who cannot administer the connection needs a useful next step when the agent is unavailable. An authorised administrator should be able to find the affected setting.

A missing file, a pending answer and a saved report are different states. Show the real outcome, preserve the previous successful version and let the user continue. Users can download an original that needs correction.

## Local development

Follow the [local stack instructions](../../README.md#run-the-local-application). The development client proxies API traffic to `http://127.0.0.1:8000` by default. `APBRA_API_URL` changes the local proxy target. Keep live agent credentials out of the client.

Run these checks from the repository root with the locked dependencies.

```sh
npm --prefix apps/web ci --ignore-scripts
npm --prefix apps/web test
npm --prefix apps/web run build
npm --prefix apps/web run build:semantic-bridge
npm --prefix apps/web run build:generation-bridge
```

## Product acceptance

Use the signed-in browser and normal file picker for each new [acceptance request](../../MVP-ACCEPTANCE-CRITERIA.md). Enter the goal, review, confirm, generate and download in the UI. Keep direct backend calls, seeded requests and test-specific agent behaviour out of this journey.

## Isolated browser tests

Playwright starts its own web and API processes on loopback ports 15173 and 18000. It resets and reapplies database migrations. Use only a fresh, disposable database named `apbra_e2e`. Never point the suite at a preview, a user database or the backend test database.

Use the API virtual environment from the locked API dependencies, an installed Playwright Chromium browser and a separate local PostgreSQL test service. Create the disposable database once, then provide the test database URL and a fresh test-session secret in the shell. The example assumes the dedicated test server uses the local Compose defaults and that `APBRA_POSTGRES_PASSWORD` is already set privately.

```sh
export APBRA_E2E_DATABASE_URL="postgresql+psycopg://apbra:${APBRA_POSTGRES_PASSWORD}@127.0.0.1:54321/apbra_e2e"
export APBRA_E2E_SESSION_SECRET="$(openssl rand -hex 32)"
npm --prefix apps/web run test:e2e
```

The URL must use a loopback host, an explicit port and the isolated database name, without query options. Do not set environment variables that redirect PostgreSQL connections. Keep traces, test files and outputs outside the repository. See the [browser configuration](playwright.config.ts) and [CI workflow](../../.github/workflows/bootstrap.yml) for the exact environment.

Use the [browser acceptance checklist](../../MVP-ACCEPTANCE-CRITERIA.md) for a live run. A simulated reply can exercise access checks and error recovery. Only the configured agent can demonstrate live generation.
