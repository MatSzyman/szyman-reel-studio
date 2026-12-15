// Install the external skills this studio uses, for Claude Code (default) or Codex.
// Each source is pulled at its latest version; `npx skills add` records it in skills-lock.json.
// Usage: node tools/install-skills.mjs [claude-code|codex]   (or: npm run setup / npm run setup:codex)
import { execSync } from "node:child_process";
import { cpSync, existsSync, readdirSync } from "node:fs";
import { join } from "node:path";

const AGENTS = ["claude-code", "codex"];
const agent = process.argv[2] ?? "claude-code";
if (!AGENTS.includes(agent)) {
  console.error(`Unknown agent "${agent}". Use one of: ${AGENTS.join(", ")}`);
  process.exit(1);
}

const SOURCES = [
  ["heygen-com/hyperframes", "*"],     // HyperFrames: compositions, CLI, workflows
  ["greensock/gsap-skills", "*"],      // GSAP: core, timeline, plugins, performance...
  ["higgsfield-ai/skills", "*"],       // Higgsfield: image/video generation
  ["anthropics/skills", "skill-creator"],
  ["vercel-labs/skills", "find-skills"],
  ["juliusbrussee/caveman", "caveman"],
];

for (const [repo, skill] of SOURCES) {
  console.log(`\n> ${repo} (${skill}) -> ${agent}`);
  execSync(`npx -y skills add ${repo} --skill "${skill}" --agent ${agent} -y`, { stdio: "inherit" });
}

// Codex reads project skills from .agents/skills (gitignored); the studio's own skills live in .claude/skills.
// They are copied, not linked (symlinks need extra rights on Windows): run this again after editing one.
if (agent === "codex") {
  const src = ".claude/skills";
  const dst = ".agents/skills";
  for (const name of readdirSync(src).filter((n) => n.startsWith("szyman-"))) {
    cpSync(join(src, name), join(dst, name), { recursive: true, force: true });
    console.log(`copied ${src}/${name} -> ${dst}/${name}`);
  }
  if (!existsSync(dst)) console.error(`warning: ${dst} was not created`);
}
