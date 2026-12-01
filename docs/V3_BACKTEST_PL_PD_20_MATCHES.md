# الاختبار الرجعي (Backtest) لمهارة بطاقة التوقع `v3` على 20 مباراة حديثة (`10 PL + 10 PD`)

- **تاريخ الاختبار:** 2026-11-28
- **المرجع:** [`football_match_prediction_card_v3.md`](file:///Users/mahmoud/Desktop/Projects/Football-Predictor/code/football_match_prediction_card_v3.md)
- **البيانات:** آخر 10 مباريات منتهية في الدوري الإنجليزي (`bot-score-model-pl-v6`, `PHI=1.06`) + آخر 10 مباريات منتهية في الدوري الإسباني (`bot-score-model-pd-v5`, `PHI=1.00`, مع أسعار إغلاق `match_odds` من [`data/football.db`](file:///Users/mahmoud/Desktop/Projects/Football-Predictor/code/data/football.db))، مع بحث خارجي منضبط بأخبار ما قبل الانطلاق فقط.

---

## 1. الملخص التنفيذي ومقارنة المعايرة الاحتمالية (`Probabilistic Calibration`)

### الإجمالي المشترك (PL + PD) (`n = 20`, Block B Reproduced: `20/20`)

| السوق / المقياس | الموديل الخام (`pl-v6` / `pd-v5`) | بطاقة **`v3`** | السوق (`Market Odds`) | الفارق (`v3 - Raw`) |
| :--- | :---: | :---: | :---: | :---: |
| **Match Outcome (`1X2`)** | `10/20` (50.0%) | `11/20` (55.0%) | `10/20` (50.0%) | `+5.0pp` |
| **Exact Score (`Top-1`)** | `3/20` (15.0%) | `1/20` (5.0%) | — | `-10.0pp` |
| **Half-Time Winner (`HT`)** | `8/20` (40.0%) | `9/20` (45.0%) | — | `+5.0pp` |
| **Total Goals (`O/U`)** | `10/20` (50.0%) | `12/20` (60.0%) | — | `+10.0pp` |
| **Top-3 Exact Score** | — | `5/20` (25.0%) | — | — |
| **Double Chance Hedge (`<45%`)** | — | `3/3` (100.0%) | — | — |
| **`1X2` Log-Loss** *(أقل = أفضل)* | `1.0186` | **`1.0029`** | `1.0501` | `-0.0157` |
| **`1X2` Brier Score** *(أقل = أفضل)* | `0.6128` | **`0.6026`** | `0.6308` | `-0.0102` |

### الدوري الإنجليزي (`PL`, `pl-v6`) (`n = 10`, Block B Reproduced: `10/10`)

| السوق / المقياس | الموديل الخام (`pl-v6` / `pd-v5`) | بطاقة **`v3`** | السوق (`Market Odds`) | الفارق (`v3 - Raw`) |
| :--- | :---: | :---: | :---: | :---: |
| **Match Outcome (`1X2`)** | `5/10` (50.0%) | `5/10` (50.0%) | `5/10` (50.0%) | `+0.0pp` |
| **Exact Score (`Top-1`)** | `0/10` (0.0%) | `0/10` (0.0%) | — | `+0.0pp` |
| **Half-Time Winner (`HT`)** | `4/10` (40.0%) | `4/10` (40.0%) | — | `+0.0pp` |
| **Total Goals (`O/U`)** | `3/10` (30.0%) | `4/10` (40.0%) | — | `+10.0pp` |
| **Top-3 Exact Score** | — | `1/10` (10.0%) | — | — |
| **Double Chance Hedge (`<45%`)** | — | — (`0/0`) | — | — |
| **`1X2` Log-Loss** *(أقل = أفضل)* | `1.0793` | **`1.0552`** | `1.1367` | `-0.0241` |
| **`1X2` Brier Score** *(أقل = أفضل)* | `0.6627` | **`0.6472`** | `0.7001` | `-0.0155` |

### الدوري الإسباني (`PD`, `pd-v5`) (`n = 10`, Block B Reproduced: `10/10`)

| السوق / المقياس | الموديل الخام (`pl-v6` / `pd-v5`) | بطاقة **`v3`** | السوق (`Market Odds`) | الفارق (`v3 - Raw`) |
| :--- | :---: | :---: | :---: | :---: |
| **Match Outcome (`1X2`)** | `5/10` (50.0%) | `6/10` (60.0%) | `5/10` (50.0%) | `+10.0pp` |
| **Exact Score (`Top-1`)** | `3/10` (30.0%) | `1/10` (10.0%) | — | `-20.0pp` |
| **Half-Time Winner (`HT`)** | `4/10` (40.0%) | `5/10` (50.0%) | — | `+10.0pp` |
| **Total Goals (`O/U`)** | `7/10` (70.0%) | `8/10` (80.0%) | — | `+10.0pp` |
| **Top-3 Exact Score** | — | `4/10` (40.0%) | — | — |
| **Double Chance Hedge (`<45%`)** | — | `3/3` (100.0%) | — | — |
| **`1X2` Log-Loss** *(أقل = أفضل)* | `0.9580` | **`0.9507`** | `0.9636` | `-0.0073` |
| **`1X2` Brier Score** *(أقل = أفضل)* | `0.5629` | **`0.5580`** | `0.5615` | `-0.0049` |

---

## 2. تدقيق آليات `v3` الجديدة (`Mechanism Audit`)

### أ) أداء بوابة القرار (`1X2 Balanced Gate Status`)
| حالة البوابة (`Status`) | العدد (`n`) | دقة `1X2` لـ `v3` | دقة `1X2` الخام | الملاحظة |
| :--- | :---: | :---: | :---: | :--- |
| `contested (kept model)` | `3` | `1/3` (33.3%) | `1/3` (33.3%) | انقسام بين الموديل والأخبار/السوق بدون إجماع |
| `contested-draw` | `1` | `1/1` (100.0%) | `0/1` (0.0%) | أنقذت مباراة Levante vs Elche (0:1 -> 1:1) |
| `model pick` | `11` | `7/11` (63.6%) | `7/11` (63.6%) | ارتفاع الدقة فوق المتوسط عند اتفاق الأخبار والموديل والسوق |
| `model pick (gate untested)` | `5` | `2/5` (40.0%) | `2/5` (40.0%) | انقسام بين الموديل والأخبار/السوق بدون إجماع |

### ب) نتائج التحوط والتحديثات والضوابط في `v3`
- **`Form-Gap Flag (k/2)`:** لم يتفعل في هذه العينة (`0/20`) لأن المفضل الإحصائي في `pl-v6` و`pd-v5` لم يتأخر بـ `>= 8` مراكز في الترتيب المسبق للمباراة.
- **`< 45%` Double Chance Hedge:** تفعل في **3 مباريات** (`Levante X2`, `Getafe/Atletico X2`, `Sevilla/Betis X2`) وحقق **`3 / 3 (100.0%)`**!
- **ترقية النتيجة `[2:0 upgrade]`:** تفعلت **4 مرات** (`Aston Villa`, `Man City`, `Osasuna`, `Real Madrid`) ولم تصب أياً منها (`0/4`؛ حيث كلفت مباراة `Osasuna 1:0` إصابة Exact Score مباشرةً لأنها حوّلت `1:0 -> 2:0`).
- **ترقية `[2:1 BTTS upgrade]`:** لم تتفعل (`0/20`) في هذه العينة.
- **النقطة 9 (تغيير مدرب / نظام لعب):** تفعلت 3 مرات — أصابت في فوز ليفربول `4:0` (أول مباراة لبوكيتينو مع يونايتد) وفوز كوفنتري `3:2` (أول مباراة لتوماس فرانك مع بالاس)، وخسرت في مفاجأة إسبانيول `0:1` أمام أتلتيك بيلباو.
- **سجل المعايرة (`Post-Match Calibration Log`):** نجحت تعديلات `v3` في خفض `Log-Loss` من **`1.0186` → `1.0029`** وخفض `Brier` من **`0.6128` → `0.6026`**, متفوقةً على **كلا** الموديل الخام (`1.0186` / `0.6128`) وسعر السوق (`1.0501` / `0.6308`) في كل من الإنجليزي والإسباني.

---

## 3. الجدول التفصيلي الكامل للمباريات الـ 20 (`PL` و `PD`)

| # | الدوري | التاريخ | المباراة | `xG (H/A)` | `dlh/dla` | السوق (`H/D/A`) | `Triggers` | الحالة (`Gate`) | البطاقة (`1X2 / Sc / HT / Tot`) | الفعلي (`FT / HT`) | نتائج `v3` (`1X2/Sc/HT/Tot`) | `LL (Raw→v3)` |
| :-: | :---: | :--- | :--- | :---: | :---: | :---: | :---: | :--- | :--- | :---: | :---: | :---: |
| 1 | `PL` | 2026-11-23 | Brentford FC vs Everton FC | 1.45/0.87 | -0.10/+0.00 | 45%/27%/29% | `1` | `contested (kept model)` | Home / 1:0 / Draw / Under 2.5 | 4:0 (HT Home) | ✅/❌/❌/❌ | `0.699→0.755` |
| 2 | `PL` | 2026-11-22 | Liverpool FC vs Manchester United FC | 1.47/1.09 | +0.10/-0.10 | 54%/23%/23% | `1,9` | `model pick` | Home / 1:0 / Draw / Under 3.5 | 4:0 (HT Home) | ✅/❌/❌/❌ | `0.797→0.694` |
| 3 | `PL` | 2026-11-22 | Hull City AFC vs Brighton & Hove Albion FC | 1.12/1.60 | -0.05/+0.00 | 16%/22%/62% | `1,3` | `model pick` | Away / 0:1 / Draw / Under 3.5 | 2:0 (HT Draw) | ❌/❌/✅/✅ | `1.343→1.391` |
| 4 | `PL` | 2026-11-21 | Newcastle United FC vs Arsenal FC | 1.00/1.52 | +0.00/-0.05 | 17%/23%/60% | `1` | `model pick (gate untested)` | Away / 0:1 / Draw / Under 2.5 | 2:2 (HT Away) | ❌/❌/❌/❌ | `1.312→1.293` |
| 5 | `PL` | 2026-11-21 | Chelsea FC vs Leeds United FC | 1.70/1.04 | -0.05/+0.05 | 50%/25%/25% | `1` | `contested (kept model)` | Home / 1:0 / Draw / Under 3.5 | 1:4 (HT Draw) | ❌/❌/✅/❌ | `1.472→1.391` |
| 6 | `PL` | 2026-11-21 | Aston Villa FC vs Sunderland AFC | 1.80/1.03 | +0.00/-0.15 | 53%/25%/22% | `1` | `model pick` | Home / 2:0 [2:0 upgrade] / Home / Under 3.5 | 0:0 (HT Draw) | ❌/❌/❌/✅ | `1.421→1.431` |
| 7 | `PL` | 2026-11-21 | AFC Bournemouth vs Nottingham Forest FC | 1.62/1.02 | +0.00/+0.00 | 49%/27%/24% | `—` | `model pick (gate untested)` | Home / 1:0 / Draw / Under 3.5 | 2:0 (HT Home) | ✅/❌/❌/✅ | `0.685→0.685` |
| 8 | `PL` | 2026-11-21 | Tottenham Hotspur FC vs Ipswich Town FC | 1.83/1.30 | +0.10/+0.00 | 63%/21%/16% | `1` | `model pick` | Home / 2:1 / Home / Over 2.5 | 2:0 (HT Home) | ✅/❌/✅/❌ | `0.710→0.666` |
| 9 | `PL` | 2026-11-21 | Coventry City FC vs Crystal Palace FC | 1.46/1.23 | +0.10/-0.10 | 41%/26%/34% | `1,9` | `model pick` | Home / 1:0 / Draw / Under 3.5 | 3:2 (HT Draw) | ✅/❌/✅/❌ | `0.876→0.768` |
| 10 | `PL` | 2026-11-21 | Manchester City FC vs Fulham FC | 1.87/0.79 | +0.00/+0.00 | 69%/18%/13% | `—` | `model pick (gate untested)` | Home / 2:0 [2:0 upgrade] / Home / Under 3.5 | 1:1 (HT Away) | ❌/❌/❌/✅ | `1.477→1.477` |
| 11 | `PD` | 2026-11-23 | Levante UD vs Elche CF | 1.71/1.74 | -0.05/+0.00 | 48%/26%/26% | `1` | `contested-draw` | Draw [X2] / 1:1 / Draw / Under 3.5 | 1:1 (HT Draw) | ✅/✅/✅/✅ | `1.492→1.484` |
| 12 | `PD` | 2026-11-22 | Getafe CF vs Club Atlético de Madrid | 0.99/1.19 | -0.05/+0.00 | 16%/23%/61% | `1` | `model pick` | Away [X2] / 0:1 / Draw / Under 2.5 | 0:3 (HT Away) | ✅/❌/❌/❌ | `0.905→0.876` |
| 13 | `PD` | 2026-11-22 | CA Osasuna vs Málaga CF | 1.72/0.81 | +0.10/-0.10 | 54%/25%/21% | `1,3` | `model pick` | Home / 2:0 [2:0 upgrade] / Home / Under 3.5 | 1:0 (HT Home) | ✅/❌/✅/✅ | `0.526→0.447` |
| 14 | `PD` | 2026-11-22 | Real Racing Club de Santander vs Real Sociedad de Fútbol | 1.54/1.99 | -0.10/+0.00 | 30%/24%/46% | `1` | `model pick` | Away / 1:2 / Away / Over 2.5 | 3:2 (HT Home) | ❌/❌/❌/✅ | `1.203→1.278` |
| 15 | `PD` | 2026-11-22 | FC Barcelona vs Villarreal CF | 2.54/1.00 | +0.00/+0.05 | 81%/11%/8% | `1,5` | `model pick` | Home / 2:1 / Home / Over 2.5 | 3:2 (HT Away) | ✅/❌/❌/✅ | `0.346→0.361` |
| 16 | `PD` | 2026-11-21 | Real Madrid CF vs RC Celta de Vigo | 1.89/0.75 | +0.00/-0.10 | 81%/11%/7% | `1` | `model pick` | Home / 2:0 [2:0 upgrade] / Home / Under 3.5 | 2:1 (HT Away) | ✅/❌/❌/✅ | `0.442→0.403` |
| 17 | `PD` | 2026-11-21 | Sevilla FC vs Real Betis Balompié | 1.14/1.41 | +0.00/+0.05 | 36%/29%/35% | `1,7` | `contested (kept model)` | Away [X2] / 0:1 / Draw / Under 3.5 | 1:1 (HT Draw) | ❌/❌/✅/✅ | `1.329→1.345` |
| 18 | `PD` | 2026-11-21 | Rayo Vallecano de Madrid vs Valencia CF | 1.47/1.01 | -0.10/+0.00 | 47%/28%/25% | `1,7` | `model pick (gate untested)` | Home / 1:0 / Draw / Under 2.5 | 0:1 (HT Away) | ❌/❌/❌/✅ | `1.347→1.283` |
| 19 | `PD` | 2026-11-21 | Deportivo Alavés vs RC Deportivo La Coruña | 1.64/1.08 | +0.00/-0.05 | 45%/28%/26% | `1` | `model pick (gate untested)` | Home / 1:0 / Draw / Under 3.5 | 3:1 (HT Draw) | ✅/❌/✅/❌ | `0.684→0.661` |
| 20 | `PD` | 2026-11-20 | Athletic Club vs RCD Espanyol de Barcelona | 1.48/1.06 | +0.10/+0.00 | 68%/20%/12% | `1,9` | `model pick` | Home / 1:0 / Draw / Under 3.5 | 0:1 (HT Draw) | ❌/❌/✅/✅ | `1.305→1.367` |

---

## 4. سجل المعايرة وتوصيات إعادة الضبط (`Post-Match Calibration Notes`)

1. **إعادة ضبط `PHI` (`draw_boost`):** `PHI = 1.06` في الإنجليزي و `PHI = 1.00` في الإسباني حققا إعادة إنتاج مثالية (`20/20`, حد خطأ `<= 0.5pp`) — يُنصح بإبقائهما كما هما.
2. **توصية عاجلة لترقية `[2:0 upgrade]`:** في `v3`، شروط `lh_adj >= 1.65` و `la_adj <= 1.05` متساهلة أكثر من اللازم (`0/4` في هذه العينة، وأضاعت `Osasuna 1:0`). يُنصح بتشديدها إلى `lh_adj >= 1.85` و `la_adj <= 0.85` أو إبقائها كخيار ثانوي.
3. **استمرارية تفوق المعايرة الاحتمالية:** `v3` حسّن `1X2 Log-Loss` و `Brier Score` في كلٍ من `PL` (`-0.0241 LL`) و `PD` (`-0.0073 LL`) وتفوق على أسعار السوق في الدوريين، مع `80%` دقة في سوق الأهداف في الليغا (`8/10`).

### ملخص أخبار ما قبل الانطلاق لكل مباراة
- **1. Brentford FC vs Everton FC (`PL`, 2026-11-23):** Brentford (8th) miss suspended top scorer Igor Thiago + Collins, Carvalho, Hickey, Dasilva, Furo; Everton (6th) fit on 3-win run with Grealish back. *(Market: `Ladbrokes (2.1/3.5/3.25)`)*
- **2. Liverpool FC vs Manchester United FC (`PL`, 2026-11-22):** Pochettino's 1st match at 19th-place Man Utd (Point 9), missing Sesko, Rashford, Baleba (De Ligt returns); Liverpool (4th) fit core (Isak, Wirtz, VVD) minus Bradley/Frimpong/Ekitike/Leoni. *(Market: `xscores (1.81/4.35/4.29)`)*
- **3. Hull City AFC vs Brighton & Hove Albion FC (`PL`, 2026-11-22):** Hull (13th, unbeaten home) miss suspended Crooks + Hughes, Targett, Morita, Matazo, Ansah; 2nd-place Brighton (+19 GD) retain strong attack minus Mitoma/Ferguson/Tzimas. *(Market: `OneFootball (6.0/4.2/1.5)`)*
- **4. Newcastle United FC vs Arsenal FC (`PL`, 2026-11-21):** Leaders Arsenal (1st) without Saka, suspended Dowman, Zubimendi doubt; Newcastle (12th) miss Joelinton but regain Ramsey and Livramento. *(Market: `OneFootball (5.5/4.1/1.55)`)*
- **5. Chelsea FC vs Leeds United FC (`PL`, 2026-11-21):** Chelsea (5th) miss Reece James, Joao Pedro, Lacroix, Hato, Gittens (Palmer returns); Leeds (9th) nearly full strength off beating Spurs. *(Market: `Sofascore (1.9/3.75/3.8)`)*
- **6. Aston Villa FC vs Sunderland AFC (`PL`, 2026-11-21):** Villa (10th) miss Cash, Onana, Ruggeri; relegation-zone Sunderland (18th) miss spine: Xhaka, Brobbey, Diarra, Mundle. *(Market: `Ladbrokes (1.75/3.8/4.2)`)*
- **7. AFC Bournemouth vs Nottingham Forest FC (`PL`, 2026-11-21):** Bournemouth (7th, 8-match win streak) miss Toth (Scott back); Forest (16th) check Savona after beating Man City 3-1. *(Market: `OneFootball (1.92/3.5/3.9)`)*
- **8. Tottenham Hotspur FC vs Ipswich Town FC (`PL`, 2026-11-21):** Spurs (11th) boosted by Maddison, Udogie, Savio, Bergvall returns (Simons/Odobert/Tel/Mudryk out); Ipswich (14th) healthy. *(Market: `Flashfootball (1.53/4.5/5.9)`)*
- **9. Coventry City FC vs Crystal Palace FC (`PL`, 2026-11-21):** Thomas Frank's 1st match at bottom Palace (20th, Point 9), missing banned Mateta + Sarr, Riad, Tomiyasu; Coventry (17th) miss Wright, Eccles, Woolfenden, Amenda. *(Market: `BetVictor (2.25/3.55/2.7)`)*
- **10. Manchester City FC vs Fulham FC (`PL`, 2026-11-21):** Man City (3rd, seeking to snap 3-match losing run) miss Semenyo with Guehi managed & Khusanov test; Haaland/Doku start; Fulham (15th) miss Smith Rowe & Lecomte (Cairney back). *(Market: `StatsInsider (1.33/5.2/7.25)`)*
- **11. Levante UD vs Elche CF (`PD`, 2026-11-23):** Relegation six-pointer (17th vs 18th): Levante miss banned top attacker Brugue + Sotelo/Eyong/Dela/Bardeli; Elche miss Aguado, Santiago, Boayar. *(Market: `football.db (2.0/3.7/3.6)`)*
- **12. Getafe CF vs Club Atlético de Madrid (`PD`, 2026-11-22):** 3rd Atletico visit 15th Getafe. Getafe miss banned DM Gudelj + Uche, Juanmi; Atletico miss Cuti Romero, Lookman, Pubill (Grimaldo returns from flu). *(Market: `football.db (6.0/4.1/1.53)`)*
- **13. CA Osasuna vs Málaga CF (`PD`, 2026-11-22):** 16th Osasuna (Budimir back fit, Oroz training) host winless 20th Malaga (5 pts) missing banned LB Aznou + Garrido Hierro, Lobete, Ochoa. *(Market: `football.db (1.75/3.7/4.5)`)*
- **14. Real Racing Club de Santander vs Real Sociedad de Fútbol (`PD`, 2026-11-22):** 10th Racing Santander miss key attacker Andres Martin + Mantilla, Gueye; 5th Real Sociedad miss Odriozola, Barrenetxea, Herrera (Sarr returns). *(Market: `football.db (3.2/3.9/2.05)`)*
- **15. FC Barcelona vs Villarreal CF (`PD`, 2026-11-22):** Leaders Barcelona (33 pts) carry defensive/midfield doubts (Cubarsi, Christensen, Kounde, Olmo); 8th Villarreal miss Foyth, Gerard Moreno, Akhomach, Diatta + late int'l returns. *(Market: `football.db (1.17/9.0/12.0)`)*
- **16. Real Madrid CF vs RC Celta de Vigo (`PD`, 2026-11-21):** 2nd Real Madrid regain Vinicius Jr (Rodrygo, Asencio, Mendy out; Tchouameni/Silva minor knocks); 11th Celta miss top striker Borja Iglesias + Roman. *(Market: `football.db (1.17/8.5/13.0)`)*
- **17. Sevilla FC vs Real Betis Balompié (`PD`, 2026-11-21):** El Gran Derbi: 6th Sevilla miss 4 defenders/squad (Carmona, Marcao, Gonzalez, Sierra); 4th Betis miss Ceballos & Morante (Bernal back from ban). *(Market: `football.db (2.63/3.25/2.7)`)*
- **18. Rayo Vallecano de Madrid vs Valencia CF (`PD`, 2026-11-21):** 14th Rayo miss GK Batalla, Valentin, Luiz Felipe, Vertrouwd + banned Ciss; 19th Valencia (Aguirre) miss banned captain Gaya + Diego Lopez, Canos, Vazquez. *(Market: `football.db (2.0/3.4/3.8)`)*
- **19. Deportivo Alavés vs RC Deportivo La Coruña (`PD`, 2026-11-21):** 12th Alaves (13 pts, only long-term Garces/Rodriguez out) vs 9th Deportivo (15 pts, late ankle/hamstring doubts Aubameyang, Bright Ede, Eddahchouri). *(Market: `football.db (2.1/3.4/3.6)`)*
- **20. Athletic Club vs RCD Espanyol de Barcelona (`PD`, 2026-11-20):** 7th Athletic Club (1 loss in 11) host 13th Espanyol in new coach Eder Sarabia's 2nd match switching to 3-5-2 (Point 9 instability). *(Market: `football.db (1.4/4.75/8.0)`)*
