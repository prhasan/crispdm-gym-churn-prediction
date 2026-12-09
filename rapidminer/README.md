# rapidminer/

**یک فایل، همهٔ مراحل:** `CRISP-DM_Gym_Churn_Final.rmp` — با **۵۴ عملگر و ۱۳ خروجی نتیجه**،
برای **RapidMiner Studio 9.10.14**. اجرای واقعی آن تست شده است (`Process finished successfully`).

| بخش داخل همان فایل | عملگرها | خروجی |
|---|---|---|
| خواندن و هدف | `Read CSV` → `Numerical to Binominal` → `Set Role` | داده با نقش label |
| درک داده | `Aggregate` · `Correlation Matrix` | جدول آمار · ماتریس همبستگی |
| آماده‌سازی | `Remove Duplicates` → `Select Attributes` → `Split Data` 70/30 | مجموعه آموزش/آزمون |
| مدل‌ها | `Decision Tree (pruned)` · `Normalize`+`Logistic Regression` · `Normalize`+`k-NN` | سه مدل hold-out |
| ارزیابی | `Apply Model` + `Performance` (Accuracy، Precision، Recall، Specificity، F1، AUC، TP/FP/TN/FN) | Performance Vector |
| نمودار | `Create Lift Chart` | Lift Chart |
| اعتبارسنجی | پنج شاخهٔ `X-Validation` (۱۰ تایی، stratified، seed 42) برای درخت، لجستیک، k-NN، جنگل تصادفی، Naive Bayes | دقت هر مدل |

`steps/` نسخه‌های مرحله‌به‌مرحله (۰۱ تا ۰۴) برای توضیح سر کلاس است و برای اجرای پروژه لازم نیست.

## اجرا

**رابط گرافیکی:** `File → Open Process…` → `CRISP-DM_Gym_Churn_Final.rmp` → دکمهٔ Run (▶) →
پنل Results (۱۳ نتیجه).

**خط فرمان:**
```bat
run_process.bat "C:\gym\rmp\CRISP-DM_Gym_Churn_Final.rmp"
```

**با اسکریپت (داده را هم خودکار کپی می‌کند):**
```bash
python rapidminer/run_rmp.py            # فقط فایل واحد  → 1/1 OK
python rapidminer/run_rmp.py --steps    # + نسخه‌های مرحله‌ای → 5/5 OK
```

## نکات مهم

- **مسیر داده:** `csv_file = C:/gym/gym_churn_us.csv`. launcher رپیدماینر در ویندوز مسیرهای
  غیر-ASCII را خراب می‌کند، بنابراین `run_rmp.py` داده را خودکار به `C:\gym` کپی می‌کند.
- **هرس:** در همهٔ شاخه‌ها صریح تنظیم شده: `maximal_depth = 4`، `minimal_leaf_size = 2`،
  `minimal_gain = 0.1`، `confidence = 0.25`، `no_pruning = false`.
- **جلوگیری از نشت داده:** در شاخه‌های `X-Validation`، عملگر `Normalize` **داخل** زیرفرایند
  آموزش هر fold است و `create_complete_model = true`؛ پس fold آزمون با پارامترهای همان fold
  مقیاس می‌شود.
- **نمودار:** در ۹.۱۰ تنها `Create Lift Chart` عملگر نمودارساز است؛ بقیهٔ نمودارها در پنل Results
  روی خروجی‌ها ساخته می‌شوند (PNG آماده در `figures/`).
- عملگر `Statistics` در ۹.۱۰ حذف شده؛ جای آن `Aggregate` استفاده شده است.
