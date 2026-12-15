# راهنمای صفر تا صد Kotlib Data

این راهنما برای توسعه‌دهنده Kotlib نوشته شده و فرض می‌کند پروژه بدون لاگین، با Compose Multiplatform، Ktor Client و Room است. فایل‌های این بسته قابل اجرا هستند و فقط نمونه توضیحی نیستند. مسیرها نسبت به ریشه `kotlib-data` هستند.

## ۱. جایگزین کردن فایل‌ها

از پروژه فعلی بکاپ بگیر. ZIP را باز کن و محتوای پوشه `kotlib-data` را در ریشه ریپازیتوری فعلی کپی کن (پوشه را دوباره داخل خودش نگذار). پوشه `.github` مخفی است؛ مطمئن شو کپی شده است. پوشه `.git` فعلی خودت را حفظ کن. `assets` باید هم‌سطح `libraries` باشد. `docs/.nojekyll` فایل کاملاً خالی است.

## ۲. فایل‌های اصلی ریشه

| فایل | چه چیزی داخلش قرار می‌گیرد؟ | چه زمانی تغییر کند؟ |
|---|---|---|
| README.md | معرفی عمومی انگلیسی، نشان‌ها، Quick Start، لینک‌ها، API و انتشار | تغییر ویژگی‌ها و روش اجرا |
| API.md | قرارداد دقیق برای مصرف‌کننده KMP: انواع فیلد، Sync، Gradle، Room | تغییر قرارداد API |
| GUIDE.fa.md | همین راهنمای توسعه فارسی | تغییر فرایند توسعه |
| ROADMAP.md | فازهای داده، اپ، محتوا و انتشار با چک‌لیست | هر Sprint |
| CONTRIBUTING.md | قوانین PR و صحت اطلاعات، ترجمه، منابع و لایسنس | تغییر فرایند مشارکت |
| CHANGELOG.md | تغییرات قابل مشاهده در هر انتشار | هنگام انتشار |
| LICENSE | متن کامل MIT با نام پیشنهادی Kotlib contributors | پیش از انتشار تصمیم نهایی بگیر |
| .gitignore | فایل‌های کش Python، محیط مجازی، فایل‌های محیطی، گزارش و خروجی تولیدی | هنگام افزودن ابزار |
| requirements.txt | وابستگی Python برای JSON Schema | به‌روزرسانی بررسی‌شده |

## ۳. محتوای اولیه

هر فایل در `content/libraries` یک منبع کامل و مستقل است. فایل‌های Ktor، Coil، Koin و Room از قبل پر شده‌اند. نسخه‌ها تاریخی و ثابت‌اند و به معنی جدیدترین نسخه موجود نیستند. مثال‌های Kotlin هنوز کامپایل نشده‌اند و `testedVersion: null` دارند. لوگوهای حروفی، تصویر نمونه Coil و Mock Response کد Ktor نمایش آزمایشی‌اند. هیچ آمار یا تاریخ ساختگی ثبت نشده است.

### فیلدهای مشترک چهار فایل

| فیلد | نوع | کاربرد |
|---|---|---|
| id | String | شناسه ثابت و نام فایل بدون json |
| name / publisher | String | نام و ناشر کارت |
| iconUrl | String? | مسیر نسبی عکس داخل content/assets؛ null برای fallback |
| summary | LocalizedText | توضیح کوتاه کارت در دو زبان |
| categoryIds | List<String> | شناسه دسته‌های موجود در categories.json |
| tags / searchKeywords | List<String> | سرچ فارسی و انگلیسی |
| platforms | List<String> | پلتفرم‌های کتابخانه (نه الزاماً هر Artifact) |
| license | String | شناسه مجوز مثل Apache-2.0 |
| repositoryUrl | String | مخزن رسمی upstream |
| metadataRepository | String? | owner/repo برای دریافت Stars؛ null برای عدم دریافت |
| latestStableVersion | String? | آخرین نسخه پایدار ثبت‌شده در کاتالوگ، نه لزوماً آخرین upstream |
| stars | Long? | شمار واقعی Stars؛ null یعنی نامشخص |
| isOfficial / isDeprecated | Boolean | وضعیت ناشر رسمی / منسوخ بودن |
| updatedAt | String? | زمان انتشار نسخه ثبت‌شده اگر معلوم باشد |
| metadataUpdatedAt | String? | زمان دریافت آخرین آمار |
| overview | Object | headline, description, features |
| links | Object | GitHub, docs, website, releases |
| installation | Object | روش نصب، مخزن، پلاگین، Artifact، مراحل تنظیم |
| versions | List<Object> | نسخه‌های ثبت‌شده، وضعیت انتشار، تاریخ، لینک |
| examples | List<Object> | نمونه کد و Artifactهای لازم |
| previews | List<Object> | تصویر، پاسخ شبیه‌سازی یا دموی از قبل پیاده‌شده |
| alternatives | List<Object> | گزینه مشابه؛ لینک یا شناسه اختیاری داخلی |

