# rapidminer/

پنج فرایند آمادهٔ اجرا برای **RapidMiner Studio 9.10.14**. همه با اجرای واقعی تست شده‌اند.

| فایل | مرحله | خروجی‌ها |
|---|---|---|
| `01_data_understanding.rmp` | خواندن، `Set Role` (Churn = label)، `Aggregate`، `Correlation Matrix` | داده، جدول آمار، ماتریس همبستگی |
| `02_preparation.rmp` | `Remove Duplicates`، `Select Attributes`، `Normalize`، `Split Data` | مجموعه آموزش و آزمون |
| `03_modeling.rmp` | درخت (هرس‌شده)، لجستیک، k-NN + `Apply Model` + `Performance` | مدل‌ها و معیارها |
| `04_cross_validation.rmp` | پنج شاخهٔ `X-Validation` (۱۰ تایی، stratified) | دقت میانگین هر مدل |
| `CRISP-DM_Gym_Churn_Final.rmp` | **همهٔ موارد بالا در یک بوم** + `Create Lift Chart` + شاخهٔ CV | ۹ نتیجه (۸ جدول/مدل + Lift Chart) |

## اجرا

**رابط گرافیکی:** `File → Open Process…` → فایل `.rmp` → دکمهٔ Run (▶) → پنل Results.

**خط فرمان:**
```bat
run_process.bat "C:\gym\rmp\CRISP-DM_Gym_Churn_Final.rmp"
```

**همه با هم (Python):**
```bash
python run_rmp.py
# CRISP-DM_Gym_Churn_Final.rmp   OK
# 04_cross_validation.rmp        OK
# 01_data_understanding.rmp      OK
# 02_preparation.rmp             OK
# 03_modeling.rmp                OK
# 5/5 processes finished successfully
```

## نکات مهم

- **مسیر داده:** `csv_file = C:/gym/gym_churn_us.csv`. مسیرهای فارسی در launcher رپیدماینرِ ویندوز
  خراب می‌شوند، بنابراین داده در یک مسیر ASCII کپی می‌شود. `run_rmp.py` این کار را خودکار انجام می‌دهد.
- **هرس درخت:** در همهٔ فایل‌ها صریح تنظیم شده است: `maximal_depth = 4`، `minimal_leaf_size = 2`،
  `minimal_gain = 0.1`، `confidence = 0.25`، `no_pruning = false`.
- **جلوگیری از نشت داده:** در `04_cross_validation.rmp` عملگر `Normalize` **داخل** زیرفرایند آموزش
  هر fold قرار دارد و `create_complete_model = true` است، پس fold آزمون با پارامترهای همان fold
  مقیاس می‌شود.
- **نمودار:** در نسخهٔ ۹.۱۰ فقط `Create Lift Chart` عملگر نمودارساز است؛ بقیهٔ نمودارها در پنل
  Results روی خروجی‌ها ساخته می‌شوند (و نسخهٔ PNG آماده در `figures/` موجود است).
- عملگر `Statistics` در ۹.۱۰ حذف شده است؛ جای آن از `Aggregate` استفاده شده.
