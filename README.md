<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.png">
  <img src="assets/banner-light.png" width="100%" alt="agent-governance-kit. Three small guardrails for agents that change real systems.">
</picture>

[![CI](../../actions/workflows/ci.yml/badge.svg?branch=main)](../../actions/workflows/ci.yml)

Getting an agent to do the work is the easy part. The hard part is knowing when to believe it. These are three
short, typed pieces of reference code, each with tests, for the three ways that goes wrong.

There is nothing to install. Each file takes a few minutes to read. Copy the idea, not the code.

| When this goes wrong | Use this | Code |
|---|---|---|
| **Review approves the wrong thing.** The branch moved after the reviewer looked, or the reviewer is the model that wrote it. | A [review gate](docs/patterns.md#1-review-gate-over-a-frozen-artifact) that accepts one frozen version and recomputes the verdict | [TypeScript](typescript/src/review-gate.ts) · [tests](typescript/test/review-gate.test.ts) |
| **Reports turn silence into success.** A check that never ran drops out of the summary. | [Evidence-graded reports](docs/patterns.md#2-evidence-graded-reports), where a missing check is not a pass | [Python](python/govkit/evidence.py) · [tests](python/tests/test_evidence.py) |
| **Errors become retries.** A write times out, the agent tries again, and the change lands twice. | [Rollback-first changes](docs/patterns.md#3-rollback-first-changes) that record the undo before the first write | [Python](python/govkit/rollback.py) · [tests](python/tests/test_rollback.py) |

## How a change moves

The main path of the third pattern. A timeout is `UNKNOWN`, and the only way out is to look at the live system.

```mermaid
stateDiagram-v2
    PLANNED --> INTENT_RECORDED: record the undo
    INTENT_RECORDED --> APPLIED: it landed
    INTENT_RECORDED --> UNKNOWN: it timed out
    UNKNOWN --> APPLIED: look, it landed
    UNKNOWN --> NOT_APPLIED: look, it never ran
    APPLIED --> ROLLED_BACK: undo
```

[Every state, rule and trade-off](docs/patterns.md)

## Run it

Python 3.11 or newer, standard library only:

```sh
cd python && python3 -m unittest discover -s tests
```

Node.js 22.18 or newer, which runs the TypeScript directly:

```sh
cd typescript && npm ci --ignore-scripts && npm test
```

## Also here

- **[Android to Google Play](docs/android-play-internal.md):** a reusable workflow that builds a signed bundle and uploads it to a testing track.
- **[`tools/hygiene_check.py`](tools/hygiene_check.py):** scans tracked text files and commit metadata for non-documentation IP addresses, personal emails, home paths and secrets. It does not read binary files or older revisions, and it catches mechanical leaks, not meaning, so a person still reads what gets published.

## Limits

This is reference code. The ledger is in memory, one process applies each change, and nothing here survives a
crash. The gate trusts the names and digests it is given. [More on the trade-offs](docs/patterns.md#trade-offs).

[Report a security problem](SECURITY.md) · [MIT license](LICENSE)
