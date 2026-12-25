# پیش‌بینی ترک عضویت باشگاه با CRISP-DM — RapidMiner

**Gym Customer Churn Prediction — a reproducible CRISP-DM case study (RapidMiner 9.10.14)**

پروژه‌ای کامل و اجراشده برای یک مسئلهٔ واقعی کسب‌وکار: پیش‌بینی اینکه کدام عضو باشگاه ورزشی عضویتش را
ترک می‌کند، با اجرای کامل چرخهٔ CRISP-DM در **RapidMiner** و کنترل صحت نتایج.

> همهٔ اعداد این مخزن از اجرای واقعی فایل‌های همین مخزن روی دادهٔ اصلی به دست آمده‌اند؛ هیچ عدد یا نموداری
> ساختگی نیست. فایل‌های `.rmp` با `Process finished successfully` اجرا شده‌اند.

<details open>
<summary><b>English overview</b></summary>

**What it is.** A complete CRISP-DM project that predicts which gym members will cancel their membership. It runs as a binary classification problem on the public Kaggle *Gym Customers Churn* dataset: 4,000 members, 13 features and a 26.5% churn rate.

**What was done**

- **Data understanding:** distributions, outliers and correlations. Two redundant feature pairs were found (r = 0.97 and r = 0.95).
- **Preparation and modelling:** five models were built in RapidMiner 9.10 and cross-checked in Python (scikit-learn): logistic regression, random forest, naive Bayes, k-NN and a pruned decision tree.
- **Evaluation:** on a 30% hold-out of 1,200 rows with a fixed seed of 42, the metrics were accuracy, precision, recall, specificity, F1, ROC-AUC, PR-AUC, the confusion matrix and the Brier score. 10-fold cross-validation and a pruning study were used to control overfitting.

**Result.** Logistic regression performed best: 90.1% accuracy, ROC-AUC 0.96 and PR-AUC 0.913 on the hold-out set, and 90.9% ± 1.4 under 10-fold cross-validation. The no-churn baseline reaches 73.5%.

**Reproduce**

```bash
pip install -r requirements.txt
python src/analysis.py            # all metrics -> reports/results.json
python src/make_extra_figures.py  # figures -> figures/
```

The RapidMiner processes are in [`rapidminer/`](rapidminer/), and the full reports (in Persian) are in [`reports/`](reports/).

**Licences:** code is MIT; the dataset is CC BY-NC-SA 4.0 (see [`data/LICENSE-DATA.md`](data/LICENSE-DATA.md)).

</details>

---

