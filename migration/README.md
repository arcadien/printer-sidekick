# Migration to the `hardware` plugin

`plugins/hardware/` is developed here and moves to the `claude-marketplace` repository when published. This folder
holds what stays in the projects. Apply it once the plugin is installed (not before: the old paths still work on the
machines that have `~/.claude/skills/hardware-change/`).

## spit

- Add `spit/review-checklist.md` as `hardware/review-checklist.md` (it replaces the SPIT-specific parts of the old
  `~/.claude/skills/hardware-doc-review/checklist.md`).
- `CLAUDE.md`, *Electronics & Hardware Docs*: replace
  `python3 ~/.claude/skills/hardware-change/scripts/strip_exif.py <paths>` with
  "the `strip_exif.py` script of the `hardware` plugin (`--check` to verify)".
- Remove `.claude/agents/hardware-doc-reviewer.md` and `.claude/skills/hardware-doc-review/` if they were installed
  in the repo (the plugin provides `doc-reviewer` and `/hardware:doc-review`).

## tinySensor

- `CLAUDE.md`, *Images*: same `strip_exif.py` replacement.

## Every machine

- Remove `~/.claude/skills/hardware-change/`, `~/.claude/skills/hardware-doc-review/` and
  `~/.claude/agents/hardware-doc-reviewer.md` once the plugin is installed (`/hardware-change` becomes
  `/hardware:change`).
- `~/SynologyDrive/claude/` keeps the old copies as a backup.
