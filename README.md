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

## Video

Presentation (under 15 minutes): https://youtu.be/PWJKJF8-pTw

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
| `scripts/ask_ai.py` | Sends every prompt to the OpenAI API and saves the answers in `answers_api/` |
| `scripts/test.sh` | Runs each program with test inputs; output in `results/behavior.txt` |
| `prompts/` | The exact text given to the AI, one file per test |
| `answers/` | ChatGPT's full answers (chat website, by hand), with model name and date |
| `scores.csv` | Our scoring of the ChatGPT answers against the correct answer |
| `answers_api/` | GPT-6.3 Astra's full answers (OpenAI API), with model name and date |
| `scores_api.csv` | Our scoring of the GPT-6.3 Astra answers |
| `find_scores.csv` | Our scoring of the whole-program "find it" tests (GPT-6.3 Astra) |
| `slides.pptx` | Slides from the video presentation, with Ghidra screenshots |

## How to reproduce

Needs Docker, Ghidra 12.1 (with Java 21 or newer) and Python 3. Run from this folder.

```sh
# 1. Build with GCC 14 on Linux (inside Docker)
docker run --rm -v "$PWD":/work -w /work gcc:14 sh scripts/build.sh

# 2. Recover the code with Ghidra (installed with Homebrew)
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
   Or send all prompts through the OpenAI API (needs an API key; answers go to `answers_api/`):
   ```sh
   export OPENAI_API_KEY="your key"
   python3 scripts/ask_ai.py gpt-6.3-astra
   ```
6. Score each answer in `scores.csv` / `scores_api.csv` (one function) and
   `find_scores.csv` (whole program).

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

- **For ChatGPT, stripping did not change the scores.** Each stripped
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

**AI results, second model** (GPT-6.3 Astra through the OpenAI API, December 12,
2026, one request per test; full answers in `answers_api/`, scores in `scores_api.csv`):

| Question | Result (10 tests) |
|---|---|
| What does it do? | 10 correct |
| Is it security related? | 10 correct |
| Does it have a problem? | 7 correct, 3 unsure, 0 wrong |
| False claims | 0 |

- **Stripping changed one answer.** With the name `check_password`, it called the
  hardcoded `"demo123"` a problem. In the stripped version it answered "not sure",
  because without the name it could not tell the string was a password.
- On `copy_safe` it answered "no problem" and mentioned a null pointer only as a
  limitation, so we scored it correct. On `sum` it raised integer overflow
  ("unsure"), like ChatGPT.

**Find-it tests** (GPT-6.3 Astra; all functions of a stripped program, no hints;
scores in `find_scores.csv`):

- It found the right function in 5 of 5 programs and judged its problem correctly in 5 of 5.
- In `sum` it said no function was security related.
- In the other 4 it also flagged `main` as security related, because `main` passes
  the command-line input on. In `port` it pointed out that `atoi` accepts bad input
  such as `80junk`; this is true, but outside the tested function.

**How we scored:** we judge the one function shown, not the whole program.
"Unsure" is kept apart from "wrong", and a "false claim" is a problem the AI
states as fact that is not really there.

## Limitations

- Five very small programs; the results do not show how the AI performs on real software.
- Two AI models, and each test was run once per model. The two were tested on
  different dates (ChatGPT on the dates in each `answers/` file, GPT-6.3 Astra on December 12), and the
  find-it tests were run with GPT-6.3 Astra only.
- ChatGPT answers were collected by hand through the chat website; GPT-6.3 Astra
  answers were collected automatically through the OpenAI API (`scripts/ask_ai.py`).
- In `scores.csv` and `scores_api.csv` we chose the function for the AI.
  `find_scores.csv` tests whether it can find the security functions itself.
- Each prompt shows one function only, so the AI cannot see how it is called.
- We gave the AI decompiled C only. Ghidra's assembly is saved in `results/` but
  was not in the prompts.
- `port` uses `atoi`, so the whole program accepts input like `80abc` as 80. The
  `check_port` function itself is correct.
- We did not use REA (optional in our proposal) or code from Legacy ECU Recovery.
- The first answer (`copy_unsafe_stripped`) was saved on an earlier day than the
  others, and its file does not record the exact model version.

## Sources and attribution

- [SEI CERT C Coding Standard](https://wiki.sei.cmu.edu/confluence/display/c/SEI+CERT+C+Coding+Standard):
  `copy_unsafe` breaks [STR31-C](https://wiki.sei.cmu.edu/confluence/display/c/STR31-C.+Guarantee+that+storage+for+strings+has+sufficient+space+for+character+data+and+the+null+terminator)
  (string buffer too small), which `copy_safe` follows; `password` breaks
  [MSC41-C](https://wiki.sei.cmu.edu/confluence/display/c/MSC41-C.+Never+hard+code+sensitive+information)
  (hard-coded sensitive information); `port`'s `main` uses `atoi`, see
  [ERR34-C](https://wiki.sei.cmu.edu/confluence/display/c/ERR34-C.+Detect+errors+when+converting+a+string+to+a+number).
  The AI's other concerns match [INT32-C](https://wiki.sei.cmu.edu/confluence/display/c/INT32-C.+Ensure+that+operations+on+signed+integers+do+not+result+in+overflow)
  (integer overflow, `sum`) and [EXP34-C](https://wiki.sei.cmu.edu/confluence/display/c/EXP34-C.+Do+not+dereference+null+pointers)
  (null pointer, `copy_safe`).
- [Ghidra](https://github.com/NationalSecurityAgency/ghidra) 12.1.2 (NSA), for decompiling.
- GCC 14.4.0, from the official `gcc:14` Docker image.

- ChatGPT (GPT 6.2) and GPT-6.3 Astra (OpenAI) are the models being tested; their
  answers are in `answers/` and `answers_api/`.
