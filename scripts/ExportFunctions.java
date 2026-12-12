import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.DecompInterface;
import ghidra.app.decompiler.DecompileResults;
import ghidra.program.model.listing.Function;
import ghidra.program.model.listing.FunctionIterator;
import ghidra.program.model.listing.Instruction;
import java.io.PrintWriter;

public class ExportFunctions extends GhidraScript {
    public void run() throws Exception {
        DecompInterface decompiler = new DecompInterface();
        decompiler.openProgram(currentProgram);

        try (PrintWriter out = new PrintWriter(getScriptArgs()[0])) {
            FunctionIterator functions =
                currentProgram.getFunctionManager().getFunctions(true);

            while (functions.hasNext() && !monitor.isCancelled()) {
                Function function = functions.next();

                if (function.isExternal() || function.isThunk())
                    continue;

                DecompileResults result =
                    decompiler.decompileFunction(function, 30, monitor);

                out.println("Function: " + function.getName());
                out.println("Address: " + function.getEntryPoint());

                if (result.decompileCompleted()) {
                    out.println(result.getDecompiledFunction().getC());
                } else {
                    out.println("Decompilation failed");
                }

                // Also save the assembly, one instruction per line.
                out.println("Assembly:");
                for (Instruction ins : currentProgram.getListing()
                        .getInstructions(function.getBody(), true)) {
                    out.println(ins.getAddress() + "  " + ins);
                }

                out.println();
            }
        } finally {
            decompiler.dispose();
        }
    }
}
