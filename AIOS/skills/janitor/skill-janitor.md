---
name: skill-janitor
description: Lints, verifies, and harmonizes AIOS documentation, skill schemas, wikilinks, and catalogs across the dotfiles repository.
tags:
  - utilities
  - janitor
---

# Purpose

Prevent documentation drift within `/AIOS/` by verifying that every skill and workflow file adheres to its canonical schema, all wikilinks resolve, and the catalogs in `maps/` accurately reflect disk state.

# Trigger Conditions

Use this skill when:
- New skills or workflows have been added or removed.
- A quarterly or periodic AIOS documentation audit is requested.
- Broken links or missing catalog entries are detected.

# Procedure

1. **Verify Catalogs:** Compare all `.md` files in `/AIOS/skills/` against entries in `/AIOS/maps/skill-map.md`. Ensure every skill is registered.
2. **Verify Workflows:** Compare all `.md` files in `/AIOS/workflows/` against `/AIOS/maps/workflow-map.md`.
3. **Lint Schemas:** Verify that every skill has `name`, `description`, and `tags` in its frontmatter, followed by `Purpose`, `Trigger Conditions`, `Procedure`, and `Verification`.
4. **Fix Broken Links:** Update any renamed or moved files in corresponding maps.
