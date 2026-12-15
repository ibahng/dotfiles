# Reusable agent skills

## Navigation

- [skills/builder/](skills/builder/SKILL.md) creates skills, workflows, repository guidance, and scaffolds.
- [skills/commit-organizer/](skills/commit-organizer/SKILL.md) groups pending Git changes into reviewable local commits.
- [skills/helper/](skills/helper/SKILL.md) provides meta-helpers such as refining voice-dictated word dumps into repository-grounded prompts.
- [skills/janitor/](skills/janitor/SKILL.md) audits and aligns references, conventions, skills, workflows, and guidance.
- [skills/system/](skills/system/SKILL.md) covers storage audits and task orchestration.
- [skills/init-session/](skills/init-session/SKILL.md) provides a repository briefing.

## Standards

- Keep reusable skills here and project-specific skills in the target project. The home ~/.agents symlink exposes this directory.
- Keep entrypoint names aligned with folder names. Use frontmatter in SKILL.md and plain Markdown titles in routed references. Put repeatable helpers under scripts/ and output templates under assets/.
- Keep procedures agent-neutral. Verify changed commands with isolated inputs and use the Builder or Janitor checks for affected packages.
