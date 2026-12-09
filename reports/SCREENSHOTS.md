# راهنمای اسکرین‌شات‌ها (SCREENSHOTS.md)

> **وضعیت فعلی:** همهی شکل‌ها (۱ تا ۱۰) با ابزار تحلیل ساخته و در فایل Word درج شده‌اند. چون
> RapidMiner روی این سیستم نصب نیست، جای اسکرین‌شات واقعی GUI، «معادل‌های محاسباتی» از داده و
> مدل واقعی قرار گرفته است (جدول داده، جدول آمار، ماتریس همبستگی، جدول مقایسهی مدل‌ها و درخت
> تصمیم واقعی؛ دیاگرام بوم فرایند برای شکل‌های ۷ و ۹). اگر استاد به عکس واقعی RapidMiner
> نیاز دارد، این راهنما را دنبال کن و فایل‌های `screenshots/` را با همین نام‌ها جایگزین کن.

این فایل مشخص می‌کند برای هر جای تصویر در گزارش، کدام فایل را باید بسازی و دقیقاً چه چیزی
در آن دیده شود. شکل‌های ۲، ۴ و ۵ محاسباتی ساخته می‌شوند و نیازی به اسکرین‌شات ندارند؛
بقیه را خودت از داخل RapidMiner (Altair AI Studio) بگیر.

قبل از شروع: هر سه فرایند را یک بار در RapidMiner باز و اجرا کن. اگر هنگام باز شدن یا اجرا
خطایی دیدی (نام عملگر، نام پورت یا مسیر فایل CSV)، پیام خطا را عیناً برایم بفرست تا اصلاح
کنم — این فایل‌ها بدون نصب RapidMiner روی این سیستم نوشته شده‌اند و اجرا نشده‌اند.

مسیر فایل داده در هر سه فرایند:
`D:/مدارک دکتری/پروژه های درسی/کلان داده/data/gym_churn_us.csv`
اگر فایل را جای دیگری گذاشتی، پارامتر `csv_file` عملگر `Read CSV` را به‌روز کن.

---

## شکل ۱ — نمای دادهی خوانده‌شده
- فایل: `screenshots/fig1_read_csv.png`
- فرایند: `rapidminer/01_data_understanding.rmp`
- نما: بعد از اجرا، عملگر `Read CSV` را انتخاب کن؛ تب **Results** و نمای جدول داده را نشان بده.
- باید دیده شود: جدول با ستون‌های داده (gender, Near_Location, …, Churn) و چند ردیف اول،
  و در نوار بالا نام فایل `gym_churn_us.csv` و تعداد ردیف/ستون.

## شکل ۳ — آمار توصیفی
- فایل: `screenshots/fig3_statistics.png`
- فرایند: `rapidminer/01_data_understanding.rmp`
- نما: عملگر `Statistics` را انتخاب کن؛ تب **Results** و نمای **Statistics** (Statistics Overview).
- باید دیده شود: جدول آمار توصیفی همهی ستون‌ها (Type, Missing, Min, Max, Average, Deviation) — یا
  نمودار میله‌ای خودکار Statistics اگر همین کافی است.

## شکل ۶ — ماتریس همبستگی
- فایل: `screenshots/fig6_correlation_matrix.png`
- فرایند: `rapidminer/01_data_understanding.rmp`
- نما: عملگر `Correlation Matrix` را انتخاب کن؛ تب **Results** و نمای ماتریس همبستگی.
- باید دیده شود: ماتریس رنگی ضریب همبستگی با مقادیر روی خانه‌ها؛ به‌ویژه همبستگی بالای
  `Contract_period`↔`Month_to_end_contract` و `Avg_class_frequency_total`↔`Avg_class_frequency_current_month`.

## شکل ۷ — فرایند آماده‌سازی
- فایل: `screenshots/fig7_preparation_process.png`
- فرایند: `rapidminer/02_preparation.rmp`
- نما: نمای **Design** (بوم فرایند) قبل از اجرا.
- باید دیده شود: زنجیرهی Read CSV → Set Role → Numerical to Binominal → Remove Duplicates →
  Select Attributes → Normalize → Split Data.

## شکل ۸ — مقایسهی مدل‌های پیش‌بینی
- فایل: `screenshots/fig8_model_comparison.png`
- فرایند: `rapidminer/03_modeling.rmp`
- نما: بعد از اجرا، هر سه عملگر `Performance` را انتخاب کن؛ تب **Results** و نمای **Performance Vector**.
- باید دیده شود: دقت، دقت‌مثبت، فراخوانی، F1 و AUC برای سه مدل (Decision Tree، Logistic Regression،
  k-NN) و جدول مقایسهی آن‌ها. (این مسئله پیش‌بینی نظارت‌شده است؛ هیچ شاخهی خوشه‌بندی وجود ندارد.)

## شکل ۹ — فرایند مدل‌سازی
- فایل: `screenshots/fig9_modeling_process.png`
- فرایند: `rapidminer/03_modeling.rmp`
- نما: نمای **Design** (بوم فرایند) کامل.
- باید دیده شود: Split Data → سه شاخه: Decision Tree → Apply Model → Performance؛
  Normalize → Logistic Regression → Apply Model → Performance؛ Normalize → k-NN → Apply Model → Performance.

## شکل ۱۰ — درخت تصمیم
- فایل: `screenshots/fig10_decision_tree.png`
- فرایند: `rapidminer/03_modeling.rmp`
- نما: بعد از اجرا، عملگر `Decision Tree` را انتخاب کن؛ تب **Results** و نمای **Graph** (درخت).
- باید دیده شود: درخت تصمیم با گره‌ها، شرط هر شاخه و توزیع دو کلاس در برگ‌ها.

---

## جای تصویرهای محاسباتی (خودکار، بدون اسکرین‌شات)
- شکل ۲ → `figures/fig2_churn_distribution.png`
- شکل ۴ → `figures/fig4_boxplots.png`
- شکل ۵ → `figures/fig5_churn_rates.png`
- پشتیبان شکل ۶ → `figures/fig6b_correlation_heatmap.png`

بعد از اینکه همهی اسکرین‌شات‌ها را در پوشهی `screenshots/` گذاشتی، بگو «اسکرین‌شات‌ها آماده‌اند»
تا مرحلهی ساخت فایل Word (گام ۵) را شروع کنم.
