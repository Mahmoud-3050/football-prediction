# الاختبار الرجعي الموسّع (Backtest) لمهارة بطاقة التوقع `v3.2` على 100 مباراة حديثة (`50 PL + 50 PD`)

- **تاريخ الاختبار:** 2026-11-28
- **المرجع:** [`football_match_prediction_card_v3.md`](file:///Users/mahmoud/Desktop/Projects/Football-Predictor/code/football_match_prediction_card_v3.md) (النسخة المحدّثة `v3.2`)
- **البيانات:** آخر 50 مباراة منتهية في الدوري الإنجليزي (`bot-score-model-pl-v6`, `PHI=1.06`) + آخر 50 مباراة منتهية في الدوري الإسباني (`bot-score-model-pd-v5`, `PHI=1.00` مع أسعار إغلاق رسمية من `match_odds` في [`data/football.db`](file:///Users/mahmoud/Desktop/Projects/Football-Predictor/code/data/football.db))، للفترة `2026-10-17` إلى `2026-11-23`.
- **انضباط منع التسرب (`Zero Lookahead`):** احتُسب الترتيب التاريخي لكل مباراة نقطياً (`Point-in-Time Standings`) قبل صافرة البداية دون لمس `standings_rows`، وجُلب البحث الخارجي (80 مباراة جديدة عبر 6 وكلاء `Hydrogen / Flash` + 20 مباراة موثقة من الاختبار الأولي) من مصادر ما قبل الانطلاق فقط.
- **تنويه منهجي:** جميع المخرجات والبطاقات هي تقديرات إحصائية احتمالية وليست نصائح مراهنة.

---

## 1. الملخص التنفيذي والمقارنة العادلة (`Apples-to-Apples Calibration`)

### الإجمالي المشترك (PL + PD) (`n = 100`, Block B Reproduced: `100/100`)

| السوق / المقياس | الموديل الخام (`Raw`) | بطاقة **`v3.2`** | السوق (`Market Odds`) | الفارق (`v3.2 - Raw`) |
| :--- | :---: | :---: | :---: | :---: |
| **Match Outcome (`1X2`)** | `52/100 (52.0%)` | `53/100 (53.0%)` | `56/100 (56.0%)` | `+1.0pp` |
| **Exact Score (`Top-1`)** | `9/100 (9.0%)` | `11/100 (11.0%)` | — | `+2.0pp` |
| **Top-3 Exact Score** | — | `34/100 (34.0%)` | — | — |
| **Half-Time Winner (`HT`)** | `42/100 (42.0%)` | `46/100 (46.0%)` | — | `+4.0pp` |
| **Total Goals (Card `A2A`)** *(نفس قاعدة Step 5 للطرفين)* | `72/100 (72.0%)` | `73/100 (73.0%)` | — | `+1.0pp` |
| **Binary `O/U 2.5` (`>=50%`)** | `53/100 (53.0%)` | `54/100 (54.0%)` | — | `+1.0pp` |
| **`DC Hedge` الإجمالي (`<45%` أو `contested`)** | — | `36/51 (70.6%)` *(منها `<45%`: `24/32 (75.0%)`, `contested`: `14/21 (66.7%)`)* | — | — |
| **`1X2` Log-Loss** *(أقل = أفضل)* | `0.9881` | **`0.9724`** | `0.9416` | **`-0.0157`** |
| **`1X2` Brier Score** *(أقل = أفضل)* | `0.5890` | **`0.5783`** | `0.5563` | **`-0.0108`** |
| **Binary `O/U 2.5` Log-Loss** *(أقل = أفضل)* | `0.7040` | `0.7039` | — | `-0.0001` |

- **الدلالة الإحصائية (`Paired Bootstrap 95% CI`, 2000 عينة):** فارق `v3.2 - Raw` في `1X2 Log-Loss` = **`-0.0157`** `[-0.0275, -0.0040]` (`دال إحصائياً p < 0.05`؛ تحسنت `53` مباراة، تساوت `11`، تراجعت `36`).
- **فارق السوق (`v3.2 - Market 1X2 LL`):** `+0.0308` `[-0.0075, +0.0689]`؛ فارق `O/U 2.5 LL` (`v3.2 - Raw`) = `-0.0001` `[-0.0071, +0.0066]`.

### الدوري الإنجليزي (`PL`, `pl-v6`) (`n = 50`, Block B Reproduced: `50/50`)

| السوق / المقياس | الموديل الخام (`Raw`) | بطاقة **`v3.2`** | السوق (`Market Odds`) | الفارق (`v3.2 - Raw`) |
| :--- | :---: | :---: | :---: | :---: |
| **Match Outcome (`1X2`)** | `23/50 (46.0%)` | `24/50 (48.0%)` | `27/50 (54.0%)` | `+2.0pp` |
| **Exact Score (`Top-1`)** | `5/50 (10.0%)` | `5/50 (10.0%)` | — | `+0.0pp` |
| **Top-3 Exact Score** | — | `18/50 (36.0%)` | — | — |
| **Half-Time Winner (`HT`)** | `19/50 (38.0%)` | `23/50 (46.0%)` | — | `+8.0pp` |
| **Total Goals (Card `A2A`)** *(نفس قاعدة Step 5 للطرفين)* | `36/50 (72.0%)` | `34/50 (68.0%)` | — | `-4.0pp` |
| **Binary `O/U 2.5` (`>=50%`)** | `24/50 (48.0%)` | `26/50 (52.0%)` | — | `+4.0pp` |
| **`DC Hedge` الإجمالي (`<45%` أو `contested`)** | — | `16/27 (59.3%)` *(منها `<45%`: `12/18 (66.7%)`, `contested`: `4/9 (44.4%)`)* | — | — |
| **`1X2` Log-Loss** *(أقل = أفضل)* | `1.0277` | **`1.0076`** | `0.9917` | **`-0.0201`** |
| **`1X2` Brier Score** *(أقل = أفضل)* | `0.6183` | **`0.6042`** | `0.5914` | **`-0.0141`** |
| **Binary `O/U 2.5` Log-Loss** *(أقل = أفضل)* | `0.7023` | `0.7001` | — | `-0.0022` |

- **الدلالة الإحصائية (`Paired Bootstrap 95% CI`, 2000 عينة):** فارق `v3.2 - Raw` في `1X2 Log-Loss` = **`-0.0201`** `[-0.0376, -0.0017]` (`دال إحصائياً p < 0.05`؛ تحسنت `25` مباراة، تساوت `6`، تراجعت `19`).
- **فارق السوق (`v3.2 - Market 1X2 LL`):** `+0.0159` `[-0.0300, +0.0628]`؛ فارق `O/U 2.5 LL` (`v3.2 - Raw`) = `-0.0022` `[-0.0124, +0.0078]`.

### الدوري الإسباني (`PD`, `pd-v5`) (`n = 50`, Block B Reproduced: `50/50`)

| السوق / المقياس | الموديل الخام (`Raw`) | بطاقة **`v3.2`** | السوق (`Market Odds`) | الفارق (`v3.2 - Raw`) |
| :--- | :---: | :---: | :---: | :---: |
| **Match Outcome (`1X2`)** | `29/50 (58.0%)` | `29/50 (58.0%)` | `29/50 (58.0%)` | `+0.0pp` |
| **Exact Score (`Top-1`)** | `4/50 (8.0%)` | `6/50 (12.0%)` | — | `+4.0pp` |
| **Top-3 Exact Score** | — | `16/50 (32.0%)` | — | — |
| **Half-Time Winner (`HT`)** | `23/50 (46.0%)` | `23/50 (46.0%)` | — | `+0.0pp` |
| **Total Goals (Card `A2A`)** *(نفس قاعدة Step 5 للطرفين)* | `36/50 (72.0%)` | `39/50 (78.0%)` | — | `+6.0pp` |
| **Binary `O/U 2.5` (`>=50%`)** | `29/50 (58.0%)` | `28/50 (56.0%)` | — | `-2.0pp` |
| **`DC Hedge` الإجمالي (`<45%` أو `contested`)** | — | `20/24 (83.3%)` *(منها `<45%`: `12/14 (85.7%)`, `contested`: `10/12 (83.3%)`)* | — | — |
| **`1X2` Log-Loss** *(أقل = أفضل)* | `0.9485` | **`0.9372`** | `0.8915` | **`-0.0113`** |
| **`1X2` Brier Score** *(أقل = أفضل)* | `0.5598` | **`0.5523`** | `0.5213` | **`-0.0074`** |
| **Binary `O/U 2.5` Log-Loss** *(أقل = أفضل)* | `0.7058` | `0.7078` | — | `+0.0021` |

- **الدلالة الإحصائية (`Paired Bootstrap 95% CI`, 2000 عينة):** فارق `v3.2 - Raw` في `1X2 Log-Loss` = **`-0.0113`** `[-0.0257, +0.0043]` (`يعبر الصفر — غير حاسم منفرداً`؛ تحسنت `28` مباراة، تساوت `5`، تراجعت `17`).
- **فارق السوق (`v3.2 - Market 1X2 LL`):** `+0.0457` `[-0.0151, +0.1019]`؛ فارق `O/U 2.5 LL` (`v3.2 - Raw`) = `+0.0021` `[-0.0085, +0.0118]`.

---

## 2. تدقيق آليات `v3.2` ومقارنة `v3.0` المرجعية (`Mechanism & Counterfactual Audit`)

### أ) أداء بوابة القرار (`1X2 Balanced Gate Status`, `n = 100`)

| حالة البوابة (`Status`) | العدد (`n`) | دقة `1X2` الخام | دقة `1X2` في `v3.2` | نجاح `DC Hedge` | صافي `Σ ΔLL` | متوسط `ΔLL` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `model pick` | `43` | `30/43 (69.8%)` | `30/43 (69.8%)` | `4` (لـ `<45%`) | `-1.2178` | `-0.0283` |
| `contested (kept model)` | `21` | `9/21 (42.9%)` | `9/21 (42.9%)` | **`14/21 (66.7%)`** | `-0.2042` | `-0.0097` |
| `contested-draw` | `14` | `5/14 (35.7%)` | `4/14 (28.6%)` | `9` (لـ `<45%`) | `+0.0927` | `+0.0066` |
| `model pick (gate untested)` | `14` | `7/14 (50.0%)` | `7/14 (50.0%)` | `2` (لـ `<45%`) | `-0.0990` | `-0.0071` |
| `contested-flip (market+news)` | `5` | `0/5 (0.0%)` | `2/5 (40.0%)` | `5/5 (100.0%)` | `-0.1506` | `-0.0301` |
| `flipped (3/3)` | `2` | `1/2 (50.0%)` | `1/2 (50.0%)` | `1` (لـ `<45%`) | `+0.0676` | `+0.0338` |
| `contested-challenger` | `1` | `0/1 (0.0%)` | `0/1 (0.0%)` | `1/1 (100.0%)` | `-0.0559` | `-0.0559` |

### ب) مقارنة `v3.2` مقابل المحاكاة العكسية لـ `v3.0` وتشخيص الترقيات

- **تأثير `Total-Neutral Shift` على `O/U 2.5`:** على عكس اختبار الـ 20 مباراة الذي تراجع فيه `O/U 2.5 Log-Loss` بـ `+0.0089`، استقر هنا عند **`0.7040 -> 0.7039` (`-0.0001`)** مع تحسن مباشر في الدوري الإنجليزي (`0.7023 -> 0.7001`). توزيع خط الأهداف في `v3.2`: `Under 3.5` (`68`)، `Under 2.5` (`18`)، `Over 2.5` (`14`).
- **تأثير تشديد `[2:0 upgrade]` (`1.90/0.85/0.80` مقابل `1.65/0.60/1.05` في `v3.0`):** في `v3.0` تفعلت الترقية `10` مرات وأصابت **`4/10 (40.0%)`** (محققة إجمالي Exact Score `13/100` وHT `49/100`). في `v3.2` الصارمة جدا تفعلت مرة واحدة فقط وأصابت **`1/1 (100.0%)`** (`Villarreal 2:0 Getafe`) بإجمالي Exact Score **`11/100`** وHT **`46/100`** — مما يكشف أن عتبة `1.90/0.85/0.80` صارت أكثر تشدداً من اللازم وفوّتت 3 إصابات `2:0` واضحة (`Brighton`, `Arsenal`, `Bournemouth`).
- **فشل ترقية `[2:1 BTTS upgrade]` (`0/7 (0.0%)`):** تفعلت في `7` مباريات ولم تصب أي نتيجة دقيقة (`Hull 1:1`, `Leeds 1:1`, `Elche 0:2`, `Espanyol 0:0`, `Sevilla 0:0`, `Rayo 0:3`, `Malaga 2:5`)، كما أن 5 منها انتهت `Under 2.5` — وهي أول مرشح للتعديل أو الإلغاء في `v3.3`.
- **توسيع `DC Hedge` في `v3.2`:** حقق تحوط `<45%` نسبة **`24/32 (75.0%)`**، وأضاف التحوط الجديد لحالات `contested (kept model)` نسبة **`14/21 (66.7%)`** بإجمالي **`36/51 (70.6%)`** عبر 51 مباراة محوّطة.
- **`Form-Gap Flag (k/2)`:** تفعل `5` مرات (`Sunderland/Leeds`, `Ipswich/Forest`, `Fulham/Hull`, `Osasuna/Athletic`, `Getafe/Sevilla`)؛ دقة `1X2`: `1/5` مقابل `2/5` خام، بصافي `Σ ΔLL = +0.0666` (متأثراً بمباراة `Getafe 3:1 Sevilla` `+0.1331`).
- **فحص التركز (`Concentration Risk`):** صافي الوفر التراكمي `Σ ΔLL = -1.5672`، وأفضل 5 مباريات تشكل **`38.1%`** فقط من الصافي (`-0.5968`) — أي أن المكسب موزّع صحياً عبر العينة وليس ناتجاً عن شذوذ مباراتين فقط.

### ج) مساهمة المحفزات الـ 10 (`Point Attribution`)

| المحفز (`Trigger Point`) | العدد (`n`) | تحسن / تراجع (`LL`) | صافي `Σ ΔLL` | متوسط `ΔLL` |
| :--- | :---: | :---: | :---: | :---: |
| **Point 1 (غيابات / إصابات)** | `98` | `53✅ / 36❌` | `-1.5672` | **`-0.0160`** |
| **Point 3 (مواجهة أسلوب/تكتيك)** | `2` | `1✅ / 1❌` | `-0.0313` | **`-0.0157`** |
| **Point 5 (إرهاق `<72h` أوروبي)** | `20` | `9✅ / 10❌` | `-0.3182` | **`-0.0159`** |
| **Point 7 (تآكل الشوط الأول)** | `2` | `1✅ / 1❌` | `-0.0477` | **`-0.0239`** |
| **Point 9 (تغيير مدرب/خطة)** | `8` | `5✅ / 3❌` | `-0.2119` | **`-0.0265`** |
| **Point 10 (أزمة نادي / احتجاجات)** | `7` | `6✅ / 1❌` | `-0.2577` | **`-0.0368`** |

---

## 3. الجدول التفصيلي الكامل للمباريات الـ 100 (`50 PL` + `50 PD`)

| # | الدوري | التاريخ | المباراة (`PIT Ranks`) | `xG (H/A)` | `dlh/dla` | السوق (`H/D/A`) | `Trig` | الحالة (`Gate`) | البطاقة (`1X2 [DC] / Sc / HT / Tot`) | الفعلي (`FT / HT`) | نتائج `v3.2` (`1X2/Sc/HT/Tot/DC`) | `LL (Raw→v3.2)` |
| :-: | :---: | :--- | :--- | :---: | :---: | :---: | :---: | :--- | :--- | :--- | :---: | :---: |
| 1 | `PL` | 2026-11-23 | Brentford FC vs Everton FC (`10v7`) | 1.45/0.87 | -0.10/+0.00 | 45%/27%/29% | `1` | `contested (kept model)` | Home [1X] / 1:0 / Draw / Under 2.5 | 4:0 (Home) | ✅/❌/❌/❌/✅ | `0.699→0.755` |
| 2 | `PL` | 2026-11-22 | Liverpool FC vs Manchester United FC (`5v19`) | 1.47/1.09 | +0.10/-0.10 | 54%/23%/23% | `1,9` | `model pick` | Home / 1:0 / Draw / Under 3.5 | 4:0 (Home) | ✅/❌/❌/❌/— | `0.797→0.694` |
| 3 | `PL` | 2026-11-22 | Hull City AFC vs Brighton & Hove Albion FC (`14v2`) | 1.12/1.60 | -0.05/+0.00 | 16%/22%/62% | `1,3` | `model pick` | Away / 0:1 / Draw / Under 3.5 | 2:0 (Draw) | ❌/❌/✅/✅/— | `1.343→1.391` |
| 4 | `PL` | 2026-11-21 | Newcastle United FC vs Arsenal FC (`12v1`) | 1.00/1.52 | +0.00/-0.05 | 17%/23%/60% | `1` | `model pick (gate untested)` | Away / 0:1 / Draw / Under 2.5 | 2:2 (Away) | ❌/❌/❌/❌/— | `1.312→1.293` |
| 5 | `PL` | 2026-11-21 | Coventry City FC vs Crystal Palace FC (`17v20`) | 1.46/1.23 | +0.10/-0.10 | 41%/26%/34% | `1,9` | `model pick` | Home / 1:0 / Draw / Under 3.5 | 3:2 (Draw) | ✅/❌/✅/❌/— | `0.876→0.768` |
| 6 | `PL` | 2026-11-21 | Tottenham Hotspur FC vs Ipswich Town FC (`11v15`) | 1.83/1.30 | +0.10/+0.00 | 63%/21%/16% | `1` | `model pick` | Home / 2:1 / Home / Over 2.5 | 2:0 (Home) | ✅/❌/✅/❌/— | `0.710→0.666` |
| 7 | `PL` | 2026-11-21 | AFC Bournemouth vs Nottingham Forest FC (`7v16`) | 1.62/1.02 | +0.00/+0.00 | 49%/27%/24% | `—` | `model pick (gate untested)` | Home / 1:0 / Draw / Under 3.5 | 2:0 (Home) | ✅/❌/❌/✅/— | `0.685→0.685` |
| 8 | `PL` | 2026-11-21 | Aston Villa FC vs Sunderland AFC (`10v19`) | 1.80/1.03 | +0.00/-0.15 | 53%/25%/22% | `1` | `model pick` | Home / 1:0 / Draw / Under 3.5 | 0:0 (Draw) | ❌/❌/✅/✅/— | `1.421→1.431` |
| 9 | `PL` | 2026-11-21 | Chelsea FC vs Leeds United FC (`5v9`) | 1.70/1.04 | -0.05/+0.05 | 50%/25%/25% | `1` | `contested (kept model)` | Home [1X] / 1:0 / Draw / Under 3.5 | 1:4 (Draw) | ❌/❌/✅/❌/❌ | `1.472→1.391` |
| 10 | `PL` | 2026-11-21 | Manchester City FC vs Fulham FC (`3v15`) | 1.87/0.79 | +0.00/+0.00 | 69%/18%/13% | `—` | `model pick (gate untested)` | Home / 1:0 / Draw / Under 3.5 | 1:1 (Away) | ❌/❌/❌/✅/— | `1.477→1.477` |
| 11 | `PL` | 2026-11-08 | Manchester United FC vs Aston Villa FC (`19v12`) | 1.56/1.32 | -0.10/+0.05 | 44%/25%/31% | `1,10` | `contested-draw` | Draw [1X] / 1:1 / Draw / Under 3.5 | 4:4 (Draw) | ✅/❌/✅/❌/✅ | `1.355→1.338` |
| 12 | `PL` | 2026-11-08 | Brighton & Hove Albion FC vs Brentford FC (`3v7`) | 1.98/0.90 | -0.10/-0.05 | 53%/24%/23% | `1,5` | `contested (kept model)` | Home [1X] / 1:0 / Draw / Under 3.5 | 2:0 (Home) | ✅/❌/❌/✅/✅ | `0.481→0.496` |
| 13 | `PL` | 2026-11-08 | Ipswich Town FC vs AFC Bournemouth (`14v9`) | 1.43/1.67 | -0.05/+0.05 | 25%/27%/47% | `1,5` | `model pick` | Away / 1:2 / Away / Under 3.5 | 1:2 (Away) | ✅/✅/✅/✅/— | `0.848→0.797` |
| 14 | `PL` | 2026-11-08 | Sunderland AFC vs Chelsea FC (`20v4`) | 1.08/1.30 | +0.00/+0.00 | 26%/27%/47% | `1` | `model pick (gate untested)` | Away [X2] / 0:1 / Draw / Under 2.5 | 1:0 (Home) | ❌/❌/❌/✅/❌ | `1.191→1.191` |
| 15 | `PL` | 2026-11-08 | Crystal Palace FC vs Liverpool FC (`19v6`) | 1.17/1.77 | -0.10/+0.10 | 18%/22%/60% | `1` | `model pick` | Away / 1:2 / Away / Under 3.5 | 1:3 (Away) | ✅/❌/✅/❌/— | `0.682→0.595` |
| 16 | `PL` | 2026-11-07 | Nottingham Forest FC vs Manchester City FC (`19v2`) | 0.72/1.49 | -0.05/-0.10 | 17%/24%/59% | `1,5` | `contested (kept model)` | Away [X2] / 0:1 / Draw / Under 2.5 | 3:1 (Home) | ❌/❌/❌/❌/❌ | `1.728→1.731` |
| 17 | `PL` | 2026-11-07 | Arsenal FC vs Hull City AFC (`1v12`) | 2.27/0.59 | -0.15/-0.05 | 84%/11%/5% | `1,5` | `contested (kept model)` | Home [1X] / 2:0 / Home / Under 3.5 | 1:0 (Draw) | ✅/❌/❌/✅/✅ | `0.292→0.310` |
| 18 | `PL` | 2026-11-07 | Fulham FC vs Newcastle United FC (`15v13`) | 1.54/1.11 | +0.10/-0.10 | 46%/26%/28% | `1` | `model pick` | Home / 1:0 / Draw / Under 3.5 | 1:1 (Draw) | ❌/❌/✅/✅/— | `1.328→1.359` |
| 19 | `PL` | 2026-11-07 | Leeds United FC vs Tottenham Hotspur FC (`12v9`) | 1.30/1.03 | +0.05/-0.05 | 37%/27%/36% | `1` | `model pick` | Home [1X] / 1:0 / Draw / Under 2.5 | 1:0 (Draw) | ✅/✅/✅/✅/✅ | `0.865→0.807` |
| 20 | `PL` | 2026-11-06 | Everton FC vs Coventry City FC (`7v16`) | 1.69/0.89 | +0.10/-0.10 | 57%/24%/19% | `1` | `model pick` | Home / 1:0 / Draw / Under 3.5 | 3:1 (Draw) | ✅/❌/✅/❌/— | `0.592→0.508` |
| 21 | `PL` | 2026-11-02 | Newcastle United FC vs Everton FC (`12v14`) | 1.47/1.21 | -0.05/+0.05 | 44%/27%/28% | `1` | `contested-draw` | Draw [1X] / 1:1 / Draw / Under 3.5 | 0:1 (Draw) | ❌/❌/✅/✅/❌ | `1.184→1.115` |
| 22 | `PL` | 2026-11-01 | Liverpool FC vs Arsenal FC (`5v2`) | 1.04/1.23 | +0.00/+0.00 | 32%/28%/40% | `1` | `model pick (gate untested)` | Away [X2] / 0:1 / Draw / Under 2.5 | 0:1 (Away) | ✅/✅/❌/✅/✅ | `0.927→0.927` |
| 23 | `PL` | 2026-10-31 | Aston Villa FC vs Fulham FC (`12v16`) | 1.46/0.92 | +0.05/-0.05 | 48%/26%/26% | `1` | `model pick` | Home / 1:0 / Draw / Under 2.5 | 1:1 (Home) | ❌/❌/❌/✅/— | `1.281→1.300` |
| 24 | `PL` | 2026-10-31 | Tottenham Hotspur FC vs Crystal Palace FC (`14v18`) | 1.48/1.24 | -0.05/+0.05 | 60%/22%/18% | `1` | `contested-draw` | Draw [1X] / 1:1 / Draw / Under 3.5 | 2:0 (Home) | ❌/❌/❌/✅/✅ | `0.868→0.925` |
| 25 | `PL` | 2026-10-31 | Brentford FC vs Nottingham Forest FC (`6v18`) | 1.78/1.18 | +0.05/-0.05 | 47%/25%/28% | `1` | `model pick` | Home / 2:1 / Home / Under 3.5 | 2:0 (Home) | ✅/❌/✅/✅/— | `0.678→0.634` |
| 26 | `PL` | 2026-10-31 | Hull City AFC vs Ipswich Town FC (`10v12`) | 1.66/1.27 | -0.10/+0.10 | 32%/28%/40% | `1` | `contested-flip (market+news)` | Away [X2] / 1:2 / Away / Under 3.5 | 2:2 (Away) | ❌/❌/✅/❌/✅ | `1.379→1.363` |
| 27 | `PL` | 2026-10-31 | Coventry City FC vs Sunderland AFC (`19v20`) | 1.34/1.37 | +0.00/+0.00 | 31%/27%/42% | `1` | `model pick (gate untested)` | Away [X2] / 0:1 / Draw / Under 3.5 | 3:1 (Home) | ❌/❌/❌/❌/❌ | `1.028→1.028` |
| 28 | `PL` | 2026-10-31 | AFC Bournemouth vs Leeds United FC (`13v7`) | 1.41/0.93 | +0.05/-0.05 | 46%/27%/27% | `1` | `model pick` | Home / 1:0 / Draw / Under 2.5 | 2:0 (Home) | ✅/❌/❌/✅/— | `0.749→0.696` |
| 29 | `PL` | 2026-10-31 | Manchester City FC vs Brighton & Hove Albion FC (`1v3`) | 2.01/1.25 | +0.10/-0.10 | 56%/23%/21% | `1` | `model pick` | Home / 2:1 / Home / Over 2.5 | 0:1 (Away) | ❌/❌/❌/❌/— | `1.464→1.622` |
| 30 | `PL` | 2026-10-31 | Chelsea FC vs Manchester United FC (`5v16`) | 1.64/1.52 | +0.10/-0.10 | 43%/26%/31% | `1` | `model pick` | Home [1X] / 2:1 / Home / Under 3.5 | 2:0 (Draw) | ✅/❌/❌/✅/✅ | `0.911→0.808` |
| 31 | `PL` | 2026-10-25 | Sunderland AFC vs Leeds United FC (`20v9`) | 1.22/1.10 | -0.28/+0.05 | 35%/30%/34% | `1,5+FG` | `contested-challenger` | Away [X2] / 0:1 / Draw / Under 2.5 | 0:0 (Draw) | ❌/❌/✅/✅/✅ | `1.226→1.170` |
| 32 | `PL` | 2026-10-25 | Hull City AFC vs Brentford FC (`11v7`) | 1.35/1.45 | -0.05/+0.05 | 19%/24%/57% | `1` | `model pick` | Away [X2] / 1:2 [1:2 BTTS upgrade] / Away / Under 3.5 | 1:1 (Home) | ❌/❌/❌/✅/✅ | `1.334→1.338` |
| 33 | `PL` | 2026-10-25 | Manchester United FC vs AFC Bournemouth (`15v17`) | 2.30/1.42 | -0.10/+0.10 | 40%/27%/33% | `1` | `contested (kept model)` | Home [1X] / 2:1 / Home / Over 2.5 | 0:3 (Away) | ❌/❌/❌/✅/❌ | `1.477→1.340` |
| 34 | `PL` | 2026-10-25 | Crystal Palace FC vs Newcastle United FC (`16v14`) | 1.51/1.29 | -0.10/+0.05 | 36%/27%/36% | `1,5` | `contested-draw` | Draw [1X] / 1:1 / Draw / Under 3.5 | 0:2 (Draw) | ❌/❌/✅/✅/❌ | `1.138→1.045` |
| 35 | `PL` | 2026-10-25 | Liverpool FC vs Brighton & Hove Albion FC (`5v3`) | 1.36/1.56 | +0.05/-0.05 | 46%/25%/29% | `1` | `contested-flip (market+news)` | Home [1X] / 2:1 / Home / Under 3.5 | 2:0 (Home) | ✅/❌/✅/✅/✅ | `1.112→1.050` |
| 36 | `PL` | 2026-10-24 | Chelsea FC vs Tottenham Hotspur FC (`4v18`) | 1.78/1.26 | +0.05/-0.05 | 51%/25%/24% | `1` | `model pick` | Home / 2:1 / Home / Under 3.5 | 0:2 (Draw) | ❌/❌/❌/✅/— | `1.315→1.388` |
| 37 | `PL` | 2026-10-24 | Coventry City FC vs Fulham FC (`18v19`) | 1.31/1.23 | -0.05/+0.05 | 31%/28%/41% | `1` | `flipped (3/3)` | Away [X2] / 0:1 / Draw / Under 3.5 | 0:1 (Draw) | ✅/✅/✅/✅/✅ | `1.073→1.007` |
| 38 | `PL` | 2026-10-24 | Arsenal FC vs Everton FC (`2v9`) | 1.75/0.77 | -0.10/-0.05 | 68%/20%/12% | `1,5` | `contested (kept model)` | Home [1X] / 1:0 / Draw / Under 2.5 | 2:0 (Home) | ✅/❌/❌/✅/✅ | `0.511→0.529` |
| 39 | `PL` | 2026-10-24 | Aston Villa FC vs Manchester City FC (`12v1`) | 1.11/1.83 | +0.05/-0.05 | 21%/22%/58% | `1` | `contested (kept model)` | Away [X2] / 1:2 / Away / Under 3.5 | 2:1 (Home) | ❌/❌/❌/✅/❌ | `1.482→1.403` |
| 40 | `PL` | 2026-10-23 | Ipswich Town FC vs Nottingham Forest FC (`10v19`) | 1.40/1.68 | +0.10/-0.05 | 40%/29%/31% | `1+FG` | `contested-flip (market+news)` | Home [1X] / 2:1 / Home / Under 3.5 | 1:1 (Draw) | ❌/❌/❌/✅/✅ | `1.396→1.397` |
| 41 | `PL` | 2026-10-19 | Tottenham Hotspur FC vs Coventry City FC (`20v16`) | 1.44/1.12 | -0.10/+0.10 | 61%/21%/18% | `1` | `contested-draw` | Draw [1X] / 1:1 / Draw / Under 3.5 | 3:1 (Home) | ❌/❌/❌/❌/✅ | `0.830→0.947` |
| 42 | `PL` | 2026-10-18 | Nottingham Forest FC vs Arsenal FC (`18v3`) | 0.77/1.33 | -0.05/+0.05 | 15%/24%/61% | `1` | `model pick` | Away / 0:1 / Draw / Under 2.5 | 0:1 (Draw) | ✅/✅/✅/✅/— | `0.711→0.657` |
| 43 | `PL` | 2026-10-18 | Brighton & Hove Albion FC vs Crystal Palace FC (`3v13`) | 1.75/0.97 | +0.10/-0.15 | 66%/20%/14% | `1,5` | `model pick` | Home / 1:0 / Draw / Under 3.5 | 5:0 (Home) | ✅/❌/❌/❌/— | `0.595→0.492` |
| 44 | `PL` | 2026-10-18 | Leeds United FC vs Manchester United FC (`8v14`) | 1.55/1.24 | +0.05/-0.05 | 38%/28%/34% | `1` | `model pick` | Home / 2:1 [2:1 BTTS upgrade] / Home / Under 3.5 | 1:1 (Away) | ❌/❌/❌/✅/— | `1.344→1.354` |
| 45 | `PL` | 2026-10-18 | AFC Bournemouth vs Sunderland AFC (`19v18`) | 1.61/1.15 | +0.05/-0.10 | 48%/28%/23% | `1,5` | `model pick` | Home / 1:0 / Draw / Under 3.5 | 2:0 (Home) | ✅/❌/❌/✅/— | `0.747→0.675` |
| 46 | `PL` | 2026-10-17 | Newcastle United FC vs Aston Villa FC (`11v17`) | 1.89/1.51 | -0.10/+0.10 | 42%/26%/32% | `1` | `contested-draw` | Draw [1X] / 1:1 / Draw / Under 3.5 | 0:1 (Away) | ❌/❌/❌/✅/❌ | `1.180→1.061` |
| 47 | `PL` | 2026-10-17 | Brentford FC vs Liverpool FC (`5v9`) | 1.77/1.26 | +0.05/-0.05 | 36%/26%/37% | `1,5` | `contested (kept model)` | Home [1X] / 2:1 / Home / Under 3.5 | 1:2 (Home) | ❌/❌/✅/✅/❌ | `1.311→1.384` |
| 48 | `PL` | 2026-10-17 | Manchester City FC vs Ipswich Town FC (`1v10`) | 2.85/0.94 | +0.00/+0.00 | 78%/14%/8% | `1` | `model pick (gate untested)` | Home / 2:0 / Home / Under 3.5 | 3:2 (Home) | ✅/❌/✅/❌/— | `0.273→0.273` |
| 49 | `PL` | 2026-10-17 | Fulham FC vs Hull City AFC (`20v8`) | 1.85/1.21 | +0.04/+0.04 | 56%/24%/20% | `1+FG` | `model pick` | Home / 2:1 / Home / Under 3.5 | 1:0 (Home) | ✅/❌/✅/✅/— | `0.662→0.663` |
| 50 | `PL` | 2026-10-17 | Everton FC vs Chelsea FC (`5v6`) | 1.63/1.51 | +0.05/-0.05 | 32%/27%/41% | `1` | `contested-draw` | Draw [1X] / 1:1 / Draw / Under 3.5 | 0:2 (Draw) | ❌/❌/✅/✅/❌ | `1.045→1.105` |
| 51 | `PD` | 2026-11-23 | Levante UD vs Elche CF (`18v19`) | 1.71/1.74 | -0.05/+0.00 | 48%/26%/27% | `1` | `contested-draw` | Draw [X2] / 1:1 / Draw / Under 3.5 | 1:1 (Draw) | ✅/✅/✅/✅/✅ | `1.492→1.484` |
| 52 | `PD` | 2026-11-22 | Getafe CF vs Club Atlético de Madrid (`16v3`) | 0.99/1.19 | -0.05/+0.00 | 16%/23%/61% | `1` | `model pick` | Away [X2] / 0:1 / Draw / Under 2.5 | 0:3 (Away) | ✅/❌/❌/❌/✅ | `0.905→0.876` |
| 53 | `PD` | 2026-11-22 | CA Osasuna vs Málaga CF (`16v20`) | 1.72/0.81 | +0.10/-0.10 | 54%/25%/21% | `1,3` | `model pick` | Home / 1:0 / Draw / Under 3.5 | 1:0 (Home) | ✅/✅/❌/✅/— | `0.526→0.447` |
| 54 | `PD` | 2026-11-22 | Real Racing Club de Santander vs Real Sociedad de Fútbol (`12v5`) | 1.54/1.99 | -0.10/+0.00 | 30%/24%/46% | `1` | `model pick` | Away / 1:2 / Away / Over 2.5 | 3:2 (Home) | ❌/❌/❌/✅/— | `1.203→1.278` |
| 55 | `PD` | 2026-11-22 | FC Barcelona vs Villarreal CF (`1v9`) | 2.54/1.00 | +0.00/+0.05 | 81%/11%/8% | `1,5` | `model pick` | Home / 2:1 / Home / Over 2.5 | 3:2 (Away) | ✅/❌/❌/✅/— | `0.346→0.361` |
| 56 | `PD` | 2026-11-21 | Real Madrid CF vs RC Celta de Vigo (`2v13`) | 1.89/0.75 | +0.00/-0.10 | 81%/11%/7% | `1` | `model pick` | Home / 1:0 / Draw / Under 3.5 | 2:1 (Away) | ✅/❌/❌/✅/— | `0.442→0.403` |
| 57 | `PD` | 2026-11-21 | Sevilla FC vs Real Betis Balompié (`6v4`) | 1.14/1.41 | +0.00/+0.05 | 36%/29%/35% | `1,7` | `contested (kept model)` | Away [X2] / 0:1 / Draw / Under 3.5 | 1:1 (Draw) | ❌/❌/✅/✅/✅ | `1.329→1.345` |
| 58 | `PD` | 2026-11-21 | Rayo Vallecano de Madrid vs Valencia CF (`14v19`) | 1.47/1.01 | -0.10/+0.00 | 47%/28%/25% | `1,7` | `model pick (gate untested)` | Home / 1:0 / Draw / Under 2.5 | 0:1 (Away) | ❌/❌/❌/✅/— | `1.347→1.283` |
| 59 | `PD` | 2026-11-21 | Deportivo Alavés vs RC Deportivo La Coruña (`13v9`) | 1.64/1.08 | +0.00/-0.05 | 45%/28%/27% | `1` | `model pick (gate untested)` | Home / 1:0 / Draw / Under 3.5 | 3:1 (Draw) | ✅/❌/✅/❌/— | `0.684→0.661` |
| 60 | `PD` | 2026-11-20 | Athletic Club vs RCD Espanyol de Barcelona (`7v13`) | 1.48/1.06 | +0.05/+0.00 | 68%/20%/12% | `1,9+LB` | `model pick` | Home / 1:0 / Draw / Under 3.5 | 0:1 (Draw) | ❌/❌/✅/✅/— | `1.305→1.336` |
| 61 | `PD` | 2026-11-08 | Club Atlético de Madrid vs FC Barcelona (`3v1`) | 1.66/1.79 | +0.05/-0.05 | 26%/21%/53% | `1` | `contested-draw` | Draw [X2] / 1:1 / Draw / Under 3.5 | 1:2 (Draw) | ❌/❌/✅/✅/✅ | `0.877→0.929` |
| 62 | `PD` | 2026-11-08 | Villarreal CF vs Getafe CF (`11v15`) | 1.91/0.74 | +0.05/-0.10 | 61%/23%/16% | `1,5` | `model pick` | Home / 2:0 [2:0 upgrade] / Home / Under 3.5 | 2:0 (Draw) | ✅/✅/❌/✅/— | `0.434→0.379` |
| 63 | `PD` | 2026-11-08 | RC Celta de Vigo vs Levante UD (`12v17`) | 1.59/1.08 | -0.10/+0.00 | 51%/27%/22% | `1,5` | `contested (kept model)` | Home [1X] / 1:0 / Draw / Under 3.5 | 0:0 (Draw) | ❌/❌/✅/✅/✅ | `1.385→1.350` |
| 64 | `PD` | 2026-11-08 | Real Sociedad de Fútbol vs Rayo Vallecano de Madrid (`5v14`) | 1.98/1.34 | +0.00/+0.00 | 52%/24%/24% | `1,5` | `model pick (gate untested)` | Home / 2:1 / Home / Over 2.5 | 1:0 (Draw) | ✅/❌/❌/❌/— | `0.649→0.649` |
| 65 | `PD` | 2026-11-08 | Elche CF vs Real Betis Balompié (`17v4`) | 1.24/1.56 | -0.10/+0.10 | 23%/23%/54% | `1` | `model pick` | Away / 1:2 [1:2 BTTS upgrade] / Away / Under 3.5 | 0:2 (Draw) | ✅/❌/❌/✅/— | `0.804→0.703` |
| 66 | `PD` | 2026-11-07 | Valencia CF vs Real Madrid CF (`19v3`) | 0.90/2.02 | -0.10/+0.05 | 9%/14%/78% | `1,10` | `model pick` | Away / 0:2 / Away / Under 3.5 | 0:3 (Away) | ✅/❌/✅/✅/— | `0.456→0.403` |
| 67 | `PD` | 2026-11-07 | CA Osasuna vs Athletic Club (`16v7`) | 1.51/1.08 | +0.00/-0.22 | 25%/27%/48% | `1+FG` | `contested (kept model)` | Home [1X] / 1:0 / Draw / Under 2.5 | 1:1 (Draw) | ❌/❌/✅/✅/✅ | `1.356→1.343` |
| 68 | `PD` | 2026-11-07 | RCD Espanyol de Barcelona vs RC Deportivo La Coruña (`15v8`) | 1.52/1.23 | +0.00/+0.05 | 38%/29%/33% | `1,9` | `model pick (gate untested)` | Home [1X] / 2:1 [2:1 BTTS upgrade] / Home / Under 3.5 | 0:0 (Draw) | ❌/❌/❌/✅/✅ | `1.375→1.382` |
| 69 | `PD` | 2026-11-07 | Málaga CF vs Real Racing Club de Santander (`20v16`) | 1.78/1.27 | -0.05/+0.05 | 42%/26%/32% | `1` | `contested (kept model)` | Home [1X] / 2:1 / Home / Under 3.5 | 1:2 (Home) | ❌/❌/✅/✅/❌ | `1.293→1.223` |
| 70 | `PD` | 2026-11-06 | Sevilla FC vs Deportivo Alavés (`6v11`) | 1.67/1.15 | -0.05/+0.05 | 48%/29%/23% | `1` | `contested (kept model)` | Home [1X] / 2:1 [2:1 BTTS upgrade] / Home / Under 3.5 | 0:0 (Draw) | ❌/❌/❌/✅/✅ | `1.417→1.404` |
| 71 | `PD` | 2026-11-02 | RC Deportivo La Coruña vs CA Osasuna (`13v15`) | 1.60/1.14 | -0.05/+0.05 | 46%/29%/24% | `1` | `contested (kept model)` | Home [1X] / 1:0 / Draw / Under 3.5 | 2:1 (Away) | ✅/❌/❌/✅/✅ | `0.733→0.784` |
| 72 | `PD` | 2026-11-01 | Athletic Club vs Real Sociedad de Fútbol (`7v5`) | 1.66/1.42 | -0.05/+0.05 | 50%/25%/25% | `1` | `contested-draw` | Draw [1X] / 1:1 / Draw / Under 3.5 | 2:1 (Home) | ❌/❌/❌/✅/✅ | `0.838→0.891` |
| 73 | `PD` | 2026-11-01 | Elche CF vs Valencia CF (`17v19`) | 1.58/1.31 | +0.05/-0.05 | 43%/27%/30% | `1` | `model pick` | Home / 2:1 / Home / Under 3.5 | 0:1 (Draw) | ❌/❌/❌/✅/— | `1.153→1.222` |
| 74 | `PD` | 2026-11-01 | Real Racing Club de Santander vs Real Madrid CF (`16v3`) | 1.23/2.06 | +0.00/+0.00 | 9%/11%/80% | `1` | `model pick (gate untested)` | Away / 1:2 / Away / Over 2.5 | 0:3 (Away) | ✅/❌/✅/✅/— | `0.571→0.571` |
| 75 | `PD` | 2026-11-01 | Getafe CF vs Sevilla FC (`18v6`) | 1.33/1.13 | -0.14/+0.07 | 27%/31%/42% | `1+FG` | `flipped (3/3)` | Away [X2] / 0:1 / Draw / Under 2.5 | 3:1 (Away) | ❌/❌/❌/❌/❌ | `0.889→1.022` |
| 76 | `PD` | 2026-10-31 | FC Barcelona vs Deportivo Alavés (`2v7`) | 2.68/0.80 | -0.05/+0.05 | 86%/9%/5% | `1` | `contested (kept model)` | Home [1X] / 2:0 / Home / Under 3.5 | 6:1 (Home) | ✅/❌/✅/❌/✅ | `0.259→0.282` |
| 77 | `PD` | 2026-10-31 | Real Betis Balompié vs Málaga CF (`4v20`) | 2.30/0.82 | +0.10/-0.10 | 73%/17%/9% | `1,10` | `model pick` | Home / 2:0 / Home / Under 3.5 | 2:1 (Home) | ✅/❌/✅/✅/— | `0.347→0.292` |
| 78 | `PD` | 2026-10-31 | Rayo Vallecano de Madrid vs RC Celta de Vigo (`17v9`) | 0.99/1.11 | +0.00/+0.00 | 39%/29%/32% | `1` | `contested-draw` | Draw [X2] / 1:1 / Draw / Under 2.5 | 3:0 (Home) | ❌/❌/❌/❌/❌ | `1.143→1.143` |
| 79 | `PD` | 2026-10-31 | Levante UD vs Club Atlético de Madrid (`15v2`) | 1.53/2.02 | -0.05/+0.05 | 15%/20%/66% | `1` | `model pick` | Away / 1:2 / Away / Over 2.5 | 0:2 (Away) | ✅/❌/✅/❌/— | `0.709→0.667` |
| 80 | `PD` | 2026-10-30 | Villarreal CF vs RCD Espanyol de Barcelona (`10v18`) | 2.04/1.20 | +0.05/-0.05 | 69%/17%/13% | `1,9,10` | `model pick` | Home / 2:1 / Home / Over 2.5 | 0:1 (Draw) | ❌/❌/❌/❌/— | `1.512→1.593` |
| 81 | `PD` | 2026-10-26 | Sevilla FC vs CA Osasuna (`6v12`) | 1.76/1.26 | +0.10/-0.10 | 50%/28%/22% | `1` | `model pick` | Home / 2:1 / Home / Under 3.5 | 2:0 (Home) | ✅/❌/✅/✅/— | `0.711→0.622` |
| 82 | `PD` | 2026-10-25 | FC Barcelona vs Real Madrid CF (`1v3`) | 2.30/1.12 | +0.00/+0.00 | 61%/16%/24% | `1` | `model pick (gate untested)` | Home / 2:1 / Home / Over 2.5 | 1:2 (Away) | ❌/❌/❌/✅/— | `1.756→1.756` |
| 83 | `PD` | 2026-10-25 | Real Sociedad de Fútbol vs Levante UD (`5v14`) | 1.82/1.28 | -0.10/+0.05 | 62%/19%/19% | `1,5` | `contested (kept model)` | Home [1X] / 2:1 / Home / Under 3.5 | 2:1 (Home) | ✅/✅/✅/✅/✅ | `0.693→0.764` |
| 84 | `PD` | 2026-10-25 | RC Celta de Vigo vs Real Betis Balompié (`10v4`) | 1.62/1.61 | -0.10/+0.10 | 36%/29%/35% | `1,5` | `contested-draw` | Draw [X2] / 1:1 / Draw / Under 3.5 | 0:0 (Draw) | ✅/❌/✅/✅/✅ | `1.456→1.461` |
| 85 | `PD` | 2026-10-25 | Athletic Club vs Getafe CF (`15v16`) | 1.32/0.78 | +0.10/-0.15 | 62%/22%/16% | `1,5,10` | `model pick` | Home / 1:0 / Draw / Under 2.5 | 4:0 (Home) | ✅/❌/❌/❌/— | `0.707→0.577` |
| 86 | `PD` | 2026-10-24 | Club Atlético de Madrid vs RC Deportivo La Coruña (`2v10`) | 2.58/0.97 | +0.10/-0.10 | 76%/15%/9% | `1` | `model pick` | Home / 2:0 / Home / Under 3.5 | 1:0 (Draw) | ✅/❌/❌/✅/— | `0.328→0.279` |
| 87 | `PD` | 2026-10-24 | Valencia CF vs Villarreal CF (`19v14`) | 1.18/1.56 | -0.10/-0.05 | 27%/26%/46% | `1,9,10` | `model pick` | Away / 0:1 / Draw / Under 3.5 | 1:2 (Home) | ✅/❌/❌/✅/— | `0.773→0.751` |
| 88 | `PD` | 2026-10-24 | Real Racing Club de Santander vs RCD Espanyol de Barcelona (`18v17`) | 1.51/1.65 | +0.05/-0.05 | 42%/26%/32% | `1` | `contested-flip (market+news)` | Home [1X] / 2:1 / Home / Under 3.5 | 2:1 (Draw) | ✅/✅/❌/✅/✅ | `1.041→0.983` |
| 89 | `PD` | 2026-10-24 | Rayo Vallecano de Madrid vs Elche CF (`14v18`) | 1.68/1.08 | -0.05/+0.05 | 53%/25%/23% | `1` | `contested (kept model)` | Home [1X] / 2:1 [2:1 BTTS upgrade] / Home / Under 3.5 | 0:3 (Away) | ❌/❌/❌/✅/❌ | `1.413→1.334` |
| 90 | `PD` | 2026-10-23 | Deportivo Alavés vs Málaga CF (`7v20`) | 2.04/0.90 | +0.05/-0.05 | 59%/25%/16% | `1` | `model pick` | Home / 2:0 / Home / Under 3.5 | 1:1 (Away) | ❌/❌/❌/✅/— | `1.585→1.620` |
| 91 | `PD` | 2026-10-21 | Levante UD vs Athletic Club (`17v11`) | 1.83/1.65 | +0.05/-0.05 | 29%/29%/42% | `1` | `contested (kept model)` | Home [1X] / 2:1 / Home / Over 2.5 | 3:1 (Home) | ✅/❌/✅/✅/✅ | `0.854→0.806` |
| 92 | `PD` | 2026-10-19 | Getafe CF vs Rayo Vallecano de Madrid (`15v14`) | 1.43/0.91 | -0.05/+0.05 | 32%/32%/37% | `1` | `contested-flip (market+news)` | Away [X2] / 0:1 / Draw / Under 2.5 | 1:1 (Away) | ❌/❌/❌/✅/✅ | `1.311→1.296` |
| 93 | `PD` | 2026-10-18 | Real Madrid CF vs Sevilla FC (`4v6`) | 2.45/1.10 | +0.00/+0.00 | 77%/15%/9% | `1` | `model pick (gate untested)` | Home / 2:1 / Home / Over 2.5 | 4:1 (Home) | ✅/❌/✅/✅/— | `0.403→0.403` |
| 94 | `PD` | 2026-10-18 | Málaga CF vs Real Sociedad de Fútbol (`20v6`) | 1.28/1.71 | -0.05/-0.10 | 30%/26%/44% | `1,5` | `contested (kept model)` | Away [X2] / 1:2 [1:2 BTTS upgrade] / Away / Under 3.5 | 2:5 (Away) | ✅/❌/✅/❌/✅ | `0.746→0.773` |
| 95 | `PD` | 2026-10-18 | RC Celta de Vigo vs Deportivo Alavés (`12v7`) | 1.56/1.26 | -0.15/+0.05 | 43%/30%/27% | `1,5` | `contested-draw` | Draw [1X] / 1:1 / Draw / Under 3.5 | 2:1 (Draw) | ❌/❌/✅/✅/✅ | `0.814→0.930` |
| 96 | `PD` | 2026-10-18 | CA Osasuna vs Real Racing Club de Santander (`16v15`) | 2.06/1.02 | +0.05/-0.05 | 49%/25%/26% | `1,9` | `model pick` | Home / 2:0 / Home / Under 3.5 | 2:0 (Home) | ✅/✅/✅/✅/— | `0.491→0.456` |
| 97 | `PD` | 2026-10-17 | Valencia CF vs Athletic Club (`19v11`) | 1.43/1.54 | -0.15/-0.15 | 29%/30%/41% | `1,9,10` | `contested-draw` | Draw [X2] / 1:1 / Draw / Under 3.5 | 0:0 (Draw) | ✅/❌/✅/✅/✅ | `1.410→1.349` |
| 98 | `PD` | 2026-10-17 | Real Betis Balompié vs FC Barcelona (`3v1`) | 1.51/1.89 | -0.10/+0.10 | 17%/17%/66% | `1,5` | `model pick` | Away / 1:2 / Away / Over 2.5 | 2:5 (Away) | ✅/❌/✅/✅/— | `0.761→0.673` |
| 99 | `PD` | 2026-10-17 | Villarreal CF vs Elche CF (`11v18`) | 2.43/1.38 | -0.05/+0.05 | 65%/19%/16% | `1` | `contested (kept model)` | Home [1X] / 2:1 / Home / Over 2.5 | 0:0 (Draw) | ❌/❌/❌/❌/✅ | `1.675→1.652` |
| 100 | `PD` | 2026-10-17 | RCD Espanyol de Barcelona vs Club Atlético de Madrid (`12v2`) | 1.23/1.72 | -0.05/+0.05 | 20%/23%/57% | `1` | `model pick` | Away / 1:2 / Away / Under 3.5 | 0:1 (Draw) | ✅/❌/❌/✅/— | `0.715→0.669` |

---

## 4. خلاصة المعايرة والقرارات المقترحة لـ `v3.3`

1. **النجاح الأساسي المُثبت إحصائياً (`n = 100`):** حسّنت `v3.2` معايرة `1X2 Log-Loss` من **`0.9881` → `0.9724`** بفارق **`-0.0157`** (`95% CI: [-0.0275, -0.0040]` — **دال إحصائياً** دون تركز مفرط) و`Brier` من **`0.5890` → `0.5783`** مع استقرار كامل في `O/U 2.5 Log-Loss` (`0.7040 → 0.7039`).
2. **ترقية `[2:1 BTTS upgrade]` سلبية (`0 / 7`):** يُنصح بإزالتها أو إرجائها في `v3.3` لأنها حوّلت مباريات منغلقة (`1:1 / 0:0 / 0:2`) إلى `Over 2.5` وأضاعت الدقة.
3. **إعادة معايرة `[2:0 upgrade]` إلى المنطقة الوسطى (`v3.3`):** `v3.0` (`1.65/0.60/1.05`) كانت متساهلة (`4/10`) بينما `v3.2` (`1.90/0.85/0.80`) متشددة جداً (`1/1` فقط وفوّتت `3` حالات `2:0` محققة)؛ الوسط الأمثل للمعايرة القادمة هو **`winner_adj >= 1.75`، فارق `>= 0.70`، `loser_adj <= 0.90`**.
4. **مراقبة `contested-draw` (`4/14 = 28.6%`, `+0.0066 ΔLL`):** تحوطها بالفرصة المزدوجة (`9/14`) مفيد لكن التحويل القسري إلى `Draw` عندما يكون `|Home - Away| < 10pp` يحتاج تشديد `final["Draw"] >= 0.28` أو إبقاء المفضل مع تحوط `1X/X2`.
5. **توصية البنية التحتية الدائمة:** ضرورة استيراد `E0.csv` لموسم `PL 2026` داخل جدول `match_odds` لأن أسعار الليغا جاءت من مصادر إغلاق موحدة في الداتابيز (`PD Market LL = 0.8915`) بينما جُمعت أسعار البريميرليغ من مواقع معاينة متفرقة (`PL Market LL = 0.9917`).
