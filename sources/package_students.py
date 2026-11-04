"""Package only the student website and verify every archived file."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

root = Path(__file__).resolve().parents[1]
student_root = root / "students"
files = sorted(path for path in student_root.rglob("*")
               if path.is_file() and path.suffix.lower() in {".html", ".py", ".txt"}
               and "__pycache__" not in path.parts)
assert files and all(path.resolve().is_relative_to(student_root.resolve()) for path in files)
archive = root / "distribution/AI-ML-student-website.zip"
archive.parent.mkdir(exist_ok=True)
with ZipFile(archive, "w", compression=ZIP_DEFLATED) as zipped:
    for path in files:
        zipped.write(path, path.relative_to(root).as_posix())
with ZipFile(archive) as zipped:
    names = zipped.namelist()
    expected = [path.relative_to(root).as_posix() for path in files]
    assert names == expected
    assert all(name.startswith("students/") for name in names)
    assert not any(part in {"instructor", "sources", "__pycache__"}
                   for name in names for part in Path(name).parts)
    assert zipped.testzip() is None
    for path in files:
        assert zipped.read(path.relative_to(root).as_posix()) == path.read_bytes()
print(f"Verified {len(files)} student-only files in {archive}")
for name in names:
    print(name)
