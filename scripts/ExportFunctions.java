// Ghidra runs this script on one program. It writes each function's
// name, address, decompiled C code and assembly into a text file.
import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.DecompInterface;
import ghidra.app.decompiler.DecompileResults;
import ghidra.program.model.listing.Function;
import ghidra.program.model.listing.Instruction;
import java.io.PrintWriter;

public class ExportFunctions extends GhidraScript {
    public void run() throws Exception {
        // analyze.py gives us the output file name.
        PrintWriter out = new PrintWriter(getScriptArgs()[0]);

        // Start Ghidra's decompiler (machine code -> C).
        DecompInterface decompiler = new DecompInterface();
        decompiler.openProgram(currentProgram);

        for (Function function : currentProgram.getFunctionManager().getFunctions(true)) {
            // Skip library functions like strcmp; their code is not in our program.
            if (function.isExternal() || function.isThunk()) {
                continue;
            }

            out.println("Function: " + function.getName());
            out.println("Address: " + function.getEntryPoint());

            // Decompile the function (give up after 30 seconds).
            DecompileResults result = decompiler.decompileFunction(function, 30, monitor);
            if (result.decompileCompleted()) {
                out.println(result.getDecompiledFunction().getC());
            } else {
                out.println("Decompilation failed");
            }

            // The assembly: one machine instruction per line.
            out.println("Assembly:");
            for (Instruction ins : currentProgram.getListing().getInstructions(function.getBody(), true)) {
                out.println(ins.getAddress() + "  " + ins);
            }
            out.println();
        }

        out.close();
        decompiler.dispose();
    }
}
