# APBRA architecture

## Who does what

| Component | Responsibility |
| --- | --- |
| Web application | Present the organisation workspace, request, sources, conversation, confirmation, versions and downloads. |
| APBRA server | Authenticate the user, enforce organisation and request permissions, resolve the tenant’s agent, coordinate each request and store its conversation and original files. |
| Foundry agent and authorised tools | Understand the business question, ask for clarification, analyse the authorised data, design the report, generate it and compile the editable project. |
| User or co-owner | Confirm the requirement, download the report, decide whether it answers the question and request changes. |

## Request and response

1. **Establish access.** APBRA uses the authenticated session, current organisation membership and private request permissions. A browser-supplied ID or prompt cannot grant access.
2. **Resolve the agent.** The server reads the current organisation’s versioned Tenant settings. Credentials stay server-side. An unavailable connection produces an actionable status for the user or administrator. Never silently substitute another organisation’s configuration.
3. **Send the request.** For each exchange, send the complete permitted conversation for this request and only its authorised inputs. Use internal IDs for the acting user, organisation and request.
4. **Clarify and confirm.** Preserve both sides of the exchange. The user reviews the agent’s understanding and confirms the scope. On Generate, recheck access and use a separate Foundry session and a unique generation ID for each attempt. Include the target report version ID, the confirmed scope and the selected prior version for changes.
5. **Receive the result.** Match the provider response and its file reference to the pending attempt. Retrieve the file through the configured connection immediately. Keep the original bytes unchanged.
6. **Save and serve.** Check current access before saving and on each subsequent download. Store the original privately with its size and digest, linked to the responsible user, organisation, request, version and attempt. The user can reopen it after the provider session ends.

The same flow supports a correction by the creator or another co-owner. Only the selected request’s conversation and authorised material cross the provider boundary.

## Handling failures

An agent question is a conversation turn. An answer without a file cannot complete a generation attempt. A failed transfer leaves the previous version intact. A response that belongs to another request or organisation cannot be attached to the current request.

Report accuracy is a user decision. APBRA may handle the file as untrusted content without executing it. It does not compile a substitute or decide whether the visual design, model or business interpretation is good enough for download.

## Implementation and deployment boundaries

The repository includes a React/Vite client, a FastAPI service, PostgreSQL and protected file storage. [Implementation status](docs/decisions/implementation-baseline.md) identifies outstanding work. [The data model](DATA-MODEL.md) describes ownership and history independently of storage technology.

Keep the identity and storage interfaces provider-neutral. Provider SDKs belong at the integration boundary. Public clients receive no provider credentials. Keep organisation data inside its authorised environment and minimise information shared with administration services.

The [deployment architecture](https://arkitektz.atlassian.net/wiki/spaces/APBRA/pages/9568258) covers shared cloud, dedicated and qualified private environments. [Entitlements](https://arkitektz.atlassian.net/wiki/spaces/APBRA/pages/9535525) constrain supported capabilities while individual permissions govern access to each resource. Hosting, publishing, gateways and customer credentials require separate qualification.

[Report contract](https://arkitektz.atlassian.net/wiki/spaces/APBRA/pages/9404417) · [Agent interface](AI-RAG-SPEC.md) · [Power BI delivery](POWERBI-GENERATION-SPEC.md)
