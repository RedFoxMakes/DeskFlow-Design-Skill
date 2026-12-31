"""Build only the v2 skill from an explicit inventory. No network or installation."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "deskflow-design"
OUTPUT = ROOT / "deskflow-design-2.0.zip"
MEMBERS = [
    "SKILL.md", "LICENSE", "agents/openai.yaml",
    "references/checks.md", "references/files.md", "references/motion.md",
    "references/performance.md", "references/preferences.md", "references/state.md",
    "references/surfaces.md", "references/windows.md",
    "scripts/idle_report.py", "scripts/layout_report.py",
]


def build():
    contents = {}
    for name in MEMBERS:
        p = SOURCE / name
        if not p.is_file() or p.resolve() != p:
            raise ValueError(name)
        contents[name] = p.read_bytes()
    with ZipFile(OUTPUT, "w") as z:
        for name, data in sorted(contents.items()):
            info = ZipInfo("deskflow-design/" + name, (2026, 12, 31, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, data, compress_type=ZIP_DEFLATED)


    alias = ROOT / "deskflow-design.zip"
    alias.write_bytes(OUTPUT.read_bytes())
    files = (ROOT / "deskflow-design-1.0.zip", OUTPUT, alias)
    lines = [f"{sha256(f.read_bytes()).hexdigest()}  {f.name}" for f in files]
    (ROOT / "SHA256SUMS").write_bytes(("\n".join(lines) + "\n").encode("ascii"))


if __name__ == "__main__":
    build()
