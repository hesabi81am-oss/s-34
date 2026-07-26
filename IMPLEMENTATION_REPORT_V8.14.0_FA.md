# گزارش پیاده‌سازی SENTINEL v8.14.0

## 1. ردیاب قیمت و دقت بازار
- تمام قیمت‌ها باید عدد متناهی و بزرگ‌تر از صفر باشند.
- قیمت صفر، منفی، NaN و Infinity Fail-Closed می‌شود.
- نمادها قبل از Provider Lookup نرمال می‌شوند.
- Aliasهای صرافی و بروکر مانند `BINANCE:BTC/USDT`، `XAUUSD.pro` و `EURUSDm` به نماد Canonical تبدیل می‌شوند.
- برای بازارهای دارای چند Provider، Median Consensus محاسبه و Outlier حذف می‌شود.
- Bid/Ask، Provider Count، Dispersion، Confidence، Stale و Delayed در خروجی ثبت می‌شوند.
- هنگام خرابی همه Providerها، فقط Last-Known-Good با برچسب Stale/Delayed بازگردانده می‌شود.
- خرابی یک نماد، کل صفحه بازار را از کار نمی‌اندازد.

## 2. واچ‌لیست
- داده Legacy و Normalized با کلید نماد Canonical ادغام می‌شوند.
- Symbol تکراری حذف می‌شود.
- Quote هر آیتم واچ‌لیست در Backend ضمیمه می‌شود.
- Frontend ابتدا `watchlist.quote` را مصرف می‌کند و فقط در نبود آن به Quote عمومی صفحه رجوع می‌کند.
- محدودیت تعداد، حذف، پاک‌سازی، روشن/خاموش‌کردن Alert و Symbol نامعتبر تست شدند.

## 3. ژورنال
- چرخه Add/Delete/Result/Partial Close/CSV Import تست شد.
- آمار Win/Loss، Win Rate، Net PnL، Average R، Fees و نوع دلیل ورود تست شد.
- Repository نرمال‌شده و مسیر Legacy سازگار بررسی شدند.
- خروجی PDF با Rate Limit و Header امن تست شد.
- ارتباط ژورنال با Signal ID و Market Category بررسی شد.

## 4. سیگنال و سطح دسترسی
- Market Category از یک Classifier مشترک استفاده می‌کند.
- Visibility، Destination و Access Tier یکسان‌سازی شدند.
- سیگنال Private برای کاربر عادی مخفی و برای VIP/Admin قابل‌مشاهده است.
- Dedupe، Cursor Pagination، Live Quote و Choice کاربر تست شدند.
- حذف Signal اکنون Outcome و Revision وابسته را قبل از Signal حذف می‌کند.

## 5. امنیت مینی‌اپ
- امضای Session، Expiry، Tamper Detection و Key Rotation تست شد.
- Secret ضعیف یا Secret مشترک با BOT_TOKEN رد می‌شود.
- CSRF و Same-Origin روی Mutationها اجباری است.
- Idempotency Key اجباری، Conflict، Replay، In-Progress، Complete و Abort تست شد.
- Runtime Read-Only و Mini App Kill Switch تست شدند.
- Path Traversal و Double URL Decode تست شدند.
- Security Headerها و Cache Policy تست شدند.
- API قدیمی `/api/dashboard` و `/api/action` با 410 پاسخ می‌دهد.

## 6. فایل و رسید
- Receipt Upload از نظر Size، Quota، Retention، Metadata Leakage و Orphan Cleanup تست شد.
- Support Attachment از نظر مالکیت، Permission، Gone/Not Found و Content-Disposition امن تست شد.
- پاسخ کاربر مسیر ذخیره‌سازی خصوصی را افشا نمی‌کند.

## 7. ارتباط Frontend و Backend
- تمام Actionهای Literal در JavaScript باید در Action Registry ثبت شده باشند.
- تمام APIهای Literal Frontend باید Route متناظر FastAPI داشته باشند.
- مسیرهای Market، Market Quote، Journal، PDF، Watchlist و Order به‌صورت Contract Test بررسی شدند.
- Bundle Hash، index.html، Service Worker و Manifest باید به Asset یکسان اشاره کنند.

## 8. خط انتشار
- Coverage Worker که در بعضی محیط‌ها بعد از پایان تست Hang می‌کرد اصلاح شد.
- Coverage در Worker ایزوله و In-Process اجرا و Artifact اتمیک تولید می‌شود.
- Docker Quality آستانه صفر ندارد و باید 13٪ کل و 75٪ سطح حیاتی را پاس کند.
- Source Fingerprint، Quality Proof، Runtime Checksum و Release Manifest دوباره تولید می‌شوند.