## فهرست
1. [نتایج کلیدی](#نتایج-کلیدی)
2. [مسئلهٔ کسب‌وکار](#مسئلهٔ-کسبوکار-business-understanding)
3. [دیتاست](#دیتاست)
4. [ساختار مخزن](#ساختار-مخزن)
5. [شناخت داده](#شناخت-داده-data-understanding)
6. [پیش‌پردازش](#پیشپردازش-data-preparation)
7. [مدل‌سازی و ابرپارامترها](#مدلسازی-و-ابرپارامترها)
8. [ارزیابی و نتایج](#ارزیابی-و-نتایج)
9. [کنترل بیش‌برازش، هرس و اعتبارسنجی متقابل](#کنترل-بیشبرازش-هرس-و-اعتبارسنجی-متقابل)
10. [اجرا در RapidMiner](#اجرا-در-rapidminer)
11. [بازتولید نتایج](#بازتولید-نتایج)
12. [محدودیت‌ها و توسعهٔ آینده](#محدودیتها-و-توسعهٔ-آینده)
13. [منابع](#منابع)
14. [مجوز](#مجوز)

---

## نتایج کلیدی

| مدل | Accuracy | Precision | Recall | Specificity | F1 | AUC | PR-AUC |
|---|---|---|---|---|---|---|---|
| **Logistic Regression** ⭐ | **90.1** | 83.3 | 78.3 | **94.3** | 80.7 | **0.96** | **0.913** |
| Random Forest | 89.3 | 82.5 | 75.8 | 94.2 | 79.0 | 0.96 | 0.899 |
| Naive Bayes | 88.5 | 75.1 | **84.6** | 89.9 | 79.6 | 0.95 | 0.873 |
| k-NN (k=5) | 87.6 | 78.6 | 73.0 | 92.9 | 75.7 | 0.91 | 0.808 |
| Decision Tree (pruned) | 87.5 | 75.3 | 78.6 | 90.7 | 76.9 | 0.92 | 0.792 |
| Baseline (هیچ‌کس نمی‌رود) | 73.5 | 0.0 | 0.0 | 100.0 | 0.0 | 0.50 | 0.265 |

**ماتریس آشفتگی و معیارهای خطای احتمالاتی** (روی ۱٬۲۰۰ رکورد آزمون):

| مدل | TP | FP | TN | FN | MSE (Brier) | RMSE | MAE | R² |
|---|---|---|---|---|---|---|---|---|
| **Logistic Regression** | 249 | 50 | 832 | 69 | **0.0641** | **0.2532** | **0.1265** | **0.671** |
| Random Forest | 241 | 51 | 831 | 77 | 0.0710 | 0.2665 | 0.1518 | 0.635 |
| Naive Bayes | 269 | 89 | 793 | 49 | 0.0822 | 0.2866 | 0.1318 | 0.578 |
| k-NN (k=5) | 232 | 63 | 819 | 86 | 0.0930 | 0.3049 | 0.1635 | 0.523 |
| Decision Tree | 250 | 82 | 800 | 68 | 0.0926 | 0.3042 | 0.1701 | 0.525 |

> **نکتهٔ روش‌شناسی:** MSE/RMSE/MAE/R² معیارهای رگرسیونی‌اند و برای طبقه‌بندی دودویی معنی مستقیم
> ندارند؛ آن‌ها را بین **احتمال پیش‌بینی‌شدهٔ ترک** و **برچسب واقعی ۰/۱** محاسبه کردم. در این حالت
> MSE همان **Brier score** است و هرچه کوچک‌تر، احتمال‌های مدل به واقعیت نزدیک‌ترند.

اعداد روی ۳۰٪ دادهٔ آزمون (۱٬۲۰۰ رکورد) و با seed ثابت ۴۲ محاسبه شده‌اند.
همین مدل‌ها در RapidMiner هم اجرا شدند: لجستیک **91.5٪**، k-NN **88.0٪**، درخت **86.6٪**.

![مقایسهٔ مدل‌ها](figures/fig8_model_comparison.png)

---

## 📄 گزارش‌های نهایی (PDF)

دو گزارش کامل، هر دو با اعداد همین مخزن تولید شده‌اند:

| گزارش | صفحه | حجم | مشاهده در گیت‌هاب | دانلود مستقیم |
|---|---|---|---|---|
| **گزارش CRISP-DM (فارسی)** | ۱۵ | ۱٫۵ مگابایت | [نمایش](https://github.com/prhasan/crispdm-gym-churn-prediction/blob/main/reports/CRISP-DM_Gym_Churn_FA.pdf) | [دانلود](https://raw.githubusercontent.com/prhasan/crispdm-gym-churn-prediction/main/reports/CRISP-DM_Gym_Churn_FA.pdf) |
| **گزارش فنی (۱۲ بخشی)** | ۱۰ | ۱٫۰ مگابایت | [نمایش](https://github.com/prhasan/crispdm-gym-churn-prediction/blob/main/reports/Technical_Report_FA.pdf) | [دانلود](https://raw.githubusercontent.com/prhasan/crispdm-gym-churn-prediction/main/reports/Technical_Report_FA.pdf) |

**فهرست گزارش CRISP-DM:** ۱) درک کسب‌وکار · ۲) درک داده · ۳) آماده‌سازی داده ·
۴) مدل‌سازی (شامل بیش‌برازش، اعتبارسنجی متقابل ۱۰ تایی و هرس) · منابع داده و ابزار.
قالب: A4، راست‌به‌چپ، B Nazanin 13، متن justify، شمارهٔ صفحه، ۱۸ تصویر.

**فهرست گزارش فنی:** ۱) معرفی و مسئله · ۲) درک کسب‌وکار · ۳) دیتاست و منبع ·
۴) شناخت داده · ۵) تحلیل آماری و نمودارها · ۶) پیش‌پردازش · ۷) جدول عملگرهای RapidMiner ·
۸) مدل‌سازی · ۹) تنظیم ابرپارامترها · ۱۰) ارزیابی و معیارها · ۱۱) مقایسهٔ مدل‌ها و
کنترل بیش‌برازش · ۱۲) تحلیل نتایج، محدودیت‌ها و نتیجه‌گیری.

