---
name: system-audit
description: Executes a complete periodic health audit across installed apps, Homebrew packages, symlink integrity, and dotfiles repository hygiene.
tags:
  - workflow
  - maintenance
---

# Purpose

Run a structured diagnostic across the entire macOS environment and dotfiles repository to uncover dead symlinks, orphaned software, untracked repository debris, and stale configurations.

# Trigger Conditions

Use this workflow when:
- The user asks to "clean up", "audit", or "inspect" dotfiles and installed software.
- Preparing for a major macOS upgrade or system reorganization.

# Skills Orchestrated

- [[symlink-auditor]] - Detects and repairs broken/missing symlinks.
- [[brew-manager]] - Audits user-installed Homebrew leaves and casks.
- [[dotfiles-janitor]] - Identifies unneeded directories, build junk, and caches.
- [[service-manager]] - Verifies background service health.

# Pipeline Stages

```mermaid
flowchart TD
    S1["Stage 1: Symlink Audit<br/>(find dangling symlinks)"]
    S2["Stage 2: Package Audit<br/>(brew leaves & user apps)"]
    S3["Stage 3: Repo Hygiene<br/>(prune artifacts & dead folders)"]
    S4["Stage 4: Service Health<br/>(verify daemons)"]

    S1 --> S2 --> S3 --> S4
```

## Stage 1: Symlink Audit
Execute [[symlink-auditor]] to identify any dead shortcuts in `~`, `~/.config`, and `~/Library/Application Support`.

## Stage 2: Software Package Audit
Execute [[brew-manager]] to generate the clean list of explicitly installed CLI tools and GUI applications. Present items to the user categorized by purpose.

## Stage 3: Repository Hygiene Audit
Execute [[dotfiles-janitor]] to flag `.DS_Store`, LaTeX build files, and unlinked dotfiles directories.

## Stage 4: Background Service Verification
Execute [[service-manager]] to ensure active daemons (`sketchybar`, `yabai`, `skhd`) are healthy and reporting valid state.

# Output & Reporting

Provide a clear executive summary detailing:
1. Dead symlinks removed.
2. Uninstalled packages and cleared caches.
3. Cleaned repository artifacts.
4. Active services verified.
