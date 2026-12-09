"""Render the DOCX reports to PDF through Word COM (Persian fonts must be installed)."""
import os
import sys

import win32com.client as win32

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGETS = ["CRISP-DM_Gym_Churn_FA.docx", "Technical_Report_FA.docx"]


def render(name):
    doc = os.path.join(BASE, "output", name)
    if not os.path.exists(doc):
        print("missing:", doc)
        return
    pdf = doc[:-5] + ".pdf"
    if os.path.exists(pdf):
        os.remove(pdf)
    word = win32.gencache.EnsureDispatch("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    try:
        d = word.Documents.Open(doc, False, True)
        d.ExportAsFixedFormat(pdf, 17, False, 0, 0, 0, 0, 0, True, True, 0, True, True, False)
        print(f"{name}: pages={d.ComputeStatistics(2)} shapes={d.InlineShapes.Count} "
              f"bytes={os.path.getsize(pdf)}")
        d.Close(False)
    finally:
        word.Quit()


if __name__ == "__main__":
    for t in (sys.argv[1:] or TARGETS):
        render(t)
