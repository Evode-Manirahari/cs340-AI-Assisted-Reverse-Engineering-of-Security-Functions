# Makes 5 "find it" questions: the AI gets ALL functions of a stripped
# program and must find the security-related ones by itself.
# Run it from the cs340 folder: python3 scripts/make_find_prompts.py

question = """These are all the functions Ghidra found in a compiled program.
The names were removed.

1. Which functions are security-related? Give each one's address and say why.
2. For each of those, does it have a security problem? Answer yes, no, or not sure.

Use only the code below. If something can't be known from it, say so.

"""

for program in ["password", "port", "copy_unsafe", "copy_safe", "sum"]:
    text = open("results/" + program + "_stripped.txt").read()

    # Keep each function's C code, but drop its assembly.
    code = ""
    for part in text.split("Function: ")[1:]:
        code = code + part.split("Assembly:")[0].strip() + "\n\n"

    file = open("prompts/find_" + program + ".txt", "w")
    file.write(question + code)
    file.close()
    print("Made find_" + program)
