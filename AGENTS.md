# Agents other than Claude Code (Codex and others)

This studio is written for Claude Code, and its rules live in `CLAUDE.md`. They apply to every agent as written:

- Read `CLAUDE.md` (render contract, look, sound, one board before the render) before any work, and
  `reels/CLAUDE.md` before anything under `reels/`.
- Skills: `npm run setup:codex` installs the external skills into `.agents/skills/` and copies the studio's own
  (`.claude/skills/szyman-*`) next to them. Where a rule says "load the `x` skill" or "start with `/x`", read
  `.agents/skills/x/SKILL.md`.
- The `szyman-*` copies are not linked: edit them in `.claude/skills/`, then run `npm run setup:codex` again.
