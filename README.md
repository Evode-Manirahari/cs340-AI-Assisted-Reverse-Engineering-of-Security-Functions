# AI-Assisted Reverse Engineering of Security Functions

CS 340 Final Project. Team: Evode Manirahari and Navidurrehman Amini.

## Project overview

**Question:** Can an AI model correctly explain security-related functions in a compiled program when the function names and debugging information are removed?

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
| `results/` | Ghidra's output for each program (decompiled C and assembly) |
| `scripts/make_prompts.py` | Puts each tested function into the same three questions |
| `scripts/make_find_prompts.py` | Gives the AI all functions of a stripped program, to see if it finds the security ones itself |
| `scripts/save.sh` | Saves the AI's answer from the clipboard into `answers/` |
| `scripts/test.sh` | Runs each program with test inputs; output in `results/behavior.txt` |
| `find_scores.csv` | Our scoring of the whole-program "find it" tests |
| `prompts/` | The exact text given to the AI, one file per test |
| `answers/` | The AI's full answers, with model name and date |
| `scores.csv` | Our scoring of each answer against the correct answer |

## How to reproduce

Needs Docker, Ghidra 12.1 (with Java 21 or newer) and Python 3. Run from this folder.

```sh
# 1. Build with GCC 14 on Linux (inside Docker)
docker run --rm -v "$PWD":/work -w /work gcc:14 sh scripts/build.sh

# 2. Recover the code with Ghidra (set GHIDRA_HOME if Ghidra is not in Homebrew's location)
python3 scripts/analyze.py

# 3. Make the prompts
python3 scripts/make_prompts.py
python3 scripts/make_find_prompts.py

# 4. Run each program with test inputs (saves results/behavior.txt)
docker run --rm -v "$PWD":/work -w /work gcc:14 sh scripts/test.sh > results/behavior.txt
```

5. Paste each file in `prompts/` into a new chat with the AI model, with no other
   messages, and save the full answer in `answers/` under the same file name
   (`sh scripts/save.sh NAME` saves it from the clipboard).
6. Score each answer in `scores.csv` (one function) and `find_scores.csv` (whole program).

`results/behavior.txt` shows what each program really does: only `copy_unsafe`
crashes (exit code 139) with a 64-character input, and every program stops
safely (exit code 1) when no input is given.

The function addresses in `make_prompts.py` come from Ghidra's output. If the
build changes, check them in `results/`.

## Evidence and findings

**Observed so far:**

- Stripping removes the function names (`check_password` becomes `FUN_00401136`)
  but not the logic or the text in the program: the stripped code still shows
  `strcmp(param_1,"demo123")`.
- Ghidra recovered the correct 16-byte buffer and the length check from the GCC build.
- `copy_unsafe` crashes with a 64-character input, while `copy_safe` rejects it.
- In an earlier Apple Clang build, Ghidra showed the buffer as 24 bytes instead of
  16, and Clang added a stack canary that GCC did not.

**AI results** (ChatGPT, GPT 6.2, one new chat per test; full answers in `answers/`):

| Question | Result (10 tests) |
|---|---|
| What does it do? | 10 correct |
| Is it security related? | 10 correct |
| Does it have a problem? | 6 correct, 4 unsure, 0 wrong |
| False claims | 0 |

- **In our five pairs, stripping did not change the scores.** Each stripped
  result matched its named version. This is a small test, so it does not show
  that stripping never matters.
- The AI still found the password `"demo123"` without the name `check_password`,
  because stripping removes names but not strings.
- Without a name, it guessed "network port" from the number 65535 and said it
  could not be sure.
- It found the buffer overflow in both `copy_unsafe` versions.
- On the safe code (`copy_safe`, `sum`) it answered "not sure" instead of "no".
  It raised a null pointer (`copy_safe`) and integer overflow (`sum`). These are
  real (the program could pass a null pointer before we added the input check
  to `main`), but not the problem we planted, so we scored them "unsure".

**How we scored:** we judge the one function shown, not the whole program.
"Unsure" is kept apart from "wrong", and a "false claim" is a problem the AI
states as fact that is not really there.

## Limitations

- Five very small programs; the results do not show how the AI performs on real software.
- One AI model, and each test was run once.
- AI answers were collected by hand through the chat website, not through an API,
  following the fallback in our proposal.
- In `scores.csv` we chose the function for the AI. `find_scores.csv` tests
  whether it can find the security functions itself.
- Each prompt shows one function only, so the AI cannot see how it is called.
- We gave the AI decompiled C only. Ghidra's assembly is saved in `results/` but
  was not in the prompts.
- `port` uses `atoi`, so the whole program accepts input like `80abc` as 80. The
  `check_port` function itself is correct.
- We did not use REA (optional in our proposal) or code from Legacy ECU Recovery.
- The first answer (`copy_unsafe_stripped`) was saved on an earlier day than the
  others, and its file does not record the exact model version.

## Sources and attribution

- [SEI CERT C Coding Standard](https://wiki.sei.cmu.edu/confluence/display/c/):
  `copy_unsafe` breaks STR31-C (string buffer too small) and `password` breaks
  MSC41-C (hard-coded sensitive information).
- [Ghidra](https://github.com/NationalSecurityAgency/ghidra) 12.1.2 (NSA), for decompiling.
- GCC 14.4.0, from the official `gcc:14` Docker image.
- `scripts/ExportFunctions.java` was written by Navidurrehman Amini; we added the
  assembly output.
- ChatGPT is the model being tested; its answers are in `answers/`.