### داخل `ktor.json`

نمونه موتورهای شبکه، client-core و تفاوت commonMain، androidMain، jvmMain، iosMain و jsMain. برای Wasm و هر تارگت دیگر مستندات موتور را بررسی کن. نمونه GET و پاسخ ساختگی دارد. برای افزودن نسخه، اول `versions` را تکمیل کن و بعد `availableVersions` هر Artifact را فقط در صورت انتشار واقعی تغییر بده.

### داخل `coil.json`

`coil-compose` و `coil-network-ktor3` به عنوان دو Artifact جدا. برای تصویر شبکه، موتور Ktor سازگار نیز لازم است. تصویر `content/assets/previews/coil.png` یک کارت نمایشی ساخته‌شده برای Kotlib است و اسکرین‌شات رسمی نیست. برای Coil 3.2.0 محدودیت JVM bytecode را در `configurationSteps` ببین.

### داخل `koin.json`

`koin-core` و `koin-compose`، مثال تعریف ماژول DI و لینک راهنما. برای افزودن ViewModel بعداً Artifact جداگانه اضافه کن و پلتفرم و نسخه‌اش را بررسی کن.

### داخل `room.json`

`room-runtime` از Google Maven با `implementation`، و `room-compiler` با `configuration: ksp`. نسخه پلاگین Room مشخص است ولی نسخه KSP به toolchain کاربر بستگی دارد و null است. نصب Room نیازمند SQLite driver و تنظیم schema هم هست. این نمونه راهنمای نصب است، نه یک Recipe کامل. Room 2.x در این ورودی فقط Android/iOS/JVM دارد؛ پشتیبانی Web اپ را جداگانه تصمیم بگیر.

### داخل `categories.json`

آرایه دسته‌بندی‌ها. برای هر دسته `id` ثابت، `name.en` و `name.fa`، `icon` (کلید کامپوننت آیکون)، `order` تعریف شده. دسته جدید را ابتدا اینجا اضافه کن، بعد در `categoryIds` یک کتابخانه استفاده کن.

### داخل `discover.json`

`sections` آرایه ترتیب نمایش و `collections` آرایه مجموعه‌های عمومی است. بخش Spotlight می‌تواند با `action.type: open_collection` به یک شناسه Collection برود. Staff pick فقط یک شناسه دارد. Library list ترتیب دستی دارد. Recently updated فقط `limit` دارد و اپ نسخه‌هایی که تاریخ معلوم دارند را مرتب می‌کند. اگر همه null بودند، این بخش را پنهان کن. مجموعه شخصی کاربر در Room است و اینجا نمی‌آید. Community favorites در این نمونه انتخاب سردبیری است و از رفتار کاربران جمع‌آوری نشده.

### داخل `content/assets/logos` و `previews`

PNG/WebP/JPG/GIF مجاز است؛ با نام ساده بدون فاصله. عکس‌های اصلی فقط اینجا باشند. اسکریپت موقع انتشار نام فایل را با هش محتوا تغییر می‌دهد تا کش خراب نشود. در JSON منبع نام ساده را بده؛ در اپ URL تولیدشده را از پاسخ API بخوان. تصاویر رسمی کتابخانه‌ها را فقط در صورت داشتن مجوز جایگزین کن.

## ۴. Schemaها

