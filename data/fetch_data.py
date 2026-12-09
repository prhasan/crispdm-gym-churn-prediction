"""Fetch the Gym Churn dataset from Kaggle (or verify the local copy).

The file is already committed, so this script is only for re-download or integrity check.
Kaggle file download needs an API token (https://www.kaggle.com/settings -> Create New Token),
placed at %USERPROFILE%\\.kaggle\\kaggle.json. The metadata endpoint used below needs no token.
"""
import hashlib
import os
import sys
import urllib.request

URL = ("https://www.kaggle.com/api/v1/datasets/download/"
       "adrianvinueza/gym-customers-features-and-churn")
SHA256 = "8b6c2c47f178901fdbc7116d65b593ac392c21514dde4ce7e83e788cbd7bc7b6"
HERE = os.path.dirname(os.path.abspath(__file__))
TARGET = os.path.join(HERE, "gym_churn_us.csv")


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify():
    if not os.path.exists(TARGET):
        print("missing:", TARGET)
        return False
    digest = sha256_of(TARGET)
    ok = digest == SHA256
    print(f"sha256 = {digest}")
    print("MATCH" if ok else "MISMATCH — file differs from the analysed version")
    return ok


def download():
    print("downloading from Kaggle (needs ~/.kaggle/kaggle.json) ...")
    try:
        import kaggle  # noqa: F401  (official client)
    except ImportError:
        print("install first:  pip install kaggle")
        return False
    os.system(f'kaggle datasets download -d adrianvinueza/gym-customers-features-and-churn '
              f'-f gym_churn_us.csv -p "{HERE}" --force')
    return verify()


if __name__ == "__main__":
    if "--download" in sys.argv:
        sys.exit(0 if download() else 1)
    sys.exit(0 if verify() else 1)
