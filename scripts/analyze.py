# Runs Ghidra on all 10 programs and saves the code it finds in results/.
# Run it from the cs340 folder: python3 scripts/analyze.py
import os

ghidra = "/usr/local/opt/ghidra/libexec/support/analyzeHeadless"
here = os.getcwd()

for program in ["password", "port", "copy_unsafe", "copy_safe", "sum"]:
    for name in [program, program + "_stripped"]:
        output = here + "/results/" + name + ".txt"

        # Open the program in Ghidra, run our export script, then delete
        # Ghidra's temporary project. "> /dev/null" hides Ghidra's long log.
        os.system(ghidra + " /tmp cs340_" + name + " -deleteProject"
                  + " -import binaries/" + name
                  + " -scriptPath scripts"
                  + " -postScript ExportFunctions.java " + output
                  + " > /dev/null 2>&1")
        print("Saved results/" + name + ".txt")
