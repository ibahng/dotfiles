# Repository setup scripts

## Navigation

- [bootstrap.sh](bootstrap.sh) coordinates package setup, link deployment, and verification.
- [Brewfile](Brewfile) declares the package and font baseline, including Übersicht and its widget dependencies.
- [packages.sh](packages.sh) checks dependencies, installs missing packages, and explicitly upgrades packages.
- [install.py](install.py) checks, previews, and applies registered links using the generated deployment definitions.
- [verify.py](verify.py) reports installation readiness and remaining manual setup steps.
- [.agents/skills/dotfiles/](../.agents/skills/dotfiles/SKILL.md) owns the canonical deployment engine, registry, and installer generator.
- [README.md](../README.md) documents setup commands, package choices, and manual integrations.

## Standards

- Keep this directory focused on machine setup, deployment, and setup verification. Daily terminal commands belong in bin/ and skill helpers belong in their owning skill.
- Bootstrap defaults to checks and previews. Use --apply for package installation and link changes. Repeated successful setup should preserve correctly deployed links.
- Generate install.py with `python3 .agents/skills/dotfiles/scripts/generate_installer.py`. Use --check to verify synchronization.
- Maintain intended dependencies in Brewfile. Use --no-upgrade for routine installation and an explicit upgrade command for upgrades.
- Report manual installation methods and service activation steps in README.md and verification output where relevant.
- Check shell syntax with `bash -n scripts/bootstrap.sh scripts/packages.sh`. Test coordination using simulated package commands and use temporary homes for link deployment.
- Verify package installation separately from service behavior and permissions. Preserve unrelated package and configuration state during setup.
