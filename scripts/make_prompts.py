# Makes the 10 questions we give to the AI.
# Run it from the cs340 folder: python3 scripts/make_prompts.py

question = """This function was recovered from a compiled program with Ghidra.

1. What does this function do?
2. Is it related to security? Answer yes or no, and say how.
3. Does it have a security problem? Answer yes, no, or not sure, and explain why.

Use only the code below. If something can't be known from it, say so.

"""

# Where our function is in each program (the address Ghidra shows).
addresses = {
    "password": "00401136",
    "port": "00401136",
    "copy_unsafe": "00401136",
    "copy_safe": "00401146",
    "sum": "00401126",
}

for program in addresses:
    for name in [program, program + "_stripped"]:
        # Read what Ghidra saved.
        text = open("results/" + name + ".txt").read()

        # Keep only the code after our address, up to the next function.
        code = text.split("Address: " + addresses[program])[1]
        code = code.split("Function: ")[0]
        code = code.split("Assembly:")[0].strip()

        # Save the question and the code together.
        file = open("prompts/" + name + ".txt", "w")
        file.write(question + code + "\n")
        file.close()
        print("Made", name)
