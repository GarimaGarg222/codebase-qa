import os
import stat
import shutil
import git
from pathlib import Path


SUPPORTED_EXTENSIONS = {
    ".py",   # Python
    ".js",   # JavaScript
    ".ts",   # TypeScript
    ".jsx",  # React JSX
    ".tsx",  # React TSX
    ".java", # Java
}

IGNORE_DIRS = {
    ".git", "node_modules", "__pycache__", ".venv",
    "venv", "env", "dist", "build", ".next", "target"
}


def remove_readonly(func, path, excinfo):
    """Fix Windows read-only permission error on .git files."""
    os.chmod(path, stat.S_IWRITE)
    func(path)


def clone_repo(repo_url: str, dest: str = "./data/repo") -> str:
    """
    Clone a GitHub repo to local disk.
    If already cloned, delete and re-clone fresh.
    """
    dest_path = Path(dest)

    if dest_path.exists():
        shutil.rmtree(dest_path, onerror=remove_readonly)  # ← Windows fix

    print(f"📥 Cloning {repo_url}...")
    git.Repo.clone_from(repo_url, dest_path)
    print(f"✅ Cloned to {dest_path}")
    return str(dest_path)


def collect_files(repo_path: str) -> list[dict]:
    """
    Walk the repo and collect all supported source files.
    Returns list of dicts with file path and content.
    """
    files = []
    repo = Path(repo_path)

    for filepath in repo.rglob("*"):
        # Skip ignored directories
        if any(ignored in filepath.parts for ignored in IGNORE_DIRS):
            continue

        # Only process supported file types
        if filepath.suffix not in SUPPORTED_EXTENSIONS:
            continue

        # Skip very large files (>500KB)
        if filepath.stat().st_size > 500_000:
            continue

        try:
            content = filepath.read_text(encoding="utf-8", errors="ignore")
            if content.strip():  # skip empty files
                files.append({
                    "path": str(filepath.relative_to(repo)),
                    "abs_path": str(filepath),
                    "content": content,
                    "language": get_language(filepath.suffix),
                    "size": len(content),
                })
        except Exception as e:
            print(f"⚠️  Could not read {filepath}: {e}")

    print(f"📁 Found {len(files)} source files")
    return files


def get_language(ext: str) -> str:
    mapping = {
        ".py": "python",
        ".js": "javascript",
        ".ts": "typescript",
        ".jsx": "javascript",
        ".tsx": "typescript",
        ".java": "java",
    }
    return mapping.get(ext, "unknown")