**مهم‌ترین اعدادی که در گزارش‌ها تحلیل شده‌اند:**

- نرخ ترک ۲۶٫۵٪؛ بدون مقدار گمشده و بدون رکورد تکراری
- مدل منتخب: **رگرسیون لجستیک** — دقت ۹۰٫۱٪ · AUC ۰٫۹۶ · PR-AUC ۰٫۹۱۳ · Specificity ۹۴٫۳٪
- اعتبارسنجی متقابل ۱۰ تایی: لجستیک **۹۰٫۹٪ ± ۱٫۴** در برابر درخت ۸۷٫۸٪ و k-NN ۸۸٫۱٪
- هرس: درخت بدون هرس (عمق ۱۷، ۲۹۰ برگ) آموزش ۱۰۰٪ / آزمون ۸۵٫۶٪ → با هرس (۱۶ برگ) ۸۹٫۶٪ / ۸۷٫۵٪
- همان نتایج در RapidMiner: لجستیک ۹۱٫۵٪ · k-NN ۸۸٫۰٪ · درخت ۸۶٫۶٪


---

## مسئلهٔ کسب‌وکار (Business Understanding)

| مؤلفه | مقدار |
|---|---|
| مسئله | ریزش اعضا؛ از دست رفتن درآمد تکرارشونده |
| هدف داده‌کاوی | شناسایی اعضای در معرض ترک، پیش از وقوع |
| نوع مسئله | **Classification** (دودویی) — نه Clustering |
| متغیر هدف | `Churn` (۰ = مانده، ۱ = رفته) |
| ویژگی‌های ورودی | ۱۳ ویژگی جمعیتی، قراردادی و رفتاری |
| معیار موفقیت | Accuracy و AUC بالاتر از خط مبنا + کنترل بیش‌برازش |

چون ستون هدف در داده موجود است، مسئله **یادگیری نظارت‌شده** است؛ به همین دلیل از روش‌های بدون نظارت
(k-Means و مشابه آن) استفاده نشده — آن‌ها برای دادهٔ بدون برچسب‌اند و خروجی‌شان پیش‌بینی نیست.

---

## دیتاست

- **نام:** Gym Customers Churn — Features and Churn
- **منبع:** Kaggle — <https://www.kaggle.com/datasets/adrianvinueza/gym-customers-features-and-churn>
- **نویسنده:** Adrian Vinueza
- **حجم:** ۴٬۰۰۰ رکورد × ۱۴ ستون (۳۲۱٬۸۳۳ بایت)
- **SHA-256:** `8b6c2c47f178901fdbc7116d65b593ac392c21514dde4ce7e83e788cbd7bc7b6`
- **مجوز:** **CC BY-NC-SA 4.0** — استفادهٔ غیرتجاری با ذکر منبع و اشتراک‌گذاری مشابه
  (توضیح کامل در [`data/LICENSE-DATA.md`](data/LICENSE-DATA.md))
- **ستون‌ها:** `gender`, `Near_Location`, `Partner`, `Promo_friends`, `Phone`, `Contract_period`,
  `Group_visits`, `Age`, `Avg_additional_charges_total`, `Month_to_end_contract`, `Lifetime`,
  `Avg_class_frequency_total`, `Avg_class_frequency_current_month`, `Churn`

فایل خام در [`data/gym_churn_us.csv`](data/gym_churn_us.csv) بدون تغییر نگهداری می‌شود؛ برای دریافت
دستی از Kaggle از [`data/fetch_data.py`](data/fetch_data.py) استفاده کنید.

---

## ساختار مخزن

```
.
├── data/          دادهٔ خام + مجوز داده + اسکریپت دریافت
├── rapidminer/    فایل واحد .rmp (کل پروژه) + steps/ (نسخه‌های مرحله‌ای آموزشی) + اسکریپت اجرا
├── src/           اسکریپت‌های تحلیل، ساخت شکل‌ها و گزارش‌ها، اجرای دسته‌ای
├── figures/       ۱۶ نمودار و جدول تولیدشده از دادهٔ واقعی
├── reports/       گزارش فارسی CRISP-DM + گزارش فنی PDF + results.json + REPORT.md
├── docs/          متن منبع (narrative) و SCREENSHOTS.md
└── references/    منابع علمی با DOI
```

---

## شناخت داده (Data Understanding)

