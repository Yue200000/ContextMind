# Validation — v0.4.0

Verified in a Linux test environment:
- Skill creator format validation passed.
- Three automated release tests passed: structure, byte-identical skill ZIP, and installer lifecycle (dry run, initial install, repeat install, backup upgrade, refusal to overwrite unrelated files).
- Representative explicit-use behavior tests: ordinary English translation stayed concise; scientific consultation rejected post-hoc significance fishing and respected discussion-only scope; technical troubleshooting requested evidence and avoided unrequested code changes.

Limitations:
- Behavioral checks are representative, not a statistical A/B evaluation or proof of universal automatic selection.
- Windows/macOS CI has been configured but has not been run on GitHub yet. A local host must recognize its configured skills path.
- Local installation, online account configuration, and global default instructions are separate.
