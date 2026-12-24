import { fileURLToPath } from "node:url";

const CHECKER = fileURLToPath(new URL("./global_gitignore_guard.py", import.meta.url));
const SHELL_TOOLS = new Set(["bash", "shell", "exec", "eval"]);

type ToolEvent = {
  toolName: string;
  input: Record<string, unknown>;
};

type ToolContext = { cwd: string };

function commandFromInput(input: Record<string, unknown>): string | undefined {
  for (const key of ["command", "cmd", "script"]) {
    if (typeof input[key] === "string") return input[key];
  }
  return undefined;
}

export default function register(pi: any) {
  pi.on("tool_call", async (event: ToolEvent, ctx: ToolContext) => {
    if (!SHELL_TOOLS.has(event.toolName)) return;
    const command = commandFromInput(event.input);
    if (command === undefined) return;

    const result = await pi.exec(
      "python3",
      [CHECKER, "--cwd", ctx.cwd, "--command", command],
      { cwd: ctx.cwd },
    );
    if (result.code === 0) return;

    let reason = "global Git excludes policy rejected this command";
    try {
      reason = JSON.parse(result.stdout).reason || reason;
    } catch {
      // Keep the deterministic fallback reason when checker output is unavailable.
    }
    return { block: true, reason };
  });
}