| شاخص | مقدار |
|---|---|
| تعداد رکورد | ۴٬۰۰۰ |
| تعداد ویژگی | ۱۴ |
| نرخ ترک | **۲۶٫۵٪** |
| مقدار گمشده | ۰ |
| رکورد تکراری | ۰ |
| همبستگی `Contract_period` ↔ `Month_to_end_contract` | ۰٫۹۷ |
| همبستگی دو ستون میانگین حضور | ۰٫۹۵ |

![توزیع Churn](figures/fig2_churn_distribution.png)

![همبستگی](figures/fig6_correlation_matrix.png)

میانگین `Lifetime` در اعضای رفته **۱٫۰ ماه** در برابر **۴٫۷ ماه** در مانده‌ها است (میانگین حضور هفتگی
۱٫۰ در برابر ۲٫۰)، و نرخ ترک در قراردادهای یک‌ماهه **۴۲٫۳٪** در برابر **۲٫۴٪** در قراردادهای
دوازده‌ماهه — یعنی نوع و مدت قرارداد قوی‌ترین نشانهٔ اولیهٔ ترک است.

---

## پیش‌پردازش (Data Preparation)

| اقدام | دلیل |
|---|---|
| تبدیل `Churn` به دودویی و تعیین نقش `label` | تعریف متغیر هدف برای مدل نظارت‌شده |
| حذف `Phone` | شناسهٔ تماس است و قدرت پیش‌بینی ندارد |
| حذف یک عضو از هر جفت همبسته (۰٫۹۷ و ۰٫۹۵) | تکرار اطلاعات؛ ناپایداری مدل خطی |
| حذف رکوردهای تکراری | جلوگیری از وزن‌دهی مضاعف |
| نرمال‌سازی z | لازم برای مدل‌های فاصله‌محور (لجستیک، k-NN، Naive Bayes) |
| تقسیم ۷۰/۳۰ طبقه‌ای (seed 42) | ارزیابی روی داده‌ای که در آموزش دیده نشده |

**جلوگیری از نشت اطلاعات (Data Leakage):** مقیاس‌بندی در اعتبارسنجی متقابل فقط روی fold آموزش
برازش می‌شود — در تحلیل مکمل با `Pipeline` و در RapidMiner با قرار دادن `Normalize` داخل زیرفرایند
آموزش و `create_complete_model = true`.

---

## مدل‌سازی و ابرپارامترها

پنج الگوریتم آموزش دیدند: درخت تصمیم هرس‌شده، رگرسیون لجستیک، k-NN، جنگل تصادفی و Naive Bayes.

| مدل | پارامتر | مقادیر آزموده | مقدار منتخب | دقت CV |
|---|---|---|---|---|
| Decision Tree | `max_depth` | 2، 3، 4، 5، 6، 8، 10 | **4** | 88.1٪ |
| Logistic Regression | `C` | 0.01، 0.1، 1، 10 | **10** | 91.5٪ |
| k-NN | `k` | 3، 5، 7، 9، 11، 15، 21 | **11** | 88.2٪ |

![تنظیم ابرپارامتر](figures/fig15_tuning_curves.png)

---

## ارزیابی و نتایج

- Hold-out: ۳۰٪ داده (۱٬۲۰۰ رکورد) که در آموزش استفاده نشده
- Cross-Validation: **۱۰ تایی، stratified، seed 42**
- معیارها: Confusion Matrix (TP/FP/TN/FN)، Accuracy، Precision، Recall، **Specificity**، F1،
  **AUC**، **PR-AUC**، منحنی **ROC** و منحنی **Precision-Recall**، و همچنین MSE/RMSE/MAE/R²
  روی احتمال‌ها (Brier)

| مدل | Hold-out | CV ۱۰ تایی (میانگین ± انحراف) | AUC (CV) |
|---|---|---|---|
| Decision Tree | 87.5 | 87.8 ± 1.2 | 0.92 |
| **Logistic Regression** | **90.1** | **90.9 ± 1.4** | **0.97** |
| k-NN | 87.6 | 88.1 ± 1.8 | 0.92 |
| Random Forest | 89.3 | 89.9 ± 1.6 | 0.96 |
| Naive Bayes | 88.5 | 88.4 ± 1.9 | 0.95 |