JSON Schema مثل قرارداد بین ریپازیتوری و Kotlin است. اگر رشته به جای آرایه یا فیلد اشتباه ثبت شود، Build متوقف می‌شود. تمام فایل‌ها Draft 2020-12 هستند.

| فایل | داده‌ای که اعتبارسنجی می‌کند |
|---|---|
| library.schema.json | فایل کامل ورودی هر کتابخانه (card + details + metadataRepository) |
| catalog.schema.json | خلاصه‌های خروجی و دسته‌بندی‌ها |
| categories.schema.json | آرایه دسته‌بندی‌های ورودی |
| detail.schema.json | جزئیات خروجی هر کتابخانه و revision |
| discover.schema.json | بخش‌ها و Collectionهای ورودی صفحه اول |
| discover-output.schema.json | Discover منتشرشده به همراه schemaVersion و dataVersion |
| manifest.schema.json | فایل نسخه، زمان، تعداد و مسیرهای API |

Schema نوع و ساختار را بررسی می‌کند. `validate.py` علاوه بر آن، ارتباط بین فایل‌ها (مثلاً شناسه دسته، شناسه Artifact، نسخه‌های موجود، Actionها و فایل تصویر) را بررسی می‌کند. هیچ‌کدام به تنهایی تضمین نمی‌کنند یک Artifact در همه Targetها کامپایل شود.

## ۵. اسکریپت‌ها

### `scripts/validate.py`

از ریشه اجرا کن: `python scripts/validate.py`. تمام ورودی‌ها را بررسی می‌کند؛ `--output` خروجی ساخته‌شده را نیز کنترل می‌کند. اگر خطا وجود داشته باشد خروجی غیرصفر می‌دهد تا CI متوقف شود.

### `scripts/build_catalog.py`

`python scripts/build_catalog.py` بدون اینترنت قابل اجراست. همه ورودی‌ها را می‌خواند، خلاصه‌ها را از جزئیات جدا می‌کند، `detailRevision` برای هر کتابخانه و `dataVersion` برای کل کاتالوگ می‌سازد، تصاویر را با نام مبتنی بر هش کپی می‌کند، خروجی را ابتدا در پوشه موقت اعتبارسنجی و بعد جایگزین می‌کند. هیچ فایل ورودی را تغییر نمی‌دهد.

### `scripts/update_metadata.py`

اختیاری برای اجرای محلی؛ در Workflow انتشار خودکار اجرا می‌شود. اطلاعات واقعی Star و latest GitHub release را از مخزن‌های مشخص‌شده می‌خواند. در اجرای محلی فایل‌های ورودی را با آمار جدید به‌روزرسانی می‌کند؛ در CI فقط نسخه موقت روی runner تغییر می‌کند و چیزی به Git commit نمی‌شود. گزارش نسخه‌های جدید `metadata-report.json` است. این گزارش Artifact نصب‌پذیر را تأیید نمی‌کند و عمداً نسخه جدید را خودکار وارد `versions` نمی‌کند. اگر متادیتا دریافت نشود، خطا در گزارش ثبت می‌شود و انتشار معتبر ادامه می‌یابد. آمار مخازن کلی برای Room، DataStore و Compose Navigation استفاده نمی‌شود. برای مخزن‌های زیاد نیاز به مدیریت rate limit، retry، caching و بررسی Maven داری.

```bash
python scripts/update_metadata.py --report metadata-report.json
python scripts/build_catalog.py
```

برای این دستور بدون توکن هم می‌توان از GitHub API استفاده کرد، ولی محدودیت دارد. توکن را فقط از محیط بگیر؛ آن را داخل JSON یا اپ قرار نده. Actions از توکن داخلی خود استفاده می‌کند.

## ۶. خروجی‌هایی که دستی نمی‌نویسی

| فایل | خروجی |
|---|---|
| docs/.nojekyll | فایل خالی |
| docs/index.html | صفحه عمومی API با ظاهر تیره Kotlib و لینک فایل‌ها |
| docs/api/v1/manifest.json | schemaVersion، dataVersion، updatedAt، libraryCount، files، languages |
| docs/api/v1/catalog.json | دسته‌ها و کارت‌های خلاصه هر کتابخانه |
| docs/api/v1/discover.json | بخش‌های صفحه اصلی و Collectionهای عمومی |
| docs/api/v1/libraries/ktor.json | جزئیات Ktor |
| docs/api/v1/libraries/coil.json | جزئیات Coil |
| docs/api/v1/libraries/koin.json | جزئیات Koin |
| docs/api/v1/libraries/room.json | جزئیات Room |
| docs/api/v1/assets/... | تصاویر با نام هش‌دار |

