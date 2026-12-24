# Threat model: Rattle Token Meter

A pricing kernel (`meter/src/lib.rt`) that charges input, cached and output tokens at integer per-token rates and returns each charge and the total. It has no I/O, storage or network code. It is a research prototype.

## In-scope code

- `meter/src/lib.rt`: the Rattle kernel and its contracts. Main target.
- `proof/verify.py`, `proof/source.py`, `proof/mir.py`: the independent specification and the two symbolic interpreters. A soundness gap here is a finding.
- `check.sh`, `compile.sh` (if present), `tests/mutations.py`, `tests/*.txt` and `tests/*.expected`: the pipeline that strips contracts, compiles checked MIR and compares outputs.
- `replay.rs`: the example host. In scope only for parsing and for keeping exactly the state the kernel returns.
- `meter/proofs/Lib.antt`, `meter/BUILD.bazel`, `native.sh`: the native AnTT proof wiring.

## Adversarial inputs

- All six arguments of `step` (token counts and rates), any u64. Counts come from model providers or clients.
- Usage lines of the example host `replay.rs`.

The host is trusted to pass back the state the kernel returned and to serialize calls. Within that model, an attacker controls every command field.

## Properties that must hold

- Exact charges: `(input − cached) × regular_rate + cached × cache_rate + output × output_rate`, no rounding.
- Bounds: counts and rates at most 10^9 and `cached ≤ input`, otherwise rejection with six zeros.
- Completeness: every in-range input is accepted; no overflow on any u64 input.

## Out of scope

- Authentication and authorization of callers, roles and agents. Every README makes the host responsible for this; the kernel trusts the values it is given.
- Storage, crash recovery, concurrency and serialization of transitions. The host must serialize calls and commit every returned field atomically; two workers reading stale state can break the global invariants by design.
- Bugs in the upstream Rattle compiler, AnTT, rustc or Z3. Report those upstream (https://github.com/anthropics/rattle). A bug in this repository's own checkers (`proof/*.py`, `check.sh`, `compile.sh`, `tests/mutations.py`) that lets a wrong kernel pass *is* in scope.
- The GitHub workflows that bootstrap the compiler (hours of CPU on hosted runners) and their runtime cost.
- Behaviour the README documents as a limitation, unless the code does something different from the documentation.
- Duplicate processing of the same invoice, tiering, rounding and taxes, which the README excludes. A host that ignores the acceptance flag bills zero for rejected input; the README requires checking it.

## Severity rubric

- **Critical:** An accepted input whose total is lower than the exact charge (under-billing), for example through wrap-around.
- **High:** An out-of-range input accepted, a reachable overflow or panic, or a checker bug that lets such a kernel pass `./check.sh`.
- **Medium:** An in-range input rejected; a component charge that disagrees with the total.
- **Low:** Documentation mismatches; crashes of the example host on malformed input.

## Useful proof-of-concept types

- A Rust test that includes the contract-stripped kernel (`include!("build/meter.rs")`, produced by `./compile.sh` or `./check.sh`) and asserts on a concrete input tuple.
- A stdin transcript for the example host (`build/replay < usage-lines`) and the output line that violates the README.
- A Z3 model: a satisfying assignment for the negation of a property in `proof/verify.py`, or a property that is missing and the model that breaks it.
- A deliberately broken kernel that `./check.sh` still accepts (a missing case in `tests/mutations.py`). This demonstrates a checker soundness gap.

Run the suite offline with `docker build -f .oss-scanner/Dockerfile -t oss-rattle-token-meter . && docker run --rm --network none oss-rattle-token-meter`.
