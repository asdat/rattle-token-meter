#!/bin/sh
set -eu
mkdir -p build
sed '/^#\[total\]$/d; /^    ensures .*}$/d' meter/src/lib.rt > build/meter.rs
rustc --edition 2024 --crate-type lib -C overflow-checks=yes --emit mir build/meter.rs -o build/meter.mir
