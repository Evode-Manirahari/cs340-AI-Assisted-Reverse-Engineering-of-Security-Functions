"""Run Ghidra on every binary and save the decompiled code in results/."""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GHIDRA = Path(os.environ.get("GHIDRA_HOME", "/usr/local/opt/ghidra/libexec"))
NAMES = ["password", "port", "copy_unsafe", "copy_safe", "sum"]

(ROOT / "results").mkdir(exist_ok=True)

for name in NAMES:
    for version in [name, name + "_stripped"]:
        output = ROOT / "results" / (version + ".txt")
        output.unlink(missing_ok=True)
        with tempfile.TemporaryDirectory() as project:
            run = subprocess.run([
                str(GHIDRA / "support/analyzeHeadless"), project, "cs340",
                "-import", str(ROOT / "binaries" / version),
                "-scriptPath", str(ROOT / "scripts"),
                "-postScript", "ExportFunctions.java", str(output),
            ], capture_output=True, text=True)
        if run.returncode != 0 or not output.exists() or output.stat().st_size == 0:
            sys.exit(f"Ghidra failed on {version}:\n{run.stdout}\n{run.stderr}")
        print("Saved", output.relative_to(ROOT))
