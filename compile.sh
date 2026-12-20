#!/bin/sh
set -eu
mkdir -p build
sed '/^#\[total\]$/d; /^    ensures .*}$/d' quota/src/lib.rt > build/quota.rs
rustc --edition 2024 --crate-type lib -C overflow-checks=yes --emit mir build/quota.rs -o build/quota.mir
