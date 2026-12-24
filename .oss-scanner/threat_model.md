# Threat model: Rattle Quota Pool

A quota kernel (`quota/src/lib.rt`) that charges one agent's private allowance first and draws any shortfall from a shared pool, up to a per-request ceiling. It has no I/O, storage or network code. It is a research prototype.

## In-scope code

- `quota/src/lib.rt`: the Rattle kernel and its contracts. Main target.
- `proof/verify.py`, `proof/source.py`, `proof/mir.py`: the independent specification and the two symbolic interpreters. A soundness gap here is a finding.
- `check.sh`, `compile.sh` (if present), `tests/mutations.py`, `tests/*.txt` and `tests/*.expected`: the pipeline that strips contracts, compiles checked MIR and compares outputs.
- `replay.rs`: the example host. In scope only for parsing and for keeping exactly the state the kernel returns.
- `quota/proofs/Lib.antt`, `quota/BUILD.bazel`, `native.sh`: the native AnTT proof wiring.

## Adversarial inputs

- Every request field of `step`: `id`, `cost`, `ceiling`, any u64. The host authorizes the agent and the ceiling.
- Any u64 balances and watermark.
- Request lines and arguments of the example host `replay.rs`.

The host is trusted to pass back the state the kernel returned and to serialize calls. Within that model, an attacker controls every command field.

## Properties that must hold

- Exact debits: private debit plus shared draw equals the cost; balances fall by exactly those debits.
- Priority: the shared pool is touched only after the private allowance is exhausted; the draw never exceeds the ceiling.
- Replay: accepted IDs strictly increase; atomic rejection; completeness when the request fits.
- No overflow on any u64 input.

## Out of scope

- Authentication and authorization of callers, roles and agents. Every README makes the host responsible for this; the kernel trusts the values it is given.
- Storage, crash recovery, concurrency and serialization of transitions. The host must serialize calls and commit every returned field atomically; two workers reading stale state can break the global invariants by design.
- Bugs in the upstream Rattle compiler, AnTT, rustc or Z3. Report those upstream (https://github.com/anthropics/rattle). A bug in this repository's own checkers (`proof/*.py`, `check.sh`, `compile.sh`, `tests/mutations.py`) that lets a wrong kernel pass *is* in scope.
- The GitHub workflows that bootstrap the compiler (hours of CPU on hosted runners) and their runtime cost.
- Behaviour the README documents as a limitation, unless the code does something different from the documentation.
- Choice of the ceiling: the host authorizes it per request.

## Severity rubric

- **Critical:** An accepted request whose debits do not equal its cost, or which draws more than the pool holds (units created).
- **High:** A draw above the ceiling, a shared draw while private allowance remains, a replayed ID accepted, a rejected request that changes state, or a reachable overflow or panic. A checker bug that lets such a kernel pass `./check.sh`.
- **Medium:** A request that fits both balances and the ceiling but is rejected.
- **Low:** Documentation mismatches; crashes of the example host on malformed input.

## Useful proof-of-concept types

- A Rust test that includes the contract-stripped kernel (`include!("build/quota.rs")`, produced by `./compile.sh` or `./check.sh`) and asserts on a concrete input tuple.
- A stdin transcript for the example host (`build/replay POOL ALLOWANCE... < requests`) and the output line that violates the README.
- A Z3 model: a satisfying assignment for the negation of a property in `proof/verify.py`, or a property that is missing and the model that breaks it.
- A deliberately broken kernel that `./check.sh` still accepts (a missing case in `tests/mutations.py`). This demonstrates a checker soundness gap.

Run the suite offline with `docker build -f .oss-scanner/Dockerfile -t oss-rattle-quota-pool . && docker run --rm --network none oss-rattle-quota-pool`.
