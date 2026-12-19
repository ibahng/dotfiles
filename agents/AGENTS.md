# Reusable agent skills

## Navigation

- [skills/builder/](skills/builder/SKILL.md) creates skills, workflows, repository guidance, and scaffolds.
- [skills/commit-organizer/](skills/commit-organizer/SKILL.md) groups pending Git changes into reviewable local commits.
- [skills/prompt-refiner/](skills/prompt-refiner/SKILL.md) refines voice-dictated or messy word-dump prompts into clear, repository-grounded prompts.
- [skills/janitor/](skills/janitor/SKILL.md) audits and aligns references, conventions, skills, workflows, and guidance.
- [skills/system/](skills/system/SKILL.md) covers storage audits and task orchestration.
- [skills/init-session/](skills/init-session/SKILL.md) provides a repository briefing.
- [GLOB_AGENTS.md](GLOB_AGENTS.md) — Global agent instructions shared across repositories; deployed to `~/.agents/AGENTS.md` through the dotfiles link registry.

## Standards

- Keep reusable skills here and project-specific skills in the target project. The home `~/.agents/` directory exposes this directory's skills.
- Keep entrypoint names aligned with folder names. Use frontmatter in `<skill>/SKILL.md` and plain Markdown titles in routed references. Put repeatable helpers under `<skill>/scripts/`, Python regression tests under `<skill>/scripts/tests/` in files named `test_<name>.py`, and output templates under `<skill>/assets/`. Keep tests separate from executable helper code.
- Keep procedures agent-neutral. Verify changed commands with isolated inputs and use the Builder or Janitor checks for affected packages.
