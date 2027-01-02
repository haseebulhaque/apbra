# APBRA · AI-powered Power BI report automation

APBRA is a workspace for asking for an editable Power BI report, discussing the request and keeping each version available for download. The organisation selects its Foundry agent under **Administration → Tenant settings → AI agent**. That agent and its authorised tools create the complete report.

**What works today**

[PR 238](https://github.com/haseebulhaque/apbra/pull/238) merged support for an explicitly configured tenant report service. A signed-in user in the isolated local integration generated and downloaded two original editable projects through Foundry. Both downloads matched after signing back in. The default installation leaves this service off. See [what has been verified](docs/decisions/implementation-baseline.md) and [the browser checks](MVP-ACCEPTANCE-CRITERIA.md).

**While testing the current build**

Put all initial instructions in the goal. Wait for the report screen to finish loading before selecting a UTF-8 CSV. Add one at a time and check each saved name. Use **Request changes** for later corrections. The separate **Add more requirements** field saves notes that can be absent from the agent’s input.

## How a report request works

1. Start a private request in **Create report**. Describe the business question and attach the data the agent may use.
2. Review the agent’s understanding, answer its questions and confirm the request.
3. Ask the agent to generate the report. APBRA passes the confirmed request, the complete conversation for that request and the authorised inputs to the configured agent.
4. Download the original Power BI project from APBRA. Open it in Power BI Desktop and refresh the data on first open when needed.
5. Ask for changes in the same conversation. Each revision gets its own version. Previous versions remain available for download and restore.

Requests start private. The MVP requires equal co-ownership when you explicitly share with a colleague in your organisation. The current interface offers View and Edit. Neither grants full co-ownership.

## How we test report delivery

Use the same signed-in browser journey for every request. Start with maintenance and then test sales. Never build a shortcut for a test case into APBRA or the agent. Direct API calls and prepared files cannot demonstrate [browser acceptance](MVP-ACCEPTANCE-CRITERIA.md).

## Run the local application

These steps start the base application. Live generation needs the configured test environment. Clean installation of the report service, database upgrades and full recovery are [post-MVP work](https://arkitektz.atlassian.net/wiki/spaces/APBRA/pages/4063868).

Use synthetic data in a fresh local environment with Docker Compose, Node.js 24 and OpenSSL. Check that ports 54321, 8000 and 5173 are available. Preserve existing preview environments, passwords and volumes.

The [Compose configuration](compose.yaml) reads the settings in the [API environment template](apps/api/.env.example). For a new isolated stack, use the template for local defaults and supply the database and session secrets in the current shell. The API container reaches the database through the Compose service name. Keep credentials out of tracked files and command output.

```sh
export COMPOSE_PROJECT_NAME="apbra-docs-$(openssl rand -hex 6)"
export APBRA_POSTGRES_PASSWORD="$(openssl rand -hex 24)"
export APBRA_SESSION_SECRET="$(openssl rand -hex 32)"
export APBRA_DATABASE_URL="postgresql+psycopg://apbra:${APBRA_POSTGRES_PASSWORD}@postgres:5432/apbra"
docker compose --env-file apps/api/.env.example up --build postgres api
```

In a second terminal, check the API and start the web client from the repository root.

```sh
curl --fail http://127.0.0.1:8000/api/health
npm --prefix apps/web ci --ignore-scripts
npm --prefix apps/web run dev -- --strictPort
```

Open [the local application](http://127.0.0.1:5173/). The template leaves live generation disabled. A local sign-in or saved request establishes only that part of the journey. Keep the project name and original database password privately for this stack. Run later Compose commands with the same project name and environment file to avoid touching another preview. Removing its volumes deletes local work.

## Documentation

| Question | Read |
| --- | --- |
| What should users be able to do? | [Requirements](REQUIREMENTS.md) and [acceptance checks](MVP-ACCEPTANCE-CRITERIA.md) |
| Who creates the report? | [Architecture](ARCHITECTURE.md), [agent contract](AI-RAG-SPEC.md) and [Power BI delivery](POWERBI-GENERATION-SPEC.md) |
| How do requests, conversations and files relate? | [Data model](DATA-MODEL.md) |
| How do I work on the application? | [Web guide](apps/web/README.md), [API guide](apps/api/README.md), [engineering handoff](docs/engineering/codex-handoff.md) and [repository instructions](AGENTS.md) |
| What information can I publish? | [Security policy](SECURITY.md) |

[Confluence 03.08](https://arkitektz.atlassian.net/wiki/spaces/APBRA/pages/9404417) defines the report contract. [Jira APBRA-160](https://arkitektz.atlassian.net/browse/APBRA-160) tracks delivery. GitHub records code, review and test evidence.

## Licence

The repository is public. No open-source licence has been selected.