این خروجی‌ها در ZIP نمونه موجودند، اما در Git ignore می‌شوند چون هنگام Deploy دوباره ساخته می‌شوند. اگر قبلاً خروجی را track کرده‌ای، پس از بکاپ با `git rm -r --cached docs/api/v1` آن را از Git خارج کن (این دستور فایل‌های دیسک را حذف نمی‌کند). اگر هنوز track نشده، این دستور را اجرا نکن.

**تغییر مهم نسبت به معماری قبلی:** به جای `dataVersion: 42` و revision عددی، در این پیاده‌سازی `String` هش SHA-256 استفاده شده است. در DTO و Room همه revisionها String باشند. `schemaVersion` هنوز Int است. شماره نسخه را دستی افزایش نمی‌دهی.

## ۷. اجرای محلی (VS Code)

ترمینال را در ریشه باز کن. Python 3.11 یا جدیدتر نصب باشد. اگر ویندوز داری و `python` کار نمی‌کند، `py` را امتحان کن.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python scripts/validate.py
python scripts/build_catalog.py
python scripts/validate.py --output
python -m unittest discover -s tests -v
```

اگر PowerShell اجازه activate نداد، لازم نیست policy سیستم را تغییر دهی؛ مستقیماً از مسیر `.\.venv\Scripts\python.exe` به جای python استفاده کن. در macOS/Linux/Git Bash از `source .venv/bin/activate` استفاده کن.

خروجی مورد انتظار در بسته اولیه: Validated 4 source libraries، Built 4 libraries، Validated 4 published libraries و 10 تست موفق. وقتی کتابخانه اضافه کردی تعداد تغییر می‌کند. برای API آزمایشی:

```bash
python -m http.server 8000 --directory docs
```

در مرورگر `http://localhost:8000/` و `http://localhost:8000/api/v1/catalog.json` را باز کن. برای Android Emulator آدرس معمول میزبان `http://10.0.2.2:8000/` است و HTTP محلی ممکن است نیاز به تنظیم debug شبکه داشته باشد. در محیط انتشار از HTTPS استفاده کن. روی دستگاه واقعی `localhost` خود دستگاه است، نه کامپیوتر.

## ۸. انتشار واقعی GitHub

اگر هنوز ریپازیتوری ایجاد نکردی، یک Public repository به نام kotlib-data بساز؛ برای پروژه محلی موجود آن را بدون README اولیه بساز. اگر Git قبلاً init شده است، دوباره init لازم نیست. `USERNAME` نام اکانت خودت است.

```bash
git init
git add .
git commit -m "feat: bootstrap Kotlib data API"
git branch -M main
git remote add origin https://github.com/USERNAME/kotlib-data.git
git push -u origin main
```

اگر origin از قبل وجود دارد، `git remote -v` را بررسی کن و فقط در صورت نیاز `git remote set-url origin ...` بزن؛ اگر remote تاریخچه دارد، ابتدا تغییراتش را امن ادغام کن و force push نزن.

در GitHub به Settings > Pages > Build and deployment > Source برو و GitHub Actions را انتخاب کن. به Actions > Deploy Kotlib API > Run workflow برو و main را انتخاب کن. پس از موفقیت workflow، لینک واقعی environment را بردار. نمونه URL:

`https://USERNAME.github.io/kotlib-data/api/v1/manifest.json`

### Workflowها چه می‌کنند؟

