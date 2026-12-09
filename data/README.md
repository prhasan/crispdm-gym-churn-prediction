# data/

| فایل | توضیح |
|---|---|
| `gym_churn_us.csv` | دادهٔ خام و بدون تغییر (۴٬۰۰۰ × ۱۴) |
| `LICENSE-DATA.md` | مجوز داده (CC BY-NC-SA 4.0) و متن ذکر منبع |
| `fetch_data.py` | دریافت دوبارهٔ داده از Kaggle یا بررسی صحت SHA-256 |

## بررسی صحت فایل

```bash
python data/fetch_data.py            # فقط SHA-256 را چک می‌کند
python data/fetch_data.py --download # دریافت دوباره از Kaggle (نیازمند kaggle.json)
```

مقدار مورد انتظار:

```
8b6c2c47f178901fdbc7116d65b593ac392c21514dde4ce7e83e788cbd7bc7b6
```

## نکتهٔ مسیر برای RapidMiner

فایل‌های `.rmp` داده را از `C:/gym/gym_churn_us.csv` می‌خوانند، چون launcher رپیدماینر در ویندوز
مسیرهای شامل حروف فارسی/یونیکد را خراب می‌کند. برای اجرا یکی از این دو کار را بکنید:

1. `python rapidminer/run_rmp.py` را اجرا کنید (خودش فایل را به `C:\gym` کپی می‌کند)، یا
2. فایل را دستی به `C:\gym\gym_churn_us.csv` کپی کنید، یا
3. در عملگر `Read CSV` پارامتر `csv_file` را به مسیر خودتان تغییر دهید.
