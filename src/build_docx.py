# -*- coding: utf-8 -*-
"""
Build the final Persian RTL DOCX from the CRISP-DM narrative.

- A4, margins top/right/bottom 3 cm, left 2 cm
- body: B Nazanin 13 pt (szCs 26), Latin Times New Roman 12 pt, justified, RTL
- headings: only the 4 CRISP-DM steps + title + sources section (bold, RTL)
- figures centred, caption «شکل n — ...»
- page numbers in the footer
- inline `code` column names stay LTR inside RTL text (wrapped in RLM U+200F)
"""
import json
import os
import re

from PIL import Image
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NARR = os.path.join(BASE, "CRISP-DM_Gym_Churn_Narrative_FA.md")
RESULTS = os.path.join(BASE, "output", "results.json")
FIGDIR = os.path.join(BASE, "figures")
OUT = os.path.join(BASE, "output", "CRISP-DM_Gym_Churn_FA.docx")

IMG_RE = re.compile(r"\[\[شکل\s*(\d+)\s*:\s*(.*?)\]\]")
PH_RE = re.compile(r"\{\{(\w+)\}\}")
LATIN_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_\-\.]*")
PERSIAN_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")

FIGURES = {
    1: "fig1_read_csv_table.png",
    2: "fig2_churn_distribution.png",
    3: "fig3_statistics_table.png",
    4: "fig4_boxplots.png",
    5: "fig5_churn_rates.png",
    6: "fig6_correlation_matrix.png",
    7: "fig7_preparation_process.png",
    8: "fig8_model_comparison.png",
    9: "fig9_modeling_process.png",
    10: "fig10_decision_tree.png",
    11: "fig11_roc_curves.png",
    12: "fig12_overfit_gap.png",
    13: "fig13_cv_scores.png",
    14: "fig14_pruning_path.png",
    15: "fig15_tuning_curves.png",
    16: "fig16_confusion_matrices.png",
    17: "fig17_precision_recall_curves.png",
    18: "fig18_error_metrics.png",
}

# values not produced by analysis.py (dataset citation / tooling)
EXTRA = {
    "DATASET_URL": "https://www.kaggle.com/datasets/adrianvinueza/gym-customers-features-and-churn",
    "DOWNLOAD_DATE": "۲۱ اکتبر ۲۰۲۶",
    "RM_VERSION": "۹٫۱۰٫۱۴",
}


# ---------------------------------------------------------------------------
# low-level OOXML helpers
# ---------------------------------------------------------------------------
def _set_rtl_para(p):
    pPr = p._p.get_or_add_pPr()
    if pPr.find(qn("w:bidi")) is None:
        pPr.append(OxmlElement("w:bidi"))


def _set_run_font(run, cs="B Nazanin", latin="Times New Roman", cs_half=26,
                  latin_half=24, bold=False, rtl=True):
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    rFonts.set(qn("w:ascii"), latin)
    rFonts.set(qn("w:hAnsi"), latin)
    rFonts.set(qn("w:cs"), cs)
    # latin size
    sz = rPr.find(qn("w:sz"))
    if sz is None:
        sz = OxmlElement("w:sz"); rPr.append(sz)
    sz.set(qn("w:val"), str(latin_half))
    # complex-script size
    szCs = rPr.find(qn("w:szCs"))
    if szCs is None:
        szCs = OxmlElement("w:szCs"); rPr.append(szCs)
    szCs.set(qn("w:val"), str(cs_half))
    if bold:
        b = rPr.find(qn("w:b"))
        if b is None:
            b = OxmlElement("w:b"); rPr.append(b)
    if rtl:
        if rPr.find(qn("w:rtl")) is None:
            rPr.append(OxmlElement("w:rtl"))
        lang = rPr.find(qn("w:lang"))
        if lang is None:
            lang = OxmlElement("w:lang"); rPr.append(lang)
        lang.set(qn("w:bidi"), "fa-IR")


def _add_rtl_run(p, text, cs_half, latin_half, bold):
    if text == "":
        return
    run = p.add_run()
    run.text = text
    _set_run_font(run, cs="B Nazanin", latin="Times New Roman",
                  cs_half=cs_half, latin_half=latin_half, bold=bold, rtl=True)


def _emit_rich(p, text, cs_half=26, latin_half=24, bold=False):
    """Split **bold** spans, then hand each chunk to _emit_segment.

    Without this the narrative's **markers** would be printed literally.
    """
    for j, chunk in enumerate(text.split("**")):
        if not chunk:
            continue
        _emit_segment(p, chunk, cs_half, latin_half, bold or (j % 2 == 1))


