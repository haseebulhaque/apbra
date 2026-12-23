# Public repository transition

APBRA-85 and APBRA-127 covered public repository safety in GH-PUBLIC-20260916-01. The owner selected public visibility and free tooling. The change introduced the [security policy](../../SECURITY.md), ignore rules and a checksum-pinned standalone scanner. Visibility alone conferred no deployment or spending authority.

## Recorded results

- A local clone failed during DNS resolution. [Hosted run 35061955221](https://github.com/haseebulhaque/apbra/actions/runs/35061955221) misclassified the scanner script name as a secret reference. The correction included regression tests.
- [Hosted run 35062142119](https://github.com/haseebulhaque/apbra/actions/runs/35062142119) passed 42 tests at `3e03563ccad677b408bb3e76af21256c2a924eee`. Gitleaks 8.30.1 reported no findings across 32 tracked files and eight reachable commits including the test merge.
- This review did not cover native alerts, every comment, inaccessible commits, forks or caches. It established no credential exposure or rotation.

Use the [solo-owner process](../decisions/solo-owner-process.md) and [current controls](repository-controls.md) for release decisions. Every new revision needs fresh evidence.
