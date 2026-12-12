# MBS — Model-Based Simulation of a Rotary Blood Pump

هدف این مخزن بازسازی **ساده، مرتب و سریع، اما از نظر علمی قابل دفاع** مقالهٔ:

> Bakouri et al. (2022), *In Silico Evaluation of a Physiological Controller for a Rotary Blood Pump Based on a Sensorless Estimator*, Applied Sciences 12(22), 11537.  
> DOI: https://doi.org/10.3390/app122211537

## اصل پروژه

هدف، بازسازی زنجیرهٔ کامل مقاله است؛ نه صرفاً اجرای یک مدل گردش خون یا تولید تست‌های PASS:

1. مدل قلبی‌عروقی (CVS)
2. مدل دینامیکی موتور و پمپ
3. تخمین‌گر sensorless جریان (ARX / state estimator / Kalman)
4. کنترل‌کنندهٔ Fuzzy-PI
5. اتصال حلقه‌بسته و بازسازی سناریوهای Healthy، HF/Rest و HF/Exercise
6. مقایسهٔ کمی و کیفی با شکل‌ها و جدول‌های مقاله

## اصول توسعه

- کد ماژولار، ساده و قابل فهم؛ بدون پیچیدگی غیرضروری.
- حفظ منشأ هر پارامتر و هر داده؛ هیچ عدد یا رابطهٔ مفقودی بدون مدرک حدس زده نمی‌شود.
- تست نرم‌افزاری از اعتبار فیزیولوژیک و تطابق مقاله جدا گزارش می‌شود.
- هر تغییر باید اجرا، تست و مستند شود.
- Notebook نهایی باید مستقل و قابل اجرا در Kaggle باشد.
- شاخهٔ کاری اصلی طبق تصمیم پروژه: `main`.

## وضعیت فعلی

مبنای علمی/فنی موجود: Snapshot قابل انتقال **MBS V1.0.21**.  
گزارش جزئی وضعیت و شکاف‌ها: [PROJECT_STATUS.md](PROJECT_STATUS.md).

> مخزن در آغاز کار خالی بود. این Commit نخست، چارچوب مستندات و قرارداد توسعه را ایجاد می‌کند؛ انتقال کامل Snapshot V1.0.21 و بازآرایی ماژول‌ها در گام بعدی انجام می‌شود.

## اجرای نسخهٔ پایه

پس از انتقال Core نسخهٔ 1.0.21:

```bash
python -m pip install -r requirements.txt
python run_package_checks.py
```

## مقاله

- [متن کامل مقاله](https://www.mdpi.com/2076-3417/12/22/11537)
- [DOI](https://doi.org/10.3390/app122211537)