- `validate.yml`: روی PR، push و دستی؛ dependency Python، schema، build و تست. هیچ دسترسی نوشتنی ندارد.
- `deploy.yml`: روی push به main، اجرای دستی یا فراخوانی از Workflow دیگر؛ validate/test، دریافت Metadata، build، upload گزارش، upload Pages artifact، deploy به environment github-pages. مجوز pages:write و id-token:write دارد. هیچ فایل تولیدشده‌ای را commit نمی‌کند.
- `update.yml`: هر حدود شش ساعت و به صورت دستی، همان deploy.yml را به عنوان reusable workflow اجرا می‌کند. cron UTC است و اجرای دقیق تضمین نشده؛ در repo عمومی بدون فعالیت ممکن است schedule غیرفعال شود. اجرای آن نیاز به PAT ندارد.

اگر GitHub Actions یا Pages غیرفعال است، ابتدا Settings repository یا سیاست سازمان را بررسی کن. هیچ‌کدام از Workflowها در حساب واقعی تو اجرا نشده‌اند؛ بعد از Push باید خودت نتیجه را بررسی کنی.

## ۹. افزودن اولین کتابخانه جدید (بعد از چهار نمونه)

مثلاً می‌خواهی SQLDelight را اضافه کنی. فایل `content/libraries/room.json` را به `sqldelight.json` کپی کن و همه فیلدهای مربوط به Room را با اطلاعات رسمی SQLDelight جایگزین کن؛ فقط عوض کردن اسم کافی نیست. دسته storage موجود است. Plugin، Artifactها، Source Set، نسخه‌ها، منابع، مثال، لوگو، alternatives را تصحیح کن. اگر لوگو نداری iconUrl=null. سپس اگر می‌خواهی روی Discover نمایش داده شود، ID را در `content/discover.json` اضافه کن.

```bash
python scripts/validate.py
python scripts/build_catalog.py
python scripts/validate.py --output
python -m unittest discover -s tests -v
git add content
git commit -m "feat: add SQLDelight library"
git push
```

دقت کن که برای PRهای عمومی بهتر است branch جدا ایجاد کنی و همه منابع رسمی را در توضیح PR قرار بدهی.

## ۱۰. اتصال به KMP

در اپ `BASE_URL` با `/` تمام شود؛ مسیرهای نسبی از JSON را به همان Base URL اضافه کن. `Ktor HttpClient` با ContentNegotiation/json، `expectSuccess=true` و timeout مناسب. `ManifestDto` نمونه در API.md هست. اول Room نمایش داده شود، بعد Manifest بررسی شود، در صورت اختلاف نسخه Catalog/Discover دریافت و در یک transaction ذخیره شوند. جزئیات هر کتابخانه را با detailPath و detailRevision بررسی کن. اطلاعات Saved/Collections/Settings شخصی‌اند و اصلاً به GitHub فرستاده نمی‌شوند. تم و زبان در Settings تک‌ردیفی Room ذخیره می‌شوند، رنگ و فونت در Compose Theme.

برای زبان فارسی از resource locale و RTL استفاده کن، ولی کد و Maven coordinates LTR بمانند. `fa` خالی/ناموجود را با en جایگزین کن. برای ساخت کد Gradle، ابتدا configuration را بررسی کن. برای KSP تولید کد مجزا لازم است. فایل API.md جزئیات بیشتری دارد.

## ۱۱. قبل از Release

- تست همه URLهای واقعی (200، JSON معتبر و HTTPS).
- اجرای Gradle نمونه برای هر Target و بررسی Maven، Google Maven و سازگاری Kotlin/KSP.
- به‌روزرسانی تاریخ و آمار واقعی؛ هیچ مقدار نامعلوم را حدس نزن.
- تست آفلاین، cache stale، JSON خراب، اختلاف revision و حذف کتابخانه.
- بررسی مجوز دارایی‌ها، متن فارسی، کنتراست و accessibility.
- بررسی Roadmap و تغییر وضعیت Taskها. هیچ نسخه‌ای را بدون بررسی مستقیم Artifact به عنوان latest معرفی نکن.

## بررسی نسخه برنامه

در content/app.json نسخه واقعی برنامه، عدد صعودی appVersionCode و لینک HTTPS دانلود را ثبت کن. تا زمان تنظیم نسخه هر سه null هستند. برنامه هنگام شروع manifest را دریافت و کد نسخه را مستقل از dataVersion مقایسه می‌کند. لوگو اختیاری است و اگر موجود نباشد iconUrl در خروجی null خواهد بود.
