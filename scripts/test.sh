#!/bin/sh
# Runs each program with test inputs and shows what happens.
# Runs inside Docker, from the cs340 folder:
#   docker run --rm -v "$PWD":/work -w /work gcc:14 sh scripts/test.sh > results/behavior.txt

cd binaries
long=AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA  # 64 letters

# Runs one program, then prints its output and exit code.
# Exit code 0 = normal, 1 = no input given, 139 = crashed.
test_it() {
    echo "> $*"
    timeout 5 ./"$@" 2>&1
    echo "exit code: $?"
    echo
}

for end in "" _stripped; do
    echo "===== Version: ${end:-with names} ====="
    test_it password$end demo123
    test_it password$end wrong
    test_it password$end
    test_it port$end 80
    test_it port$end 0
    test_it port$end 70000
    test_it copy_safe$end hello
    test_it copy_safe$end $long
    test_it copy_safe$end
    test_it copy_unsafe$end hello
    test_it copy_unsafe$end $long
    test_it sum$end
done
