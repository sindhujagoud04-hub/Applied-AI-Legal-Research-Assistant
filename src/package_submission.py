from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

root = Path.cwd()
archive = root.parent / "Applied_AI_Submission.zip"

excluded_dirs = {
    ".venv", ".git", "__pycache__", ".pytest_cache",
    ".mypy_cache", ".ipynb_checkpoints", "node_modules"
}

excluded_suffixes = {".pyc", ".pyo", ".tmp", ".log"}
required = [
    "README.md",
    "requirements.txt",
    "Applied_AI_Assignment.pdf",
    "src/demo_app.py",
    "reports/technical_report.md",
    "reports/technical_report.pdf",
]

missing = [name for name in required if not (root / name).is_file()]
if missing:
    raise SystemExit(f"Missing required files: {missing}")

files = []
for path in root.rglob("*"):
    if not path.is_file():
        continue

    relative = path.relative_to(root)
    parts = relative.parts
    name = path.name.lower()

    if any(part in excluded_dirs for part in parts):
        continue
    if path.suffix.lower() in excluded_suffixes:
        continue
    if name.startswith(".env"):
        continue
    if any(word in name for word in ("secret", "credentials")):
        continue
    if name in {"id_rsa", "id_ed25519"}:
        continue
    if name in {"thumbs.db", ".ds_store"}:
        continue
    if path.resolve() == archive.resolve():
        continue

    files.append(path)

if not files:
    raise SystemExit("No files found to package.")

with ZipFile(archive, "w", ZIP_DEFLATED, compresslevel=6) as z:
    for path in files:
        z.write(path, path.relative_to(root))

with ZipFile(archive, "r") as z:
    bad = z.testzip()
    names = z.namelist()

    if bad:
        raise SystemExit(f"ZIP integrity failure: {bad}")

    forbidden = [
        name for name in names
        if any(part in excluded_dirs for part in Path(name).parts)
    ]
    if forbidden:
        raise SystemExit(f"Excluded folder found in ZIP: {forbidden[:5]}")

    print("ZIP integrity: PASS")
    print("Required files:")
    for item in required:
        print(f"  {item}: {'PASS' if item in names else 'MISSING'}")

print(f"\nFiles packaged: {len(files)}")
print(f"ZIP location: {archive}")
print(f"ZIP size: {archive.stat().st_size / (1024 * 1024):.2f} MB")
print(f".venv excluded: {not any('.venv/' in n for n in names)}")
