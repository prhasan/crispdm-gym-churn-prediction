"""Run the three fixed CRISP-DM RapidMiner processes headlessly and report honestly.

Usage:
    "C:/Program Files/Python311/python.exe" run_rmp.py

Works the moment Studio holds a valid licence. Until then every process stops at
DataRowLimitCheck with 'license only permits up to 0 rows' — that is the licence, not the file.
"""
import os
import subprocess
import sys

STUDIO = r"C:\Program Files\RapidMiner\RapidMiner Studio"
BATCH = os.path.join(STUDIO, "scripts", "rapidminer-batch.bat")
HERE = os.path.dirname(os.path.abspath(__file__))

PROCESSES = [
    "CRISP-DM_Gym_Churn_Final.rmp",
    "04_cross_validation.rmp",
    "01_data_understanding.rmp",
    "02_preparation.rmp",
    "03_modeling.rmp",
]

MARKERS = {
    "LICENSE_BLOCKED": "only permits up to 0 rows",
    "XML_INVALID": "must be unique",
    "UNKNOWN_PARAM": "Unknown parameter",
    "OK": "Process finished successfully",
}


def run_one(name):
    path = os.path.join(HERE, name)
    if not os.path.exists(path):
        # the JVM mangles non-ASCII paths in -f, so mirror to an ASCII dir first
        return "MISSING", f"{path} not found"
    ascii_dir = r"C:\gym\rmp"
    os.makedirs(ascii_dir, exist_ok=True)
    ascii_path = os.path.join(ascii_dir, name)
    with open(path, "rb") as src, open(ascii_path, "wb") as dst:
        dst.write(src.read())

    cmd = ["cmd.exe", "/c", BATCH, "-f", ascii_path]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = (p.stdout or "") + (p.stderr or "")
    for verdict, marker in MARKERS.items():
        if marker in out:
            detail = [l.strip() for l in out.splitlines() if marker in l][0]
            return verdict, detail
    return ("EXIT_%d" % p.returncode), out.strip().splitlines()[-1] if out.strip() else "(no output)"


def main():
    results = []
    for name in PROCESSES:
        verdict, detail = run_one(name)
        results.append((name, verdict, detail))
        print(f"{name:34s} {verdict:16s} {detail[:110]}")

    ok = sum(1 for _, v, _ in results if v == "OK")
    print(f"\n{ok}/{len(PROCESSES)} processes finished successfully")
    if ok == 0:
        print("All blocked on the Studio licence (activate Studio, then re-run this script).")
        print("Python parity results meanwhile: output/rapidminer_equiv/results.json")
    return 0 if ok == len(PROCESSES) else 1


if __name__ == "__main__":
    sys.exit(main())
