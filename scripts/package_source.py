"""Build a portable source submission from a fixed allowlist."""

from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
FOLDERS = [
    "backend/app",
    "backend/tests",
    "ml/tests",
    "ml/notebooks",
    "docs",
    "frontend/src",
    "frontend/tests",
    "scripts",
    "reports",
    ".github/workflows",
]
EXTENSIONS = {
    ".py",
    ".ts",
    ".tsx",
    ".css",
    ".js",
    ".svg",
    ".html",
    ".ipynb",
    ".png",
    ".json",
    ".csv",
    ".md",
    ".yml",
}


def build():
    paths = set()
    for folder in FOLDERS:
        for path in (ROOT / folder).rglob("*"):
            if (
                path.is_file()
                and path.suffix in EXTENSIONS
                and ".ipynb_checkpoints" not in path.parts
            ):
                paths.add(path)
    for pattern in [
        "ml/*.py",
        "backend/*.py",
        "frontend/*.json",
        "frontend/*.ts",
        "frontend/*.js",
        "frontend/index.html",
        "*.md",
        "*.sh",
        "*.ps1",
        "requirements.txt",
        "requirements-win-py313.lock",
        ".env.example",
        ".dockerignore",
        ".gitattributes",
        ".gitignore",
        "Dockerfile",
        "docker-compose.yml",
        "pyproject.toml",
    ]:
        paths.update(ROOT.glob(pattern))
    target = ROOT / "release/SpamGuard-AI-source.zip"
    target.parent.mkdir(exist_ok=True)
    with ZipFile(target, "w", ZIP_DEFLATED) as archive:
        for path in sorted(paths):
            if not path.resolve().is_relative_to(ROOT) or path.is_symlink():
                raise ValueError("Unexpected path")
            archive.write(path, "spamguard-ai/" + path.relative_to(ROOT).as_posix())
    with ZipFile(target) as archive:
        assert archive.testzip() is None
        for name in archive.namelist():
            assert not name.endswith((".key", ".db", ".joblib", ".env", ".log"))
            assert all(
                ignored not in name for ignored in [".runtime/", "ml/data/", "node_modules/"]
            )
        print(target, len(archive.namelist()), target.stat().st_size)


if __name__ == "__main__":
    build()
