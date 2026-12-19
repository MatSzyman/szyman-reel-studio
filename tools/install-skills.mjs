// Install the external skills this studio uses, for Claude Code (default) or Codex.
// Each source is pulled at its latest version; `npx skills add` records it in skills-lock.json.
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

const SOURCES = [
  // The motion and overlay skills in .agents/skills are marked internal upstream.
  ["heygen-com/hyperframes", "*", "--include-internal"],
  ["greensock/gsap-skills", "*"],      // GSAP: core, timeline, plugins, performance...
  ["higgsfield-ai/skills", "*"],       // Higgsfield: image/video generation
  ["anthropics/skills", "skill-creator"],
  ["vercel-labs/skills", "find-skills"],
  ["juliusbrussee/caveman", "caveman"],
];

for (const [repo, skill, flags = ""] of SOURCES) {
  console.log(`\n> ${repo} (${skill}) -> ${agent}`);
  execSync(`npx -y skills add ${repo} --skill "${skill}" ${flags} --agent ${agent} -y`, { stdio: "inherit" });
}

// Codex reads the tracked originals directly. Claude Code gets local copies on setup.
if (agent === "claude-code") {
  const src = ".agents/skills";
  const dst = ".claude/skills";
  for (const entry of readdirSync(src, { withFileTypes: true })) {
    const { name } = entry;
    if (!entry.isDirectory() || !name.startsWith("szyman-") || name.endsWith("-workspace")) continue;
    cpSync(join(src, name), join(dst, name), { recursive: true, force: true });
    console.log(`copied ${src}/${name} -> ${dst}/${name}`);
  }
}