![ROC](figures/fig11_roc_curves.png)
![PR](figures/fig17_precision_recall_curves.png)
![CV](figures/fig13_cv_scores.png)
![Confusion](figures/fig16_confusion_matrices.png)
![Error metrics](figures/fig18_error_metrics.png)

مدل منتخب **رگرسیون لجستیک** است: بیشترین دقت و AUC، کمترین فاصلهٔ آموزش/آزمون و ضرایب قابل تفسیر.
ماتریس آشفتگی آن روی ۱٬۲۰۰ رکورد آزمون: ۸۳۲ درست «مانده»، ۲۴۹ درست «رفته»، ۵۰ خطای مثبت کاذب و
۶۹ خطای منفی کاذب.

---

## کنترل بیش‌برازش، هرس و اعتبارسنجی متقابل

**فاصلهٔ آموزش/آزمون:** درخت ۲٫۱ · لجستیک ۱٫۳ · k-NN **۱۲٫۴** واحد درصد — k-NN با k=5 بیشترین
تمایل به حفظ دادهٔ آموزش را داشت؛ با افزایش k به ۱۱ و استفاده از CV کنترل شد.

**هرس:** درخت بدون هرس تا عمق ۱۷ و ۲۹۰ برگ رشد کرد؛ دقت آموزش ۱۰۰٪ ولی آزمون ۸۵٫۶٪.
با هرس (`max_depth = 4`، `minimal_leaf_size = 2`، `confidence = 0.25`، `no_pruning = false`)
درخت به ۱۶ برگ رسید و دقت آموزش/آزمون ۸۹٫۶/۸۷٫۵ شد.

![هرس](figures/fig14_pruning_path.png)
![فاصله بیش‌برازش](figures/fig12_overfit_gap.png)

---

## اجرا در RapidMiner

نسخهٔ آزموده‌شده: **RapidMiner Studio 9.10.14** (ویندوز).

### یک فایل، همهٔ مراحل

**`rapidminer/CRISP-DM_Gym_Churn_Final.rmp`** تنها فایل لازم است: هر چهار مرحله در یک بوم، با
**۵۴ عملگر و ۱۳ خروجی نتیجه**. چیزی جداگانه لازم نیست.

| بخش داخل همان فایل | عملگرها |
|---|---|
| خواندن و هدف | `Read CSV` → `Numerical to Binominal` → `Set Role` (Churn = label) |
| درک داده | `Aggregate` (آمار) · `Correlation Matrix` · نمونهٔ داده |
| آماده‌سازی | `Remove Duplicates` → `Select Attributes` → `Split Data` 70/30 طبقه‌ای |
| مدل‌سازی (hold-out) | `Decision Tree (pruned, max_depth 4)` · `Normalize`+`Logistic Regression` · `Normalize`+`k-NN` |
| ارزیابی | `Apply Model` + `Performance` (Accuracy، Precision، Recall، Specificity، F1، AUC، TP/FP/TN/FN) |
| نمودار | `Create Lift Chart` (مدل منتخب) |
| اعتبارسنجی | **پنج شاخهٔ `X-Validation`** (۱۰ تایی، stratified، seed 42) برای درخت، لجستیک، k-NN، جنگل تصادفی و Naive Bayes — با `Normalize` داخل fold آموزش و `create_complete_model` |

`rapidminer/steps/` فقط برای آموزش مرحله‌به‌مرحله است (۰۱ تا ۰۴) و برای اجرای پروژه لازم نیست.

**مرحله‌ها:**
1. RapidMiner Studio را باز کنید → `File → Open Process` → فایل `.rmp` را انتخاب کنید.
2. دکمهٔ **Run** (▶) را بزنید؛ نتایج در پنل **Results** ظاهر می‌شوند.
3. برای اجرای خط فرمان:

```bat
rapidminer\run_process.bat "C:\gym\rmp\CRISP-DM_Gym_Churn_Final.rmp"
```

> **مسیر داده:** فایل‌های `.rmp` داده را از `C:/gym/gym_churn_us.csv` می‌خوانند (مسیر ASCII، چون
> مسیرهای فارسی در launcher رپیدماینر خراب می‌شوند). اسکریپت `rapidminer/run_rmp.py` این کپی را
> خودکار می‌سازد؛ یا در عملگر `Read CSV` مقدار `csv_file` را به مسیر خودتان تغییر دهید.

اجرای همهٔ فرایندها به‌صورت دسته‌ای:

