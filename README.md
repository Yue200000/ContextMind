# ContextMind

A lightweight, three-domain response and collaboration skill: Daily, Research, Development. It routes the current request and applies appropriate investigation, learning and communication principles. It is not an execution framework.

一个轻量的三场景 AI 回答与协作 Skill：日常、科研、开发。科研与开发共享学习原则和八项专家沟通原则。

## Install / 安装
[Download ContextMind v0.2.0 (ZIP) / 下载 v0.2.0 安装包](https://raw.githubusercontent.com/Yue200000/ContextMind/main/ContextMind-v0.2.0.zip)

Extract the ZIP first. The installable skill is `ContextMind-v0.2.0/contextmind/`.

Copy the `contextmind/` directory into a skills directory recognized by your Agent Skills-compatible host. In Codex environments supporting user skills, a common location is `~/.agents/skills/`. Check the installed host's documentation for the actual location. Invoke the skill explicitly if supported, e.g. `$contextmind`.

For hosts that support global instructions, optionally add: “For every request, classify the scene (DAILY, RESEARCH, DEVELOPMENT) and apply contextmind when available; keep ordinary questions concise.” A skill alone does not guarantee invocation on every turn.

## Examples / 使用示例
- Daily: translate a short message → direct translation.
- Research learning: explain WGCNA → principles, method, interpretation, limits, examples.
- Research consultation: find biomarkers in an existing dataset → inspect available previous work; define the research purpose; investigate methods and align major decisions before execution.
- Development learning: explain MCP → fundamentals, relationships, examples and limitations.
- Development design: build a platform similar to an open-source product → examine actual source/docs, clarify functional scope, compare approaches, define acceptance criteria.

## Scope and status
v0.2.0 narrows the earlier personal-ai-collaboration prototype to response principles only. No private chat history, account data, personal research files or execution tools are bundled. All rules are guidance for the host agent. Automatic invocation, behavior quality and tool access depend on the host. Static validation is not behavioral evaluation.

License not yet selected; this package is a release candidate, not an already licensed open-source publication.

## Global defaults and setup
`AGENTS.md` is the always-on default for local Codex; `COPILOT-PERSONAL-INSTRUCTIONS.md` can be pasted into GitHub Copilot Chat personal instructions. The latter is not automatically synchronized with Codex. Project-specific instructions and host constraints may override or limit defaults.

From this folder, run `python setup.py` to install locally, or `python setup.py --publish --expected-owner YOUR_GITHUB_LOGIN` to also publish a new public repository using an authenticated GitHub CLI. Requires Python 3; publishing additionally requires git, gh, authentication and repository-creation permission. Existing local configurations are preserved and backed up when changed; no existing remote repository is overwritten. No license has been selected. Do not publish any personal data or unrelated files.

## ChatGPT global response principles
Paste `CHATGPT-CUSTOM-INSTRUCTIONS.txt` into Settings > Personalization > Custom instructions > ChatGPT, enable if necessary, and save. Merge with any existing instructions rather than discarding them. The file is intentionally below 1,500 characters. Project instructions may override account instructions; merge the same principles into relevant projects as needed. This is a separate manual account setting, not a local install or GitHub sync. The installer cannot change account settings.
