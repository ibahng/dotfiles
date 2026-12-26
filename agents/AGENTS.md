# Reusable agent skills

## Navigation

- [skills/builder/](skills/builder/SKILL.md) creates skills, workflows, repository guidance, and scaffolds.
- [skills/commit-organizer/](skills/commit-organizer/SKILL.md) groups pending Git changes into reviewable local commits.
- [skills/sharpen/](skills/sharpen/SKILL.md) refines voice-dictated or messy word-dump prompts into clear, repository-grounded prompts.
- [skills/plan/](skills/plan/SKILL.md) develops technical plans, explains them in plain English, and waits for user approval before implementation.
- [skills/teach/](skills/teach/SKILL.md) explains concepts, architecture, runtime behavior, and design rationale.
- [skills/reflect/](skills/reflect/SKILL.md) extracts durable lessons from a session and proposes skill improvements.
- [skills/no-comments/](skills/no-comments/SKILL.md) reviews code comments and suppressions, and resolves underlying code problems.
- [skills/janitor/](skills/janitor/SKILL.md) audits and repairs skills, workflows, and guidance. Its [helpers](skills/janitor/scripts/supp/) also hold the scanning and editing code that Cascade and Harmonize import.
- [skills/cascade/](skills/cascade/SKILL.md) propagates a rename or move to every live reference.
- [skills/harmonize/](skills/harmonize/SKILL.md) applies a shared convention across existing files.
- [skills/system/](skills/system/SKILL.md) covers storage audits and task orchestration.
- [skills/init-session/](skills/init-session/SKILL.md) provides a repository briefing.
- [skills/recall/](skills/recall/SKILL.md) summarizes recent work from Claude Code and Codex chats plus local Git.
- [GLOB_AGENTS.md](GLOB_AGENTS.md) — Global agent instructions shared across repositories and deployed to the shared agents directory and supported harnesses through the dotfiles link registry.

## Standards

- Keep reusable skills here and project-specific skills in the target project. The home `~/.agents/` directory exposes this directory's skills. Claude Code reads per-skill links in `~/.claude/skills/`; after adding, renaming, or deleting a skill, run `python3 .agents/skills/dotfiles/scripts/symlinks.py apply --tool claude-skills` from the repository root.
- Keep entrypoint names aligned with folder names. Use frontmatter in `<skill>/SKILL.md` and plain Markdown titles in routed references. Keep only commands run by the skill's instructions at the top of `<skill>/scripts/`, and name each one after its reference procedure, or after the skill directory in a flat skill, with underscores for hyphens. Put import-only helpers under `<skill>/scripts/supp/`, Python regression tests under `<skill>/scripts/tests/` in files named `test_<name>.py`, and output templates and data files under `<skill>/assets/`. Create these directories only when a file needs them. Keep tests separate from executable helper code.
- Keep procedures agent-neutral. Verify changed commands with isolated inputs and use the Builder or Janitor checks for affected packages.
