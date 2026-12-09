# src/

کدهای Python (مکمل RapidMiner). همه با **Python 3.11** اجرا شده‌اند.

| فایل | نقش | خروجی |
|---|---|---|
| `analysis.py` | کل تحلیل: شناخت داده، آماده‌سازی، پنج مدل، اعتبارسنجی ۱۰ تایی، تنظیم ابرپارامتر، هرس، ROC | `reports/results.json` |
| `make_extra_figures.py` | ساخت ۱۶ نمودار/جدول با برچسب انگلیسی (مثل خروجی RapidMiner) | `figures/*.png` |
| `build_docx.py` | گزارش فارسی CRISP-DM (RTL، B Nazanin، شمارهٔ صفحه، شکل‌ها) | `reports/CRISP-DM_Gym_Churn_FA.docx` |
| `build_technical_report.py` | گزارش فنی ۱۲ بخشی با جدول‌ها و نمودارها | `reports/Technical_Report_FA.docx` |
| `render_pdf.py` | تبدیل DOCX به PDF با Word COM | `*.pdf` |
| `run_rmp.py` | اجرای دسته‌ای پنج فایل `.rmp` و گزارش OK/خطا | خروجی کنسول |

## ترتیب اجرا

```bash
python src/analysis.py
python src/make_extra_figures.py
python src/build_technical_report.py
python src/build_docx.py
python src/render_pdf.py
```

## وابستگی‌ها

```bash
pip install -r requirements.txt
```

> `render_pdf.py` به Microsoft Word نیاز دارد (COM). بدون آن، DOCX ساخته می‌شود ولی PDF نه.

## اصل بازتولیدپذیری

همهٔ اعداد با `random_state = 42` تولید می‌شوند و در `reports/results.json` ذخیره می‌شوند؛ اجرای دوباره
باید همان مقادیر را بدهد. هیچ عددی در متن گزارش‌ها دستی وارد نشده است.
