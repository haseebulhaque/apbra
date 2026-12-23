# Offline regression checks

Use the [harness](harness.py) to record repeatable engineering tests on synthetic data. Keep the sales fixture separate from held-out cases. Record changes to the inventory, applicability or scoring method before comparing runs. Test the actual product through the [signed-in browser](../../../MVP-ACCEPTANCE-CRITERIA.md).

## Run and record

Run `python tests/bootstrap/evaluation/harness.py --report artifacts/evaluation/RUN_NAME.json` from the repository root with a unique run name. Until an adapter executes a case the inventory records only a plan. Retain every attempt, including failures and retries.

Record execution and candidate references, expected and observed outcomes, method, reviewer, evidence, elapsed milliseconds, usage and cost. Measure elapsed time with a monotonic clock. Record the actual versions of the model, deployment, prompts, schemas, retrieval sources, generator and checks where available. Leave unavailable values empty with a reason.

## Fixed datasets and browser requests

The historical sales v1.0.0 pack contains six synthetic source files, schemas, clarification examples and expected calculations. Its manifest protects every member including the original notes. Treat the pack as fixed test data. It cannot define current requirements, approve service access or establish product acceptance.

For the separate sales browser test, select only the three authorised CSVs in the ordinary file picker. Describe the desired charts in the request. The agent should infer the joins, ask questions and generate the requested visuals from those sources. No filename or fixture value may trigger special product behaviour.

## Interpret results

- Count one current outcome per applicable case. PASSED, FAILED, ERRORED and UNSUPPORTED count as executed. BLOCKED and NOT_RUN do not. Planned cases include applicable and excluded cases.
- Record provider errors and timeouts as ERRORED. Malformed output and refusal of supported requests are FAILED. A correct safe refusal can pass the refusal test without counting as successful generation.
- Report passes divided by executions alongside executions divided by applicable cases. With no executions the rate is unavailable. A mandatory set must be nonempty and every applicable mandatory case must pass.
- For each metric use its applicable cases. Distinguish first attempts from final repairs. Count each expected reference once when calculating retrieval recall. Use deterministic checks for citations and precedence. A model score alone cannot establish access, runtime behaviour, file integrity, business acceptance or release readiness.
- Include failed attempts and retries in latency and cost. Record sample size, range, mean, population standard deviation and nearest-rank p95. Group costs by currency, rate version, kind and basis. Report missing costs separately. With no successful release, cost per release is unavailable.

## Evidence

Keep sanitised evidence under `tests/` or `artifacts/`. Never export provider responses, credentials, private conversations or signed links. Derive summaries from the recorded attempts. Check the referenced evidence independently.

See the [harness tests](../test_evaluation.py) and [engineering instructions](../../../AGENTS.md) for verification. These checks do not establish live report delivery or control whether a user can download an authorised report.
