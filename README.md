# ContextMind

**Simple for daily life, deep for research, smart for development.**

ContextMind is a lightweight, bilingual Agent Skill that routes requests by intent and adjusts collaboration depth. It is a communication and decision layer, not a workflow engine or a replacement for domain-specific skills.

## What's new in v0.4.0

- Intent-aware routing for mixed tasks and concise everyday questions.
- Adaptive depth based on deliverable, uncertainty, cost and risk.
- Existing-project review, decision alignment, execution and verification.
- Reuse of prior work and preservation of previous results when changing approach.
- Clear evidence levels, blockers and next steps; no unsupported completion claims.
- Automated portable package checks and a three-OS CI workflow.

## Installation

Download [ContextMind-v0.4.0.zip](ContextMind-v0.4.0.zip) for a compatible Skill importer, or extract and copy the `contextmind/` directory into your host's recognized skills directory. The directory must directly contain SKILL.md.

For local Codex or a compatible agent, clone or download this entire repository, then run in its root:

```bash
python setup.py --dry-run
python setup.py
```

On Windows use `py -3 setup.py` and on macOS/Linux use `python3 setup.py` if needed. Python 3 is required for the installer; ContextMind itself requires no API key or additional packages. Default destination: `~/.agents/skills/contextmind`. Use `--target PATH` for another host's skills parent directory. Existing ContextMind versions are backed up; unrelated settings are not changed.

Explicit invocation: `$contextmind` or the supported skill selector. Auto-discovery depends on the platform. For default behavior, merge the optional [global instruction template](AGENTS.md) into your host settings, or [ChatGPT custom instructions](CHATGPT-CUSTOM-INSTRUCTIONS.txt) into existing preferences. This is separate from local installation; no installer changes your online account.

## Structure

```
contextmind/
  SKILL.md
  agents/openai.yaml
  assets/icon.svg
  references/{daily,research,development,shared-principles}.md
setup.py
tests/test_release.py
.github/workflows/validate.yml
ContextMind-v0.4.0.zip
```

## Validation

Run `python -m unittest discover -s tests -v` from the repository root. Tests check structure, package bytes, dry run, initial installation, repeat installation, backup and upgrade, and refusal to replace unrelated content. See [VALIDATION.md](VALIDATION.md) for verified scope. The three-OS CI workflow is provided but has not yet been executed on GitHub.

MIT license; see LICENSE.
