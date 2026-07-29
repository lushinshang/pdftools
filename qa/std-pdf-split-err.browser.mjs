import { execFileSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

const playwrightLauncher = execFileSync("sh", ["-lc", "command -v playwright"], {
  encoding: "utf8"
}).trim();
const pythonExecutable = readFileSync(playwrightLauncher, "utf8")
  .split(/\r?\n/, 1)[0]
  .replace(/^#!/, "");
const testFile = fileURLToPath(new URL("./std_pdf_split_err_browser.py", import.meta.url));
execFileSync(pythonExecutable, [testFile], { stdio: "inherit" });
