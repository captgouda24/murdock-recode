"""Re-download the D-PLACE EA and SCCS CLDF datasets at the pinned commits into data/dplace/.

Usage: python3 scripts/download_dplace.py
"""
import pathlib, shutil, subprocess, tempfile

PINS = {
    "ea": ("https://github.com/D-PLACE/dplace-dataset-ea", "5aa46eea62815daa283ac67cc757065a1b3be16e"),   # v3.3
    "sccs": ("https://github.com/D-PLACE/dplace-dataset-sccs", "734044bf96880420d64156625e869c6d57a734a7"),
}
ROOT = pathlib.Path(__file__).resolve().parents[1]

for name, (url, sha) in PINS.items():
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["git", "clone", "-q", url, tmp], check=True)
        subprocess.run(["git", "-C", tmp, "checkout", "-q", sha], check=True)
        out = ROOT / "data" / "dplace" / name
        shutil.rmtree(out, ignore_errors=True)
        shutil.copytree(pathlib.Path(tmp) / "cldf", out)
        shutil.copy(pathlib.Path(tmp) / "LICENSE", out / "LICENSE")
        print(name, sha, "->", out)
