# Installing Seal

Seal is a folder, not one file. Copy all of it and keep this layout, since the script finds the tables relative to itself:

```text
seal/
  SKILL.md               instructions the agent reads
  INSTALL.md             this file
  rings.csv              O-ring sizes
  glands.csv             gland design charts
  scripts/seal_check.py  calculator
```

## 1. Python
Version 3.8 or newer. No packages needed. Check with `python --version`. If it is missing:

- Windows: `winget install Python.Python.3.13`, then open a new terminal
- macOS: `brew install python`
- Debian or Ubuntu: `sudo apt install python3`

Use `python3` on macOS and Linux. An agent should ask before installing Python.

## 2. The skill

- **Backplane**: ask an agent to register the folder with `skill_add` and `local_path` set to it, then approve the script when prompted. Backplane gives it to every provider.
- **Claude Code**: copy the folder to `~/.claude/skills/seal` (or `.claude/skills/seal` in one project).
- **Codex**: copy the folder to `~/.codex/skills/seal`.

On Windows PowerShell, from the folder that contains `seal`:

```powershell
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Copy-Item -Recurse seal "$HOME\.claude\skills\"
```

Start a new session afterwards.

## 3. Check it
From inside the `seal` folder:

```powershell
python scripts/seal_check.py --selftest
```

It should print `selftest OK`. `BLOCKED: ... No such file` means a CSV was not copied.
