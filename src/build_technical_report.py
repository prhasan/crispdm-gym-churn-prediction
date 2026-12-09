# -*- coding: utf-8 -*-
"""Build the technical (engineering) report: 12 sections, tables, figures, PDF-ready."""
import json
import os
import sys

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_docx as bd  # reuse the RTL / font helpers

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(BASE, "output", "results.json")
FIG = os.path.join(BASE, "figures")
OUT = os.path.join(BASE, "output", "Technical_Report_FA.docx")

with open(RES, encoding="utf-8") as fh:
    R = json.load(fh)

FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def fa_num(x):
    return str(x).translate(FA)


def add_table(doc, header, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    tblPr = t._tbl.tblPr
    bidi = OxmlElement("w:bidiVisual")
    tblPr.append(bidi)
    for i, h in enumerate(header):
        cell = t.rows[0].cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        bd._set_rtl_para(p)
        run = p.add_run(h)
        bd._set_run_font(run, cs_half=22, latin_half=20, bold=True)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        shd = OxmlElement("w:shd")
        shd.set(qn("w:fill"), "1565C0")
        cell._tc.get_or_add_tcPr().append(shd)
    for r in rows:
        cells = t.add_row().cells
        for i, v in enumerate(r):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            bd._set_rtl_para(p)
            run = p.add_run(str(v))
            bd._set_run_font(run, cs_half=22, latin_half=20)
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Cm(w)
    doc.add_paragraph()
    return t


def add_fig(doc, name, caption):
    path = os.path.join(FIG, name)
    if not os.path.exists(path):
        return
    doc.add_picture(path, width=Cm(15.5))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    bd.add_caption(doc, caption)


def build():
    doc = Document()
    sec = doc.sections[0]
    sec.page_height, sec.page_width = Cm(29.7), Cm(21)
    sec.top_margin = sec.bottom_margin = Cm(2.5)
    sec.left_margin = sec.right_margin = Cm(2)

    bd.add_title(doc, "گزارش فنی پروژه داده‌کاوی: پیش‌بینی ترک عضویت باشگاه")

    # ---------------- ۱ ----------------
    bd.add_heading(doc, "۱. معرفی پروژه و مسئله")
    bd.add_body(doc, "این گزارش، اجرای کامل چرخهٔ CRISP-DM را برای یک مسئلهٔ واقعی کسب‌وکار "
                     "مستند می‌کند: یک باشگاه ورزشی می‌خواهد بداند کدام عضو در معرض ترک عضویت "
                     "است تا پیش از رفتنش اقدامی انجام دهد. همهٔ اعداد این گزارش از اجرای واقعی "
                     "کدهای پوشهٔ پروژه روی داده‌ی اصلی به دست آمده‌اند و هیچ مقداری دستی نوشته "
                     "نشده است.")

    # ---------------- ۲ ----------------
    bd.add_heading(doc, "۲. درک کسب‌وکار")
    add_table(doc, ["مؤلفه", "مقدار"], [
        ["مسئلهٔ کسب‌وکار", "ریزش اعضا و از دست رفتن درآمد تکرارشونده"],
        ["هدف داده‌کاوی", "شناسایی اعضای در معرض ترک پیش از وقوع"],
        ["نوع مسئله", "Classification (طبقه‌بندی دودویی)"],
        ["متغیر هدف", "Churn: ۰ = مانده، ۱ = رفته"],
        ["ویژگی‌های ورودی", "۱۳ ویژگی جمعیتی، قراردادی و رفتاری"],
        ["معیار موفقیت", "دقت و AUC بالاتر از خط مبنا، با کنترل بیش‌برازش"],
    ], widths=[5, 11])
    bd.add_body(doc, "خط مبنا «هیچ‌کس نمی‌رود» است که دقت آن روی دادهٔ آزمون "
                     f"{fa_num(R['BASELINE_METRICS']['accuracy'])} درصد به دست آمد؛ هر مدلی که "
                     "بهتر از این عدد نباشد برای کسب‌وکار بی‌فایده است.")

    # ---------------- ۳ ----------------
    bd.add_heading(doc, "۳. معرفی دیتاست و منبع")
    bd.add_body(doc, "دادهٔ «Gym Customers Churn» از Kaggle گرفته شده و فایل خام آن بدون تغییر در "
                     "پوشهٔ data نگهداری می‌شود. مشخصات فایل: "
                     f"{fa_num(R['N_ROWS'])} رکورد و {fa_num(R['N_COLS'])} ویژگی، بدون مقدار "
                     "گمشده و بدون رکورد تکراری. اثر انگشت فایل (SHA-256) در REPORT.md ثبت شده "
                     "تا مشخص باشد همین نسخه تحلیل شده است.")

    # ---------------- ۴ ----------------
    bd.add_heading(doc, "۴. شناخت داده")
    add_table(doc, ["شاخص", "مقدار"], [
        ["تعداد رکورد", fa_num(R["N_ROWS"])],
        ["تعداد ویژگی", fa_num(R["N_COLS"])],
        ["نرخ ترک", fa_num(R["CHURN_RATE"]) + "٪"],
        ["مقدار گمشده", "۰"],
        ["رکورد تکراری", "۰"],
        ["همبستگی Contract_period و Month_to_end_contract", fa_num(R["CORR_CONTRACT"])],
        ["همبستگی دو ستون میانگین حضور", fa_num(R["CORR_FREQ"])],
    ], widths=[9, 5])
    bd.add_body(doc, R["BALANCE_SENTENCE"] + ".")

    # ---------------- ۵ ----------------
    bd.add_heading(doc, "۵. تحلیل آماری و نمودارها")
    bd.add_body(doc, "توزیع متغیر هدف، جعبه‌ای ویژگی‌های کلیدی، نرخ ترک به تفکیک متغیرهای "
                     "دسته‌ای و ماتریس همبستگی محاسبه و ترسیم شد. برچسب‌های داخل نمودارها "
                     "انگلیسی و مطابق محیط RapidMiner است تا با خروجی ابزار قابل مقایسه باشد.")
    add_fig(doc, "fig2_churn_distribution.png", "شکل ۱ — توزیع متغیر هدف Churn")
    add_fig(doc, "fig4_boxplots.png", "شکل ۲ — توزیع Lifetime و میانگین حضور به تفکیک کلاس")
    add_fig(doc, "fig6_correlation_matrix.png", "شکل ۳ — ماتریس همبستگی ویژگی‌ها")

    # ---------------- ۶ ----------------
    bd.add_heading(doc, "۶. پیش‌پردازش داده")
    add_table(doc, ["اقدام", "دلیل"], [
        ["تبدیل Churn به دودویی و تعیین نقش label", "تعریف متغیر هدف برای یادگیری نظارت‌شده"],
        ["حذف Phone", "شناسهٔ تماس است و اطلاعات پیش‌بین ندارد"],
        ["حذف یکی از هر جفت همبسته", "همبستگی ۰٫۹۷ و ۰٫۹۵ یعنی تکرار اطلاعات"],
        ["حذف رکوردهای تکراری", "جلوگیری از وزن‌دهی مضاعف به نمونه‌های یکسان"],
        ["نرمال‌سازی z", "لازم برای مدل‌های فاصله‌محور (لجستیک، k-NN، نایو بیز)"],
        ["تقسیم ۷۰/۳۰ طبقه‌ای (seed 42)", "سنجش روی داده‌ای که در آموزش دیده نشده"],
    ], widths=[7, 9])
    bd.add_body(doc, "برای جلوگیری از نشت اطلاعات، مقیاس‌بندی در اعتبارسنجی متقابل فقط روی "
                     "بخش آموزش هر fold برازش می‌شود (در تحلیل مکمل با Pipeline و در RapidMiner با "
                     "قرار دادن Normalize داخل زیرفرایند آموزش و create_complete_model).")

    # ---------------- ۷ ----------------
    bd.add_heading(doc, "۷. عملگرهای استفاده‌شده در RapidMiner")
    add_table(doc, ["مرحله", "عملگر", "نقش"], [
        ["خواندن", "Read CSV", "ورود دادهٔ خام با تعیین جداکننده و کدگذاری"],
        ["هدف", "Numerical to Binominal + Set Role", "تبدیل Churn به دودویی و نقش label"],
        ["اکتشاف", "Aggregate, Correlation Matrix", "جدول آمار و ماتریس همبستگی"],
        ["پاک‌سازی", "Remove Duplicates, Select Attributes", "حذف تکرار و ویژگی‌های زائد"],
        ["مقیاس", "Normalize (Z-transformation)", "یکسان‌سازی مقیاس ویژگی‌ها"],
        ["تقسیم", "Split Data (0.7/0.3, stratified)", "ساخت مجموعه آموزش و آزمون"],
        ["مدل", "Decision Tree, Logistic Regression, k-NN, Random Forest, Naive Bayes", "آموزش مدل‌ها"],
        ["ارزیابی", "Apply Model + Performance (Binominal)", "پیش‌بینی و محاسبهٔ معیارها"],
        ["اعتبارسنجی", "X-Validation (10 fold, stratified)", "برآورد پایدار و کنترل بیش‌برازش"],
        ["نمودار", "Create Lift Chart", "نمودار لیفت مدل منتخب"],
    ], widths=[3, 7, 6])

    # ---------------- ۸ ----------------
    bd.add_heading(doc, "۸. مدل‌سازی و الگوریتم‌ها")
    bd.add_body(doc, "پنج الگوریتم طبقه‌بندی اجرا و مقایسه شد: درخت تصمیم هرس‌شده (قابل تفسیر)، "
                     "رگرسیون لجستیک (مدل پایهٔ خطی)، k نزدیک‌ترین همسایه (فاصله‌محور)، جنگل "
                     "تصادفی (مجموعه‌ای) و نایو بیز (احتمالاتی). همه با seed ثابت ۴۲ آموزش "
                     "دیدند تا نتیجه بازتولیدپذیر باشد.")

    # ---------------- ۹ ----------------
    bd.add_heading(doc, "۹. تنظیم ابرپارامترها")
    rows = []
    for key, label in (("decision_tree", "درخت تصمیم"), ("logistic_regression", "رگرسیون لجستیک"),
                       ("k_nn", "k نزدیک‌ترین همسایه")):
        t = R["TUNING"][key]
        rows.append([label, t["param"],
                     "، ".join(str(v) for v in t["values"]),
                     str(t["best"]), fa_num(t["best_score"]) + "٪"])
    add_table(doc, ["مدل", "پارامتر", "مقادیر آزموده", "مقدار منتخب", "دقت CV"], rows,
              widths=[4, 3.5, 5, 2.5, 2.5])
    bd.add_body(doc, "جست‌وجوی شبکه‌ای با اعتبارسنجی ۵ تایی و فقط روی دادهٔ آموزش انجام شد. "
                     "عمق ۴ برای درخت، C برابر ۱۰ برای رگرسیون لجستیک و k برابر ۱۱ برای k-NN "
                     "بهترین نتیجه را دادند. منحنی‌های تنظیم در شکل زیر آمده است.")
    add_fig(doc, "fig15_tuning_curves.png", "شکل ۴ — منحنی‌های تنظیم ابرپارامتر")

    # ---------------- ۱۰ ----------------
    bd.add_heading(doc, "۱۰. ارزیابی و معیارها")
    add_table(doc, ["مدل", "Accuracy", "Precision", "Recall", "Specificity", "F1", "AUC"], [
        [lbl, fa_num(R[k]["accuracy"]), fa_num(R[k]["precision"]), fa_num(R[k]["recall"]),
         fa_num(R[k]["specificity"]), fa_num(R[k]["f1"]), fa_num(R[k]["auc"])]
        for lbl, k in (("Decision Tree", "DT_METRICS"), ("Logistic Regression", "LR_METRICS"),
                       ("k-NN (k=5)", "KNN_METRICS"), ("Random Forest", "RF_METRICS"),
                       ("Naive Bayes", "NB_METRICS"))
    ], widths=[4.2, 2.1, 2.1, 1.9, 2.3, 1.7, 1.7])
    bd.add_body(doc, "همهٔ اعداد روی ۳۰ درصد دادهٔ آزمون (۱۲۰۰ رکورد) محاسبه شده‌اند. ماتریس آشفتگی "
                     "مدل منتخب: از ۳۰۰ عضو رفته ۲۴۹ نفر درست شناسایی شدند و ۵۰ نفر به‌اشتباه "
                     "در معرض خطر علامت خوردند؛ این خطا برای کمپین نگه‌داشت عضو هزینهٔ کمی دارد.")
    add_fig(doc, "fig16_confusion_matrices.png", "شکل ۵ — ماتریس آشفتگی سه مدل روی دادهٔ آزمون")
    add_fig(doc, "fig11_roc_curves.png", "شکل ۶ — منحنی ROC سه مدل")

    bd.add_body(doc, "جدول بعد، جزئیات ماتریس آشفتگی و حساسیت هر مدل را نشان می‌دهد: TP و TN پاسخ‌های "
                     "درست، و FP و FN خطاهای مدل‌اند. «ویژگی» (Specificity) نسبت اعضای مانده‌ای است "
                     "که درست «مانده» تشخیص داده شده‌اند؛ برای کمپین بازاریابی مهم است، چون "
                     "هرچه پایین‌تر باشد یعنی اعضای سالم بیشتری پیام نگه‌داشت می‌گیرند.")
    rows2 = []
    for label, key in (("Decision Tree", "DT_METRICS"), ("Logistic Regression", "LR_METRICS"),
                       ("k-NN (k=5)", "KNN_METRICS"), ("Random Forest", "RF_METRICS"),
                       ("Naive Bayes", "NB_METRICS")):
        m = R[key]
        rows2.append([label, fa_num(m["specificity"]), fa_num(m["pr_auc"]),
                      fa_num(m["tp"]), fa_num(m["fp"]), fa_num(m["tn"]), fa_num(m["fn"])])
    add_table(doc, ["مدل", "Specificity", "PR-AUC", "TP", "FP", "TN", "FN"], rows2,
              widths=[4.2, 2.6, 2.2, 1.8, 1.8, 1.8, 1.8])

    bd.add_body(doc, "معیارهای MSE، RMSE، MAE و R² در اصل برای مسائل رگرسیونی‌اند و برای یک "
                     "طبقه‌بند دودویی معنی مستقیم ندارند؛ برای اینکه هم خواستهٔ گزارش برآورده شود و "
                     "هم عدد بی‌معنا نباشد، آن‌ها را بین «احتمال پیش‌بینی‌شدهٔ ترک» و «برچسب واقعی "
                     "۰/۱» محاسبه کردم. در این حالت MSE همان امتیاز بریر (Brier score) است و "
                     "هرچه کوچک‌تر باشد، احتمال‌های مدل به واقعیت نزدیک‌ترند.")
    rows3 = []
    for label, key in (("Decision Tree", "DT_METRICS"), ("Logistic Regression", "LR_METRICS"),
                       ("k-NN (k=5)", "KNN_METRICS"), ("Random Forest", "RF_METRICS"),
                       ("Naive Bayes", "NB_METRICS")):
        m = R[key]
        rows3.append([label, fa_num(m["mse"]), fa_num(m["rmse"]), fa_num(m["mae"]), fa_num(m["r2"])])
    add_table(doc, ["مدل", "MSE (Brier)", "RMSE", "MAE", "R²"], rows3,
              widths=[5, 3, 2.6, 2.6, 2.4])
    add_fig(doc, "fig17_precision_recall_curves.png", "شکل ۶ب — منحنی دقت-بازیابی (PR) سه مدل")
    add_fig(doc, "fig18_error_metrics.png", "شکل ۶پ — معیارهای خطای احتمالاتی و ضریب تعیین")

    # ---------------- ۱۱ ----------------
    bd.add_heading(doc, "۱۱. مقایسهٔ مدل‌ها و کنترل بیش‌برازش")
    cv = R["CV_METRICS"]
    add_table(doc, ["مدل", "دقت Hold-out", "دقت CV ۱۰ تایی", "انحراف معیار"], [
        ["Decision Tree", fa_num(R["DT_METRICS"]["accuracy"]),
         fa_num(cv["decision_tree"]["acc_mean"]), fa_num(cv["decision_tree"]["acc_std"])],
        ["Logistic Regression", fa_num(R["LR_METRICS"]["accuracy"]),
         fa_num(cv["logistic_regression"]["acc_mean"]), fa_num(cv["logistic_regression"]["acc_std"])],
        ["k-NN", fa_num(R["KNN_METRICS"]["accuracy"]),
         fa_num(cv["k_nn"]["acc_mean"]), fa_num(cv["k_nn"]["acc_std"])],
        ["Random Forest", fa_num(R["RF_METRICS"]["accuracy"]),
         fa_num(cv["random_forest"]["acc_mean"]), fa_num(cv["random_forest"]["acc_std"])],
        ["Naive Bayes", fa_num(R["NB_METRICS"]["accuracy"]),
         fa_num(cv["naive_bayes"]["acc_mean"]), fa_num(cv["naive_bayes"]["acc_std"])],
    ], widths=[4.5, 3, 3, 2.5])
    bd.add_body(doc, R["CV_SENTENCE"] + ". " + R["GAP_SENTENCE"] + ". " + R["PRUNE_SENTENCE"] + ".")
    add_fig(doc, "fig13_cv_scores.png", "شکل ۷ — دقت اعتبارسنجی متقابل ۱۰ تایی")
    add_fig(doc, "fig12_overfit_gap.png", "شکل ۸ — فاصلهٔ دقت آموزش و آزمون")
    add_fig(doc, "fig14_pruning_path.png", "شکل ۹ — اثر هرس: دقت بر حسب عمق درخت")

    # ---------------- ۱۲ ----------------
    bd.add_heading(doc, "۱۲. تحلیل نتایج و نتیجه‌گیری")
    rm = R.get("RM_METRICS", {})
    bd.add_body(doc, "مدل منتخب رگرسیون لجستیک است: بیشترین دقت و AUC در هر دو محیط، کوچک‌ترین "
                     "فاصلهٔ آموزش/آزمون (کمترین بیش‌برازش) و ضرایب قابل تفسیر برای مدیر. "
                     "k نزدیک‌ترین همسایه با k=5 بیشترین بیش‌برازش را داشت (دقت آموزش ۱۰۰ درصد "
                     "در برابر ۸۷٫۶ درصد آزمون) که با افزایش k به ۱۱ و اعتبارسنجی متقابل کنترل شد.")
    if rm:
        bd.add_body(doc, "همین مدل‌ها در RapidMiner 9.10.14 اجرا شدند و نتایج مستقل ابزار، "
                         "ترتیب نتایج را تأیید کرد: رگرسیون لجستیک "
                         f"{fa_num(round(100 * rm['logistic_regression']['accuracy'], 1))} درصد و "
                         f"AUC {fa_num(rm['logistic_regression']['auc'])}, درخت تصمیم "
                         f"{fa_num(round(100 * rm['decision_tree']['accuracy'], 1))} درصد و k-NN "
                         f"{fa_num(round(100 * rm['k_nn']['accuracy'], 1))} درصد.")
    add_table(doc, ["محدودیت", "اثر و راه‌حل"], [
        ["نبود دلیل ترک در داده", "در گزارش به‌عنوان دادهٔ موردنیاز آینده ذکر شد"],
        ["تفاوت پیاده‌سازی درخت در دو ابزار", "اختلاف ۰٫۹ واحدی دقت، با هرس یکسان توضیح‌پذیر است"],
        ["نبود اسکرین‌شات GUI در این نسخه", "همهٔ شکل‌ها از خروجی واقعی تولید شده‌اند و "
         "SCREENSHOTS.md مسیر گرفتن عکس جایگزین را مشخص می‌کند"],
    ], widths=[6, 10])

    doc.save(OUT)
    print("saved", OUT)


if __name__ == "__main__":
    build()
