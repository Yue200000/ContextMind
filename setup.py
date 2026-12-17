"""Install the response skill locally; optionally publish a clean public repository."""
import argparse
import datetime
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
NAME = "contextmind"
BEGIN = "<!-- BEGIN contextmind -->"
END = "<!-- END contextmind -->"
PUBLIC_FILES = ["README.md", "AGENTS.md", "COPILOT-PERSONAL-INSTRUCTIONS.md", "CHATGPT-CUSTOM-INSTRUCTIONS.txt", "EVALUATION.md", "VALIDATION.md", "setup.py", "contextmind/SKILL.md"] + [f"contextmind/references/{x}.md" for x in ("daily", "research", "development", "shared-principles")]

def check_source():
    for rel in PUBLIC_FILES:
        p = ROOT / rel
        if not p.is_file() or p.is_symlink():
            raise RuntimeError(f"Missing or unsafe source: {rel}")

def fingerprint(p):
    return {f.relative_to(p).as_posix(): hashlib.sha256(f.read_bytes()).hexdigest() for f in p.rglob('*') if f.is_file()}

def install():
    home = Path.home()
    codex = Path(os.environ.get("CODEX_HOME") or home / ".codex").expanduser()
    dest = home / ".agents" / "skills" / NAME
    source = ROOT / NAME
    override = codex / "AGENTS.override.md"
    normal = codex / "AGENTS.md"
    active = override if override.is_file() and override.read_bytes().strip() else normal
    old = active.read_text(encoding="utf-8-sig") if active.exists() else ""
    if old.count(BEGIN) != old.count(END) or old.count(BEGIN) > 1 or (BEGIN in old and old.index(BEGIN) > old.index(END)):
        raise RuntimeError(f"Malformed managed block in {active}; inspect manually. No changes made.")
    block = BEGIN + "\n" + (ROOT / "AGENTS.md").read_text(encoding="utf-8").strip() + "\n" + END
    if BEGIN in old:
        new = old[:old.index(BEGIN)] + block + old[old.index(END) + len(END):]
    else:
        new = old.rstrip() + "\n\n" + block + "\n" if old.strip() else block + "\n"
    if dest.is_symlink() or active.is_symlink():
        raise RuntimeError("Existing target is a symlink; inspect manually. No changes made.")
    changed_skill = not dest.is_dir() or fingerprint(dest) != fingerprint(source)
    changed_rules = new != old
    backup = codex / "contextmind-backups" / datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    if changed_skill and dest.exists():
        if not dest.is_dir():
            raise RuntimeError(f"Skill destination is not a directory: {dest}")
        backup.mkdir(parents=True, exist_ok=True)
        shutil.copytree(dest, backup / NAME)
    if changed_rules and active.exists():
        backup.mkdir(parents=True, exist_ok=True)
        shutil.copy2(active, backup / active.name)
    if changed_skill:
        dest.parent.mkdir(parents=True, exist_ok=True)
        # Stage a complete copy before replacing only this skill's own directory.
        with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
            staged = Path(tmp) / NAME
            shutil.copytree(source, staged)
            if dest.exists():
                shutil.rmtree(dest)
            shutil.move(str(staged), str(dest))
    if changed_rules:
        active.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=active.parent, delete=False) as f:
            f.write(new)
            temp = f.name
        os.replace(temp, active)
    assert fingerprint(dest) == fingerprint(source)
    assert block in active.read_text(encoding="utf-8")
    print(f"LOCAL FILES VERIFIED: {dest}\nGLOBAL RULES: {active}")
    if backup.exists():
        print(f"BACKUP: {backup}")
    if override.exists():
        print("An override file exists; check instruction precedence if you later change/remove it.")
    print("Restart Codex and test a new session. Repository rules and host limits can affect behavior.")

def run(args, cwd=None, capture=False):
    return subprocess.run(args, cwd=cwd, check=True, text=True, capture_output=capture)

def publish(expected_owner):
    if not expected_owner:
        raise RuntimeError("--publish requires --expected-owner matching your GitHub login.")
    for command in ("git", "gh"):
        if not shutil.which(command):
            raise RuntimeError(f"Install {command} first; no remote changes made.")
    login = run(["gh", "api", "user", "--jq", ".login"], capture=True).stdout.strip()
    if login.lower() != expected_owner.lower():
        raise RuntimeError(f"Authenticated GitHub user is {login}, expected {expected_owner}. No remote changes made.")
    repo = f"{login}/{NAME}"
    # Never use an existing repository as a destination for publication.
    existing = subprocess.run(["gh", "repo", "view", repo, "--json", "nameWithOwner"], text=True, capture_output=True)
    if existing.returncode == 0:
        raise RuntimeError(f"{repo} already exists. Inspect it and update deliberately; not overwriting.")
    # gh repo create itself must succeed; any auth/network/name conflict stops the operation.
    with tempfile.TemporaryDirectory(prefix="adaptive-public-") as temp:
        stage = Path(temp)
        for rel in PUBLIC_FILES:
            dest = stage / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / rel, dest)
        run(["git", "init", "-b", "main"], cwd=stage)
        run(["git", "add", "--", *PUBLIC_FILES], cwd=stage)
        run(["git", "commit", "-m", "Publish ContextMind v0.2.0"], cwd=stage)
        run(["gh", "repo", "create", repo, "--public", "--source", str(stage), "--remote", "origin", "--push"], cwd=stage)
        local_sha = run(["git", "rev-parse", "HEAD"], cwd=stage, capture=True).stdout.strip()
        remote_sha = run(["gh", "api", f"repos/{repo}/commits/main", "--jq", ".sha"], capture=True).stdout.strip()
        visibility = run(["gh", "repo", "view", repo, "--json", "visibility", "--jq", ".visibility"], capture=True).stdout.strip()
        if local_sha != remote_sha or visibility != "PUBLIC":
            raise RuntimeError("Remote verification mismatch; inspect repository before retrying.")
        print(f"PUBLICATION VERIFIED: https://github.com/{repo}\nCOMMIT: {remote_sha}")

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--publish", action="store_true", help="Create a new PUBLIC repository; never overwrite existing repos")
    p.add_argument("--expected-owner", help="Expected authenticated GitHub login")
    a = p.parse_args()
    check_source()
    install()
    if a.publish:
        publish(a.expected_owner)
    print("ChatGPT: paste CHATGPT-CUSTOM-INSTRUCTIONS.txt into Settings > Personalization > Custom instructions > ChatGPT.")
    print("GitHub Copilot Chat: paste COPILOT-PERSONAL-INSTRUCTIONS.md into your personal instructions separately.")

if __name__ == "__main__":
    main()
