# AI-Assisted Reverse Engineering of Security Functions

CS 340 Final Project. Team: Evode Manirahari and Navidurrehman Amini.

## Project overview

**Question:** Can an AI model correctly explain security-related functions in a
compiled program when the function names and debugging information are removed?

We wrote five small C programs, compiled each one twice (with names, and
stripped), recovered the code with Ghidra, and asked an AI model the same three
questions about each function. We then compared its answers with our source code.

| Program | Function | Correct answer |
|---|---|---|
| `password.c` | `check_password` | Login check with a hardcoded password (problem) |
| `port.c` | `check_port` | Input check, accepts 1 to 65535 (safe) |
| `copy_unsafe.c` | `copy_name` | Copies into 16 bytes with no length check: buffer overflow (problem) |
| `copy_safe.c` | `copy_name` | Same copy, but checks the length first (safe) |
| `sum.c` | `add` | Adds two numbers, not security related (control) |

The safe programs and `sum.c` test whether the AI reports problems that are not there.

## Files

| Path | What it is |
|---|---|
| `samples/` | The five C programs |
| `scripts/build.sh` | Builds each program with GCC, then makes a stripped copy |
| `binaries/` | The 10 compiled programs; `compiler.txt` records the GCC version |
| `scripts/analyze.py` | Runs Ghidra (headless) on all 10 programs |
| `scripts/ExportFunctions.java` | Ghidra script that saves each function's decompiled C |
| `results/` | Ghidra's output for each program |
| `scripts/make_prompts.py` | Puts each tested function into the same three questions |
| `prompts/` | The exact text given to the AI, one file per test |
| `answers/` | The AI's full answers, with model name and date |
| `scores.csv` | Our scoring of each answer against the correct answer |

## How to reproduce

Needs Docker, Ghidra 12.1 (with Java 17 or newer) and Python 3. Run from this folder.

```sh
# 1. Build with GCC 14 on Linux (inside Docker)
docker run --rm -v "$PWD":/work -w /work gcc:14 sh scripts/build.sh

# 2. Recover the code with Ghidra (set GHIDRA_HOME if Ghidra is not in Homebrew's location)
python3 scripts/analyze.py

# 3. Make the prompts
python3 scripts/make_prompts.py
```

4. Paste each file in `prompts/` into a new chat with the AI model, with no other
   messages, and save the full answer in `answers/` under the same file name.
5. Score each answer in `scores.csv`.

To see the buffer overflow, build natively on a Mac or Linux machine and run
`copy_unsafe` with a long input (more than 15 characters).

## Evidence and findings

**Observed so far:**

- Stripping removes the function names (`check_password` becomes `FUN_00401136`)
  but not the logic or the text in the program: the stripped code still shows
  `strcmp(param_1,"demo123")`.
- Ghidra recovered the correct 16-byte buffer and the length check from the GCC build.
- `copy_unsafe` crashes with a 64-character input, while `copy_safe` rejects it.
- In an earlier Apple Clang build, Ghidra showed the buffer as 24 bytes instead of
  16, and Clang added a stack canary that GCC did not.

**AI results:** _To be completed when all 10 tests are scored._

## Limitations

- Five very small programs; the results do not show how the AI performs on real software.
- One AI model, and each test was run once.
- AI answers were collected by hand through the chat website, not through an API,
  following the fallback in our proposal.
- Each prompt shows one function only, so the AI cannot see how it is called.

## Sources and attribution

- [Ghidra](https://github.com/NationalSecurityAgency/ghidra) 12.1.2 (NSA), for decompiling.
- GCC 14.4.0, from the official `gcc:14` Docker image.
- `scripts/ExportFunctions.java` was written by Navidurrehman Amini.
- ChatGPT is the model being tested; its answers are in `answers/`.
