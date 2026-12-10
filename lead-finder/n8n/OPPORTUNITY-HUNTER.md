# 🎯 DOP Opportunity Hunter (n8n)

اولین موتور استراتژی DOP: هر روز **پروژه‌ها و درخواست‌هایی که همین الان منتشر شده‌اند** را پیدا می‌کند، به هر کدام امتیاز می‌دهد و یک **Anschreiben آلمانی** آماده می‌کند.

چون فقط به درخواست‌های منتشرشده جواب می‌دهیم، با §7 UWG مشکلی ندارد (cold email نیست).

دو workflow دارد:

| فایل | کارش | منابع |
|---|---|---|
| `dop-opportunity-hunter-daily.json` | هر روز ساعت ۷:۱۳ (وقت برلین) یک گزارش ایمیلی می‌فرستد | **TED** (مناقصه‌های اتحادیهٔ اروپا در آلمان، API رسمی و رایگان) و **Vergabeplattform Berlin** (فید RSS رسمی). هر فید RSS دیگری را هم می‌شود اضافه کرد. |
| `dop-opportunity-hunter-alerts.json` | هر ایمیل هشداری که از پلتفرم‌ها می‌رسد را فوراً بررسی می‌کند. اگر امتیازش بالا بود، با متن آماده خبرتان می‌کند. | freelancermap، freelance.de، Kleinanzeigen، Malt، Upwork و هر سایتی که «ایمیل هشدار پروژه» دارد |

## امتیازدهی (همان مدل استراتژی)

| معیار | امتیاز |
|---|---|
| نیاز واقعی (Website، Relaunch، n8n، KI، CRM/API، Portal، White-Label و…) | تا ۳۰ |
| بودجه (ارزش مناقصه یا نرخ ساعتی ذکرشده) | تا ۲۰ |
| تطابق با DOP (وب، اتوماسیون، صنایع املاک/هتل/هندورک/گاسترونومی/آژانس، برلین) | تا ۲۰ |
| مجاز بودن تماس (درخواست منتشرشده) | ۱۵ |
| زمان (مهلت ۵ تا ۳۰ روز، یا «ab sofort» و «dringend») | تا ۱۵ |
| کار نامرتبط (SAP، ERP، سخت‌افزار، Gebäudeautomation، ساختمان و…) | ۲۵− |

فقط موردهایی با امتیاز **۴۰ یا بیشتر** در گزارش می‌آیند. این عدد در تنظیمات قابل تغییر است.

## راه‌اندازی

### ۱) Workflow روزانه
1. در n8n: **Import from File** و فایل `dop-opportunity-hunter-daily.json`
2. نود **Settings** را باز کنید و این‌ها را پر کنید:
   - `website`
   - `sender`
   - `phone`
   - `reportTo`
   - `reference`: یک جمله دربارهٔ تجربهٔ DOP که در همهٔ Anschreibenها می‌آید
3. نود **Email report** را باز کنید و یک credential از نوع SMTP بسازید (Gmail + App Password، مثل قبل).
4. **Test workflow** را بزنید و بعد workflow را **Active** کنید.
5. (اختیاری) **CRM در Google Sheets:** نود خاکستری **Save to Google Sheets** را فعال کنید، لینک شیت را بدهید و یک تب به اسم `Chancen` بسازید.

### ۲) Workflow هشدارهای پلتفرم

ترفند اصلی این است: این سایت‌ها فید رسمی ندارند و اسکرپ کردنشان خلاف قوانینشان است. ولی همه‌شان **ایمیل هشدار رایگان** دارند. n8n همان ایمیل‌ها را می‌خواند.

1. در هر پلتفرم یک «Suchagent» یا «Projekt-Alert» با کلمات کلیدی بسازید:
   `Webentwicklung, Website erstellen, Relaunch, n8n, Automatisierung, KI, CRM, API, Subunternehmer`
   - **freelancermap:** حساب رایگان Basis (۱۰ پیشنهاد در ماه رایگان)
   - **freelance.de / Malt:** هشدار پروژه
   - **Kleinanzeigen:** جستجوی «Website erstellen» در دستهٔ Dienstleistungen و ذخیرهٔ جستجو با نوتیفیکیشن
2. در Gmail یک **فیلتر** بسازید: ایمیل‌های این سایت‌ها به لیبل `DOP-Alerts` بروند.
3. فایل `dop-opportunity-hunter-alerts.json` را ایمپورت کنید.
4. در نود **New alert e-mail (IMAP)** یک credential از نوع IMAP بسازید:
   - Host: `imap.gmail.com`
   - Port: `993`
   - SSL: روشن
   - User/Password: همان Gmail و App Password
5. در نود **Score alert + proposal** همان تنظیمات بالای کد را پر کنید.
6. نود **Email me the hot lead** را به همان SMTP وصل کنید و workflow را **Active** کنید.

## نکته‌ها
- **تکراری‌ها:** آگهی‌هایی که یک بار دیده شده‌اند تا ۶۰ روز دوباره نمی‌آیند. این حافظه فقط در حالت Active ذخیره می‌شود.
- **مناقصه‌های دولتی:** پیشنهاد را فقط از طریق خود پلتفرم مناقصه بفرستید. شرایط Eignung و Referenzen را در مدارک چک کنید. خیلی از مناقصه‌های TED برای DOP بزرگ‌اند؛ امتیاز Budget و Fit کمک می‌کند بهترین‌ها بالا بیایند.
- **ایمیل‌های هشدار با چند پروژه:** بعضی ایمیل‌ها چند پروژه را با هم دارند. workflow کل ایمیل را یک فرصت حساب می‌کند و لینک‌های داخلش را لیست می‌کند.
- **اضافه کردن منبع:** هر پلتفرم مناقصه یا سایتی که RSS دارد را در `feeds` داخل نود Settings اضافه کنید.
