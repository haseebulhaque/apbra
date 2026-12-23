# APBRA-27 local API planning record

[APBRA-27](https://arkitektz.atlassian.net/browse/APBRA-27) describes an earlier local API proposal. Its [task contract](../../tasks/APBRA-27-build.json) is a planning draft. Use the [API guide](../../apps/api/README.md) for current setup and the [implementation baseline](../decisions/implementation-baseline.md) for product status.

The proposed scope covered locked dependencies, local configuration, safe errors and separate liveness and readiness checks. It granted no authority for cloud provisioning, provider requests, production data or deployment. Any future implementation requires current sources, a verified base, explicit path authority and a reviewed CI transition. Keep the bootstrap controls in place.

## Original acceptance criteria

These criteria preserve the original identifiers for traceability. Each requires its own execution evidence.

| ID | Proposed check |
| --- | --- |
| B27-01 | Clean checkout resolves/installs under an exact lock. Repeat locked install produces no lock diff. |
| B27-02 | Missing/invalid/unknown APBRA_ configuration fails clearly without revealing supplied values. |
| B27-03 | Local bind remains loopback. Unsupported production/live-AI mode is rejected. |
| B27-04 | Liveness is 200 even when an injected dependency fails. No external probe is called by liveness. |
| B27-05 | Readiness is 200 only when all required probes pass, 503 on failure/timeout, within its total bound. |
| B27-06 | A real PostgreSQL/Azurite run is recorded separately from labelled test-double results. |
| B27-07 | Safe 404/405/422/500 envelopes and valid correlation IDs. Synthetic credential values absent from bodies/logs. |
| B27-08 | No database migration/model/cloud/provisioning side effect on import, startup or health calls. |
| B27-09 | Retained CI gates fail for omitted tests, ignored exit codes, unauthorized paths or a missing scan. |
| B27-10 | README/local-development commands match the implemented package and actual evidence. |
