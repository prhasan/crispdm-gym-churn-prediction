"""Run the consolidated RapidMiner process (and optionally the step-by-step files).

    python run_rmp.py            # only the single consolidated process
    python run_rmp.py --steps    # also runs rapidminer/steps/*.rmp

The .rmp files read the dataset from C:/gym/gym_churn_us.csv because the RapidMiner
launcher mangles non-ASCII paths on Windows; this script copies the CSV there (and
mirrors each process to an ASCII path) before running.
"""
import os
import shutil
import subprocess
import sys

STUDIO = r"C:\Program Files\RapidMiner\RapidMiner Studio"
BATCH = os.path.join(STUDIO, "scripts", "rapidminer-batch.bat")
HERE = os.path.dirname(os.path.abspath(__file__))

HERE_ROOT = os.path.dirname(HERE)
DATA_SRC = os.path.join(HERE_ROOT, "data", "gym_churn_us.csv")
DATA_DST = r"C:\gym\gym_churn_us.csv"

MARKERS = {
    "LICENSE_BLOCKED": "only permits up to 0 rows",
    "XML_INVALID": "must be unique",
    "UNKNOWN_PARAM": "Unknown parameter",
    "OK": "Process finished successfully",
}


def run_one(path):
    name = os.path.basename(path)
    if not os.path.exists(path):
        return "MISSING", f"{path} not found"
    if os.path.exists(DATA_SRC):
        os.makedirs(os.path.dirname(DATA_DST), exist_ok=True)
        shutil.copy2(DATA_SRC, DATA_DST)
    ascii_dir = r"C:\gym\rmp"
    os.makedirs(ascii_dir, exist_ok=True)
    ascii_path = os.path.join(ascii_dir, name)
    shutil.copy2(path, ascii_path)

    cmd = ["cmd.exe", "/c", BATCH, "-f", ascii_path]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = (p.stdout or "") + (p.stderr or "")
    for verdict, marker in MARKERS.items():
        if marker in out:
            detail = [l.strip() for l in out.splitlines() if marker in l][0]
            return verdict, detail
    return ("EXIT_%d" % p.returncode), out.strip().splitlines()[-1] if out.strip() else "(no output)"


def main():
    targets = [os.path.join(HERE, "CRISP-DM_Gym_Churn_Final.rmp")]
    if "--steps" in sys.argv:
        steps = os.path.join(HERE, "steps")
        if os.path.isdir(steps):
            targets += [os.path.join(steps, f) for f in sorted(os.listdir(steps)) if f.endswith(".rmp")]

    verdicts = []
    for path in targets:
        verdict, detail = run_one(path)
        verdicts.append(verdict)
        print(f"{os.path.basename(path):38s} {verdict:16s} {detail[:100]}")

    ok = verdicts.count("OK")
    print(f"\n{ok}/{len(targets)} processes finished successfully")
    return 0 if ok == len(targets) else 1


if __name__ == "__main__":
    sys.exit(main())