```bash
rapidminer/run_rmp.py            # فایل واحد  → 1/1 processes finished successfully
rapidminer/run_rmp.py --steps    # + نسخه‌های مرحله‌ای → 5/5
```

---

## بازتولید نتایج

اسکریپت‌های پوشهٔ `src/` را به همین ترتیب اجرا کنید:

| گام | اسکریپت | خروجی |
|---|---|---|
| ۱ | `src/analysis.py` | `reports/results.json` (همهٔ اعداد) |
| ۲ | `src/make_extra_figures.py` | ۱۸ نمودار در `figures/` |
| ۳ | `src/build_technical_report.py` | گزارش فنی (DOCX) |
| ۴ | `src/build_docx.py` | گزارش CRISP-DM (DOCX) |
| ۵ | `src/render_pdf.py` | هر دو PDF (نیازمند Microsoft Word) |

`src/analysis.py` با seed ثابت ۴۲ اجرا می‌شود و همهٔ اعداد را در `reports/results.json` می‌نویسد؛
اجرای دوباره همان مقادیر را می‌دهد.

---

## محدودیت‌ها و توسعهٔ آینده

- **نبود دلیل ترک:** داده نمی‌گوید عضو چرا رفته (نظرسنجی خروج لازم است).
- **تفاوت ابزارها:** پیاده‌سازی درخت در RapidMiner (gain ratio + هرس) با scikit-learn یکی نیست؛
  اختلاف حدود ۱ واحد درصد طبیعی است و در گزارش فنی توضیح داده شده.
- **توزیع زمانی:** داده یک مقطع زمانی است؛ برای پیش‌بینی واقعی، مدل باید روی داده‌های جدید
  بازآموزی و پایش شود.
- **توسعه‌های پیشنهادی:** کالیبراسیون احتمال، تحلیل هزینه-فایده برای کمپین بازاریابی،
  مدل‌های گرادیان‌بوستینگ، و استقرار مدل به‌صورت سرویس امتیازدهی.

---

## منابع

1. Wirth, R., & Hipp, J. (2000). *CRISP-DM: Towards a Standard Process Model for Data Mining.*
   Proceedings of the 4th International Conference on Practical Application of Knowledge Discovery
   and Data Mining, 29–39.
2. Breiman, L. (2001). *Random Forests.* Machine Learning, 45(1), 5–32.
   DOI: [10.1023/A:1010933404324](https://doi.org/10.1023/A:1010933404324)
3. Quinlan, J. R. (1986). *Induction of Decision Trees.* Machine Learning, 1(1), 81–106.
   DOI: [10.1007/BF00116251](https://doi.org/10.1007/BF00116251)
4. Quinlan, J. R. (1993). *C4.5: Programs for Machine Learning.* Morgan Kaufmann.
   ISBN 1-55860-238-0.
5. Cover, T., & Hart, P. (1967). *Nearest Neighbor Pattern Classification.*
   IEEE Transactions on Information Theory, 13(1), 21–27.
   DOI: [10.1109/TIT.1967.1053964](https://doi.org/10.1109/TIT.1967.1053964)
6. Hosmer, D. W., & Lemeshow, S. (2000). *Applied Logistic Regression* (2nd ed.). Wiley.
   DOI: [10.1002/0471722146](https://doi.org/10.1002/0471722146)
7. Kohavi, R. (1995). *A Study of Cross-Validation and Bootstrap for Accuracy Estimation and Model
   Selection.* IJCAI-95, 1137–1143.
8. Fawcett, T. (2006). *An Introduction to ROC Analysis.* Pattern Recognition Letters, 27(8),
   861–874. DOI: [10.1016/j.patrec.2005.10.010](https://doi.org/10.1016/j.patrec.2005.10.010)
10. RapidMiner Documentation — <https://docs.rapidminer.com/>

---

## مجوز

- **کد** (`src/`, `rapidminer/*.py`, `*.bat`): **MIT** — فایل [LICENSE](LICENSE)
- **داده** (`data/gym_churn_us.csv`): **CC BY-NC-SA 4.0** از Kaggle — [data/LICENSE-DATA.md](data/LICENSE-DATA.md)
- **مستندات و گزارش‌ها**: استفادهٔ آموزشی؛ نقل با ذکر منبع.

دادهٔ این پروژه **غیرتجاری** است؛ استفادهٔ تجاری از دیتاست مجاز نیست.
