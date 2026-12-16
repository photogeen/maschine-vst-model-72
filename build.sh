#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 params.py
export CARGO_TARGET_X86_64_UNKNOWN_LINUX_GNU_LINKER="$PWD/zigcc"
cargo build --locked --release --target x86_64-unknown-linux-gnu
dest="SD/Native Instruments/VST/Model-72.vst3/Contents/x86_64-linux"
mkdir -p "$dest"
cp target/x86_64-unknown-linux-gnu/release/libmodel72.so "$dest/Model-72.so"
