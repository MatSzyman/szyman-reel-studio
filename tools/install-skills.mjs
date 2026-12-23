// Install the external skills this studio uses, for Claude Code (default) or Codex.
// Restore the exact paths, commits and hashes recorded in skills-lock.json.
// Usage: node tools/install-skills.mjs [claude-code|codex]   (or: npm run setup / npm run setup:codex)
import { execSync } from "node:child_process";
import { cpSync, readdirSync } from "node:fs";
import { join } from "node:path";

const AGENTS = ["claude-code", "codex"];
const agent = process.argv[2] ?? "claude-code";
if (!AGENTS.includes(agent)) {
  console.error(`Unknown agent "${agent}". Use one of: ${AGENTS.join(", ")}`);
  process.exit(1);
}

const [major, minor] = process.versions.node.split(".").map(Number);
if (major < 22 || (major === 22 && minor < 20)) {
  console.error("skills@1.11.0 requires Node.js 22.20.0 or newer.");
  process.exit(1);
}

// Wildcard discovery misses the six HyperFrames skills under .agents/skills/.
execSync(`npx -y skills@1.11.0 install --agent ${agent} --frozen-lockfile`, { stdio: "inherit" });

// Codex reads the tracked originals directly. Claude Code gets local copies on setup.
if (agent === "claude-code") {
  const src = ".agents/skills";
  const dst = ".claude/skills";
  for (const entry of readdirSync(src, { withFileTypes: true })) {
    const { name } = entry;
    const studioSkill = name.startsWith("szyman-") || name === "brand-dna";
    if (!entry.isDirectory() || !studioSkill || name.endsWith("-workspace")) continue;
    cpSync(join(src, name), join(dst, name), {
      recursive: true, force: true,
      filter: path => path !== join(src, "brand-dna", "profiles"),
    });
    console.log(`copied ${src}/${name} -> ${dst}/${name}`);
  }
}
