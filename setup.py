"""Install ContextMind locally without modifying unrelated settings."""
import argparse
import hashlib
import shutil
import tempfile
from datetime import datetime
from pathlib import Path

SOURCE = Path(__file__).resolve().parent / "contextmind"
REQUIRED = ["SKILL.md", "agents/openai.yaml", "references/daily.md",
            "references/research.md", "references/development.md",
            "references/shared-principles.md", "assets/icon.svg"]

def inventory(path):
    return {f.relative_to(path).as_posix(): hashlib.sha256(f.read_bytes()).hexdigest()
            for f in path.rglob("*") if f.is_file()}

def validate(path):
    if path.is_symlink() or any(p.is_symlink() for p in path.rglob("*")):
        raise ValueError(f"Refusing symlinked skill files: {path}")
    if not all((path / rel).is_file() for rel in REQUIRED):
        raise ValueError(f"Incomplete skill: {path}")
    if "name: contextmind" not in (path / "SKILL.md").read_text(encoding="utf-8").splitlines()[:12]:
        raise ValueError("Skill frontmatter name does not match contextmind.")

def install(parent, dry_run):
    validate(SOURCE)
    parent = parent.expanduser().absolute()
    dest = parent / "contextmind"
    if dest.is_symlink() or (dest.exists() and not dest.is_dir()):
        raise ValueError(f"Unsafe destination: {dest}")
    if dest.exists():
        skill = dest / "SKILL.md"
        if not skill.is_file() or "name: contextmind" not in skill.read_text(encoding="utf-8").splitlines()[:12]:
            raise ValueError(f"Existing directory is not recognized ContextMind: {dest}")
        if any(f.is_symlink() for f in dest.rglob("*")):
            raise ValueError("Refusing to replace skill containing symlinks.")
        if inventory(dest) == inventory(SOURCE):
            validate(dest)
            print(f"Already installed and verified: {dest}")
            return
    print(f"Destination: {dest}")
    if dry_run:
        print("Dry run: no files changed.")
        return
    parent.mkdir(parents=True, exist_ok=True)
    backup = None
    with tempfile.TemporaryDirectory(prefix=".contextmind-stage-", dir=parent) as tmp:
        staged = Path(tmp) / "contextmind"
        shutil.copytree(SOURCE, staged)
        validate(staged)
        if inventory(staged) != inventory(SOURCE):
            raise RuntimeError("Copy verification failed.")
        if dest.exists():
            backup_dir = parent.parent / "contextmind-backups"
            backup_dir.mkdir(parents=True, exist_ok=True)
            backup = backup_dir / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
            dest.rename(backup)
        try:
            staged.rename(dest)
            validate(dest)
            if inventory(dest) != inventory(SOURCE):
                raise RuntimeError("Installed file integrity check failed.")
        except Exception:
            if dest.exists():
                shutil.rmtree(dest)
            if backup is not None and backup.exists():
                backup.rename(dest)
            raise
    print(f"Installed and verified: {dest}")
    if backup is not None:
        print(f"Previous version saved: {backup}")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", type=Path, default=Path.home() / ".agents" / "skills",
                        help="Skill parent directory recognized by your local host")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    install(args.target, args.dry_run)
    if not args.dry_run:
        print("Open a new conversation and invoke ContextMind if supported.")
        print("Local installation is separate from ChatGPT account installation.")

if __name__ == "__main__":
    main()
