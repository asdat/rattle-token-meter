# Rattle Token Meter

[![Native Rattle](https://github.com/asdat/rattle-token-meter/actions/workflows/native.yml/badge.svg)](https://github.com/asdat/rattle-token-meter/actions/workflows/native.yml)
[![Symbolic checks](https://github.com/asdat/rattle-token-meter/actions/workflows/check.yml/badge.svg)](https://github.com/asdat/rattle-token-meter/actions/workflows/check.yml)

A provider reports 1,000 input tokens, including 400 cache hits, and 200 output tokens. At rates of 3, 1 and 5 subunits per token the bill is **3,200**. Charging the full input at the regular rate and then adding cache hits would give 4,400.

## Pricing rule

Each stdin line contains `input cached output regular_rate cache_rate output_rate`. Input includes cache hits. Use a single integer subunit for every rate. For example, $3 per million tokens is 3,000 nanodollars per token. Convert rates exactly before calling the function.

- Each count and rate must be between 0 and 1,000,000,000 inclusive. Cached tokens cannot exceed input tokens. A zero price is valid.
- The returned fields are uncached count, regular charge, cached charge, output charge, total and an acceptance flag. Rejection returns six zeros. Always inspect the flag.
- The exact charge is `(input - cached) * regular_rate + cached * cache_rate + output * output_rate`. The two input categories together cost at most 10¹⁸ subunits. Including output, the maximum is 2 × 10¹⁸.

The host must supply accurate counts, prices and units. Tiering, rounding, taxes and repeated processing of the same invoice are outside this model.

## Run the example

Use Rust 1.92.0 on a Unix shell. The CLI runs the executable subset of the [Rattle function](meter/src/lib.rt) with contracts stripped and overflow checks enabled.

```sh
./compile.sh
rustc --edition 2024 -C overflow-checks=yes replay.rs -o build/replay
build/replay < tests/demo.txt
```

[Sample input](tests/demo.txt) · [Expected output](tests/demo.expected)

## Inspect the evidence

1. [Native Rattle](.github/workflows/native.yml) builds the original source with AnTT on changes to the core or its proof files. Inspect the ten postconditions and the [proof module](meter/proofs/Lib.antt). To reproduce on a configured Linux runner, set RATTLE_HOME to a bootstrapped Rattle checkout and run `./native.sh`.
2. [Symbolic checks](.github/workflows/check.yml) compare the source and checked Rust MIR across all u64 arguments. [Z3 queries](proof/verify.py) search for arithmetic errors, contract violations, disagreements between the two representations and deviations from a separate specification. An unknown result fails the job. Download the MIR and SMT-LIB files from the workflow run.
3. [Reference tests](tests/reference.rs) exercise a finite boundary grid. [Mutation tests](tests/mutations.py) require a counterexample for each deliberately broken implementation. See the [expected transcript](VERIFICATION.txt).

```sh
python3 -m venv build/venv
build/venv/bin/pip install z3-solver==4.15.4.0
PYTHON=build/venv/bin/python ./check.sh
```

The proof target is the pure decision function. The CLI, storage, network and host integration are outside the proof. The symbolic path trusts the restricted interpreters, rustc and Z3. Rattle is a research preview.

[Quota Pool](https://github.com/asdat/rattle-quota-pool) · [Usage Ledger](https://github.com/asdat/rattle-usage-ledger) · [All projects](https://github.com/asdat/awesome-rattle) · [Apache 2.0](LICENSE)
