# Rattle Quota Pool

[![Native Rattle](https://github.com/asdat/rattle-quota-pool/actions/workflows/native.yml/badge.svg)](https://github.com/asdat/rattle-quota-pool/actions/workflows/native.yml)
[![Symbolic checks](https://github.com/asdat/rattle-quota-pool/actions/workflows/check.yml/badge.svg)](https://github.com/asdat/rattle-quota-pool/actions/workflows/check.yml)

An agent has 2,500 units left and needs 3,200. With a shared allowance of 1,000 and a per-request draw limit of 699, the request fails without spending anything. Raising the limit to 700 lets the same request succeed and leaves 300 in the pool.

## Allocation rule

Pass the shared balance followed by one private balance per agent on the command line. Each stdin line contains `agent_index request_id cost draw_limit`. Indexes start at zero. Request IDs start above zero and increase per agent. Gaps are allowed.

- The core takes the selected private balance, shared balance, last accepted ID, new ID, cost and limit. It returns both new balances, the high-water mark, both debits and an acceptance flag.
- A fresh positive charge succeeds exactly when the shortfall fits both the shared balance and the requested limit. The limit applies per request. Rejections preserve both balances and the ID.
- With zero initial spend, capacity equals all private balances plus the pool. Each committed step preserves that sum plus cumulative spend, treating untouched balances as a fixed term for that step.

The host must authorize the agent and limit, serialize access to the pool and commit balances and ID together. Two workers reading the same stale pool can overspend. This library supplies no database lock.

## Run the example

Use Rust 1.92.0 on a Unix shell. The CLI runs the executable subset of the [Rattle function](quota/src/lib.rt) with contracts stripped and overflow checks enabled.

```sh
./compile.sh
rustc --edition 2024 -C overflow-checks=yes replay.rs -o build/replay
build/replay 1000 2500 100 < tests/demo.txt
```

[Sample input](tests/demo.txt) · [Expected output](tests/demo.expected)

## Inspect the evidence

1. [Native Rattle](.github/workflows/native.yml) builds the original source with AnTT on changes to the core or its proof files. Inspect the ten postconditions and the [proof module](quota/proofs/Lib.antt). To reproduce on a configured Linux runner, set RATTLE_HOME to a bootstrapped Rattle checkout and run `./native.sh`.
2. [Symbolic checks](.github/workflows/check.yml) compare the source and checked Rust MIR across all u64 arguments. [Z3 queries](proof/verify.py) search for arithmetic errors, contract violations, disagreements between the two representations and deviations from a separate specification. An unknown result fails the job. Download the MIR and SMT-LIB files from the workflow run.
3. [Reference tests](tests/reference.rs) exercise a finite boundary grid. [Mutation tests](tests/mutations.py) require a counterexample for each deliberately broken implementation. See the [expected transcript](VERIFICATION.txt).

```sh
python3 -m venv build/venv
build/venv/bin/pip install z3-solver==4.15.4.0
PYTHON=build/venv/bin/python ./check.sh
```

The proof target is the pure decision function. The CLI, storage, network and host integration are outside the proof. The symbolic path trusts the restricted interpreters, rustc and Z3. Rattle is a research preview.

[Token Meter](https://github.com/asdat/rattle-token-meter) · [Usage Ledger](https://github.com/asdat/rattle-usage-ledger) · [All projects](https://github.com/asdat/awesome-rattle) · [Apache 2.0](LICENSE)
