# گزارش اصلاح خطای Build Railway — SENTINEL v8.14.1

## خطای مشاهده‌شده
Railway در مرحله زیر متوقف می‌شد:

```text
Can't list 'bot_runtime'
Can't list 'core'
Can't list 'modules'
Can't list 'services'
Can't list 'repositories'
Can't list 'handlers'
Can't list 'jobs'
Can't list 'ui'
Can't list 'scripts'
ImportError: cannot import name 'ensure_runtime' from 'restore_runtime'
```

## علت ریشه‌ای
سه ایراد هم‌زمان وجود داشت:

1. `main.py` تابع `ensure_runtime` را از `restore_runtime.py` Import می‌کرد، اما این تابع در فایل Restore تعریف نشده بود.
2. فایل `.dockerignore` بسته fallback یعنی `sentinel_runtime.zip` را از Build Context حذف می‌کرد.
3. Docker قبل از تلاش برای بازیابی Runtime، `compileall` را روی پوشه‌هایی اجرا می‌کرد که در Build Context ناقص وجود نداشتند.

در نتیجه اگر Railway فقط فایل‌های Bootstrap سطح ریشه را دریافت می‌کرد، هیچ راهی برای بازیابی پوشه‌های اصلی پروژه وجود نداشت.

## اصلاحات انجام‌شده

- تابع Idempotent و امن `ensure_runtime()` اضافه شد.
- Runtime Bundle قبل از Restore از نظر SHA-256، خرابی ZIP و کامل‌بودن فایل‌های ضروری بررسی می‌شود.
- Path Traversal و Symlink همچنان مسدود هستند.
- فایل موجود روی Source Checkout هرگز با فایل Bundle جایگزین نمی‌شود.
- `sentinel_runtime.zip` و Checksum آن دیگر از Docker Build Context حذف نمی‌شوند.
- Docker قبل از `compileall` این فرمان را اجرا می‌کند:

```bash
python restore_runtime.py --ensure
```

- خطای شمارش تست در `assemble_candidate_proof.py` برای نسخه‌های جدید Pytest اصلاح شد.
- اجرای Quality Checkها در Process Group مستقل قرار گرفت تا به‌دلیل Child Process یا Pipe باز معلق نماند.
- نسخه پروژه به `8.14.1` ارتقا یافت.

## تست‌های انجام‌شده

### تست کامل پروژه

- تست اجراشده: 258
- پاس: 253
- Skip وابسته به Runtime واقعی Telegram: 5
- Fail: صفر

### تست اختصاصی Restore

5 تست جدید:

1. بازیابی کامل Source Tree مفقود
2. Idempotency و عدم Overwrite فایل موجود
3. رد Checksum اشتباه
4. رد Runtime Bundle ناقص
5. رد Path Traversal

نتیجه: 5/5 پاس

### شبیه‌سازی دقیق Build Context ناقص Railway

فقط این فایل‌های سطح ریشه در یک پوشه خالی قرار داده شدند:

- `restore_runtime.py`
- `sentinel_runtime.zip`
- `main.py`
- `bot.py`
- `config.py`
- `requirements.txt`
- `VERSION`

سپس `python restore_runtime.py --ensure` اجرا شد.

نتیجه:

- 318 فایل بازیابی شد.
- تمام پوشه‌های `bot_runtime`, `core`, `modules`, `services`, `repositories`, `handlers`, `jobs`, `ui`, `scripts`, `webapp` ایجاد شدند.
- اجرای دوم Restore هیچ فایلی را دوباره کپی نکرد.

### Release Gate روی خود ZIP خروجی

```text
RELEASE GATE OK: SENTINEL 8.14.1
```

### سایر کنترل‌ها

- Compile کامل Python: پاس
- Security Scan: پاس
- Circular Import: پاس
- Dependency Boundary: پاس
- Offline Staging Contract: پاس
- Load Smoke: 24/24
- Mini App Asset Build: پاس
- Mini App JavaScript Syntax: پاس

## محدودیت باقی‌مانده
Docker Engine واقعی در محیط ساخت این فایل در دسترس نبود؛ بنابراین Build واقعی Image باید روی Railway انجام شود. با این حال همان وضعیت ناقص Source Tree که در Log دیده شد به‌صورت محلی بازسازی و با موفقیت رفع شد.