def _emit_segment(p, text, cs_half=26, latin_half=24, bold=False):
    """Add runs for a text that may contain `code` spans and Latin tokens.

    Code spans become LTR monospace runs; any Latin/ASCII token (operator
    names, numbers) is wrapped in RLM (U+200F) inside a LTR run so that
    parentheses and punctuation do not flip inside the RTL paragraph.
    """
    for i, seg in enumerate(text.split("`")):
        if seg == "":
            continue
        if i % 2 == 1:
            # code span: LTR, monospace, RLM-wrapped
            run = p.add_run()
            run.text = "\u200f" + seg + "\u200f"
            _set_run_font(run, cs="B Nazanin", latin="Consolas", cs_half=cs_half,
                          latin_half=20, bold=bold, rtl=False)
            continue
        pos = 0
        for m in LATIN_RE.finditer(seg):
            _add_rtl_run(p, seg[pos:m.start()], cs_half, latin_half, bold)
            run = p.add_run()
            run.text = "\u200f" + m.group(0) + "\u200f"
            _set_run_font(run, cs="B Nazanin", latin="Times New Roman",
                          cs_half=cs_half, latin_half=latin_half, bold=bold,
                          rtl=False)
            pos = m.end()
        _add_rtl_run(p, seg[pos:], cs_half, latin_half, bold)


# ---------------------------------------------------------------------------
# document structure
# ---------------------------------------------------------------------------
def add_title(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _set_rtl_para(p)
    run = p.add_run(text)
    _set_run_font(run, cs_half=32, latin_half=32, bold=True)
    return p


def add_heading(doc, text):
    """Real Word Heading 1 so the navigation pane/outline works, but with the
    document's own Persian look (B Nazanin, black, right-aligned, no Word blue)."""
    try:
        p = doc.add_paragraph(style="Heading 1")
    except KeyError:
        p = doc.add_paragraph()
    _set_rtl_para(p)  # bidi alone => right-aligned (start)
    run = p.add_run(text)
    _set_run_font(run, cs_half=28, latin_half=28, bold=True)
    run.font.color.rgb = RGBColor(0, 0, 0)
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.keep_with_next = True
    return p


def add_body(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    _set_rtl_para(p)
    _emit_rich(p, text)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.15
    return p


def add_caption(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _set_rtl_para(p)
    _emit_rich(p, text, cs_half=22, latin_half=20, bold=True)
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(10)
    return p


def add_figure(doc, num, desc):
    fname = FIGURES.get(num)
    path = os.path.join(FIGDIR, fname)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    # natural width at 200 dpi, capped to text width 15.5 cm
    with Image.open(path) as im:
        px_w = im.size[0]
    natural_cm = px_w / 200.0 * 2.54
    width_cm = min(15.5, natural_cm)
    run.add_picture(path, width=Cm(width_cm))
    num_fa = str(num).translate(PERSIAN_DIGITS)
    add_caption(doc, f"شکل {num_fa} — {desc.strip()}")


def add_page_number(doc):
    footer = doc.sections[0].footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    f1 = OxmlElement("w:fldChar"); f1.set(qn("w:fldCharType"), "begin")
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = "PAGE"
    f2 = OxmlElement("w:fldChar"); f2.set(qn("w:fldCharType"), "end")
    run._r.append(f1); run._r.append(it); run._r.append(f2)
    _set_run_font(run, cs_half=20, latin_half=20, rtl=False)


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------
def main():
    with open(RESULTS, encoding="utf-8") as fh:
        results = json.load(fh)
    repl = dict(results)
    repl.update(EXTRA)

    with open(NARR, encoding="utf-8") as fh:
        lines = fh.read().splitlines()

    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(3.0)
    sec.bottom_margin = Cm(3.0)
    sec.right_margin = Cm(3.0)
    sec.left_margin = Cm(2.0)
    # set default style font so empty/other paragraphs don't fall back to Calibri
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal._element.rPr.rFonts.set(qn("w:cs"), "B Nazanin")
    add_page_number(doc)

    in_comment = False
    for line in lines:
        s = line.strip()
        if in_comment:
            if "-->" in s:
                in_comment = False
            continue
        if s.startswith("<!--"):
            if "-->" not in s:
                in_comment = True
            continue
        if s == "":
            continue
        if s.startswith("# ") and not s.startswith("## "):
            add_title(doc, s[2:].strip())
        elif s.startswith("## "):
            add_heading(doc, s[3:].strip())
        else:
            # body paragraph: resolve placeholders, then split on image slots
            text = PH_RE.sub(lambda m: str(repl.get(m.group(1), m.group(0))), s)
            pos = 0
            for m in IMG_RE.finditer(text):
                pre = text[pos:m.start()]
                if pre.strip():
                    add_body(doc, pre)
                add_figure(doc, int(m.group(1)), m.group(2))
                pos = m.end()
            tail = text[pos:]
            if tail.strip():
                add_body(doc, tail)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    doc.save(OUT)
    print("saved", OUT)


if __name__ == "__main__":
    main()
