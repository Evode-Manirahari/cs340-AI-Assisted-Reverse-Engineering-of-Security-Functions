#!/bin/sh
# Build each sample twice: with names, and with names removed.
# Runs inside Docker so it uses real GCC on Linux. From the cs340 folder:
#   docker run --rm -v "$PWD":/work -w /work gcc:14 sh scripts/build.sh
set -e
cd "$(dirname "$0")/.."
mkdir -p binaries
for name in password port copy_unsafe copy_safe sum; do
    # FORTIFY_SOURCE=0 stops the compiler replacing strcpy with a checked copy.
    gcc -O0 -g -fno-inline -U_FORTIFY_SOURCE -D_FORTIFY_SOURCE=0 \
        "samples/$name.c" -o "binaries/$name"
    cp "binaries/$name" "binaries/${name}_stripped"
    strip "binaries/${name}_stripped"
done
gcc --version > binaries/compiler.txt 2>&1
echo "Built 10 binaries"
