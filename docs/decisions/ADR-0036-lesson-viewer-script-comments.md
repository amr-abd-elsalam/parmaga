# ADR-0036 — تعليقات `lesson-viewer.js`: ما يبقى في السكربت وما يخرج إلى السجلات

## Status

مقبول. نُفِّذ في 2026-12-30 بطلب المالك، بعد نجاح المرحلة الأولى على `parmaga.css` (ADR-0035).

## Context

`assets/js/lesson-viewer.js` كان 226,421 بايت على القرص، و62,608 مضغوطة، وفيه 348 تعليقًا بـ55,569 بايت. ومعظمها سجلات قرارات عربية كُتبت في مكانها حين اتُّخذ القرار — ومنها ما ينقل نص قرار ADR-0012 أو ADR-0013 كاملًا داخل الدالة التي تنفّذه.

وهذا الملف محميّ ببصمة بايتات في اختبارَي عقد (`VIEWER_SHA256`)، وتلك البصمة موجودة لتُحدَّث بوعي لا لتمنع التغيير: كل تغيير فيه — ومنه هذا — يحدّثها في الاختبارين معًا.

## Decision

1. **يُبقى في السكربت ما يعمل في مكانه وحده:** علامات الأقسام (`/* ---------- ... ---------- */`) لأنها خريطة الملف، والتحذيرات الموضعية القصيرة (فخّ الجيل البائت، وترتيب القراءة قبل `applyLineWindows`، و`Escape` الذي يسبق معالج الشريط، وفتح `AudioContext` من الإيماءة، و`/* تجاهل */` في كتل `catch` الفارغة)، وشرح الثوابت الرقمية الملاصق لقيمتها. 85 تعليقًا، 6,495 بايت.
2. **وما يسجّل قرارًا يخرج إلى السجل الذي يملك موضوعه**، حرفيًّا ومع موضعه: تعليق يذكر `ADR-00NN` يذهب إليه، ثم الموضوع (الشرح المسجل → ADR-0013، اللوحات والوضع → ADR-0012، الأزرار والتركيز → ADR-0014، الشبكة والتنقّل → ADR-0008، محرك الرسم والتعقيم → ADR-0007، طبقة الحبر → ADR-0022)، وما لا سجل له يبقى في هذا السجل. 261 تعليقًا، 48,861 بايت.
3. **ولا يتغيّر رمز واحد، ولا سطر واحد.** يُحذف نص التعليق وحده، ويُترك مكانه بعدد أسطر التعليق نفسها، فلا يضيع سطر ولا يتحرّك رمز. والدليل: تيار الرموز (tokens) مع علم «هل سبقه سطر جديد» متطابق قبل التغيير وبعده، وهو ما يحمي الإدراج التلقائي للفاصلة المنقوطة (ASI) من أن يتغيّر صامتًا.
4. **الملفات الخمسة الأخرى لا تُمسّ، والسبب مسجّل هنا:** `lesson-board.js` (7,196 مضغوطة)، `pwa-install.js` (6,143)، `sw-register.js` (2,816)، `scroll-top.js` (2,415)، `lesson-nav.js` (1,549). كل ملف منها أصغر من 10 كيلوبايت مضغوطة في مجموعه، فلا يمكن لتعليقاته أن تبلغ الحدّ المطلوب. تحذف تعليقاتها ولا يتحسّن شيء يُقاس، ويبقى في السكربت ما يشرحه. و`lesson-viewer.js` وحده كان قادرًا: 21,025 بايت مضغوطة سقفًا، و17,476 محقَّقة.

## Verification and limitations

- السكربت بعد النقل: 176,859 بايت على القرص (من 226,421)، و45,132 مضغوطة (من 62,608)، أي −49,562 خامًا و−17,476 مضغوطة.
- تيار الرموز: متطابق تمامًا، بما فيه علم السطر الجديد قبل كل رمز (انظر قسم التحقق في التقرير).
- 348 تعليقًا: 261 نُقلت، و85 بقيت، و2 كانا محميّين بحكم موضعهما (بايتات البصمة تُحدَّث وحدها).
- لم يُقَس أثر النقل على زمن التنفيذ: الفرق تعليقات لا تعليمات، والمحرّك لا ينفّذها. القيمة كلها في البايتات وفي أن السجل صار حيث يُقرأ.

## Rollback

يُعاد الملف من التزام سابق، وتُحذف أقسام «سجل تعليقات `lesson-viewer.js`» من السجلات لأنها نسخة حرفية، وتُعاد `VIEWER_SHA256` إلى قيمتها السابقة في الاختبارين. ولا يُحذف هذا السجل عند الإلغاء.

## سجل تعليقات `lesson-viewer.js` — 2026-12-30

نُقلت تعليقات `assets/js/lesson-viewer.js` التي تخصّ هذا القرار إلى هذا السجل حرفيًّا قبل حذفها من السكربت، ومعها موضعها الأصلي: رقم السطر في السكربت وقت النقل، وأول رمز يليها. والسكربت بعد النقل 176,859 بايت على القرص (من 226,421)، و45,132 مضغوطة (من 62,608). وما بقي فيه تعليقات موضعية قصيرة: علامات أقسام، وتحذيرات ترتيب وأفخاخ أجيال، وشرح ثابت رقمي في مكانه.

**L20 — `ALLOWED_ELEMENTS =`**

```js
/* قائمة سماح مغلقة مبنية على جرد الأصول الفعلي. أي عنصر خارجها يُحذف. */
```

**L54 — `ALLOWED_ROOT_STYLE_PROPS =`**

```js
/* سمة style مسموحة على الجذر وحدها، وبخصائص تخطيطية محددة لا غير. */
```

**L121 — `BASE_CHAR_MS =`**

```js
/* توقيتات أساسية بالمللي ثانية عند سرعة 1 */
```

**L130 — `LARGE_AREA_RATIO =`**

```js
/* حدود التصنيف المحافظ، نسبية إلى viewBox لا مطلقة */
```

**L194 — `autoAdvance =`**

```js
/* التشغيل المتصل: يبدا مع كل تشغيل ويُلغى بالاييقاف او التخطي. */
```

**L222 — `later(`**

```js
/* نقطة الاستئناف تُسجَّل عند كل جدولة. الإيقاف المؤقت إلغاءٌ للمؤقت وحده
     مع بقاء الاستمرارية وجيلها، فيستأنف العرض من موضعه لا من بدايته.
     الجيل يبقى السلطة النهائية: أي استمرارية قديمة تُرفض عند الاستئناف. */
```

**L388 — `isCombining(`**

```js
/* نطاقات التشكيل والعلامات الملتصقة: لا تُفصل عن حرفها في مسار الاحتياط. */
```

**L478 — `RTL =`**

```js
/* letters only */
```

**L480 — `of(`**

```js
/* 'ar' | 'en' for a letter; neutral characters (space, digit, punctuation) return fallback or null */
```

**L482 — `runs(`**

```js
/* Script runs of a line; spaces, digits and punctuation stay with the current run */
```

**L494 — `isRtl(`**

```js
/* true if the text contains any right-to-left letter */
```

**L509 — `WRITE_LEVEL =`**

```js
/* Tuning, by ear */
```

**L519 — `AR =`**

```js
/* Arabic letter groups, written as escapes to keep this file ASCII-only */
```

**L570 — `hold(`**

```js
/* Freeze a param at its value: no click, no piled-up automation */
```

**L573 — `v =`**

```js
/* fall back below */
```

**L585 — `wantRun(`**

```js
/* Run the context only while sound is expected; one sleep timer at most */
```

**L686 — `tv =`**

```js
/* Tap voice: dots, hamza, harakat, punctuation */
```

**L746 — `callSong(`**

```js
/* Short contact call (landing) and sharp alarm chips (startled) */
```

**L769 — `distLevel(`**

```js
/* Distance: a near bird is louder, brighter and drier; a far one is softer and wetter */
```

**L825 — `singNotes(`**

```js
/* One phrase = automation on the voice's persistent oscillator and gain, nothing created */
```

**L849 — `flyTo(`**

```js
/* A flight: wing beats panned from the old perch to the new one, while the voice moves */
```

**L883 — `forEach(`**

```js
/* nobody close: a brief held breath */
```

**L926 — `forEach(`**

```js
/* A bird that watched long enough leaves calmly */
```

**L933 — `if (`**

```js
/* Curiosity: after a long stretch of writing, one bird lands close to watch */
```

**L945 — `forEach(`**

```js
/* Wandering: now and then a bird hops to another perch */
```

**L1082 — `tapAt(`**

```js
/* One tap = short soft transient; spaced at least tapGap apart so taps never crackle */
```

**L1148 — `resume:`**

```js
/* Lifecycle */
```

**L1231 — `floor =`**

```js
/* Touch: nib heard on landing and accents, then a whisper */
```

**L1250 — `ftc =`**

```js
/* Letter colour: formants slide from letter to letter (coarticulation), never jump */
```

**L1311 — `drawCue:`**

```js
/* A shape that appears at once (no tracing) gets one short soft dab */
```

**L1334 — `setPan:`**

```js
/* Settings */
```

**L1420 — `catch (`**

```js
/* handled by bad() */
```

**L1595 — `localMatrix(`**

```js
/* Reads transform.baseVal without consolidate(), so the DOM attribute is untouched */
```

**L1765 — `if (`**

```js
/* Otherwise: nearest text above it (reading order), no distance limit */
```

**L1842 — `if (`**

```js
/* frame over 2+ text units: a picture (art >= 1/4 of it) draws all its art first, a card only thin parts and text frames */
```

**L2182 — `setLineFactor(`**

```js
/* عامل السطر: يلحق بنهاية نافذته من موضعه الآن، لا من بدايتها. */
```

**L2212 — `addEventListener(`**

```js
/* ملف تالف أو مفقود: صمت بلا استثناء وبلا rejection. */
```

**L2217 — `addEventListener(`**

```js
/* الواجهة تتبع العنصر لا نيّةً داخلية: تشغيل/إيقاف/انتظار/جاهز */
```

**L2417 — `if (`**

```js
/* فهرس المقاطع يُجلب لا حقًا: نعيد المحاولة بدل الاستسلام. */
```

**L3101 — `if (`**

```js
/* نشاط خلال الثانيتين الأخيرتين يعني قراءة أو ضبطًا، فيُعاد العدّ
         من جديد بدل الطيّ. */
```

**L3127 — `if (`**

```js
/* «المزيد» متاح دائمًا: السرعة والصور والتخطي والبورد ليست حكرًا على التشغيل. */
```

**L3140 — `if (`**

```js
/* خطاف تنسيقي مشتق من مصدر الحالة نفسه، لا حالة ثانية ولا مزامنة. */
```

**L3309 — `if (`**

```js
/* النقطة التي نُقر عليها تبقى تحت الإصبع: ما كان على بُعد d صار على 2d. */
```

**L3331 — `if (`**

```js
/* سحب للتمرير الأفقي ليس نقرة. */
```

**L3460 — `if (`**

```js
/* درس بلا شرح مسجل يُعلن ذلك في سطر الحالة دائمًا، لا مرة واحدة عند
       التهيئة: كل استدعاء لاحق يمر من هنا فلا يُمحى الإعلان. */
```

**L3711 — `returnToFull(`**

```js
/* §12: أي فشل نهائي يعود بالوضع إلى FULL مع تنظيف كامل. */
```

**L3792 — `autoAdvance =`**

```js
/* الإيقاف المؤقت لا يلغي التقدّم التلقائي: الطالب يكمل من حيث توقف. */
```

**L3816 — `runPlan(`**

```js
/* runPlan: the only entry to the animation engine (called from startAnimation). */
```

**L3930 — `clearAllTimers(`**

```js
/* 2  AbortController.abort */
```

**L3938 — `if (`**

```js
/* 5  حذف نقطة الاستئناف */
```

**L3945 — `mounted =`**

```js
/* 8  تفريغ المسرح وإخفاؤه */
```

**L3946 — `setPhase(`**

```js
/* 9  إزالة حالة viewer النشطة */
```

**L3949 — `if (`**

```js
/* 11 إغلاق اللوحات إغلاقًا حقيقيًا */
```

**L4010 — `jumpColumns(`**

```js
/* عدد خلايا الصف الأول كما رُسم: الصف الواحد هو كل خلية تشاركه أعلى
     حدوده. لا ثابت 6 هنا، فالعمود يتغيّر مع العرض. */
```

**L4175 — `restoreAll(`**

```js
/* محرك V-2 يحفظ النص الأصلي في state.saved، فالاسترجاع بلا شرط، وrestoreAll لا تفعل شيئًا إن لم يُحفظ شيء. */
```

**L4193 — `onReplay(`**

```js
/* إعادة التشغيل فعل صريح من المستخدم، فتعمل في تقليل الحركة أيضًا.
     ترفع الجيل وتلغي العمل السابق عبر startAnimation، ولا تعيد الجلب إلا
     إذا لم تكن هناك نسخة مركّبة صالحة — وحينها تنتهي إلى IDLE بلا حركة. */
```

**L4327 — `if (`**

```js
/* أثناء التحميل لا نمسح الزمن الكلي المعروف: 0:00 ليس خبرًا صادقًا. */
```

**L4365 — `queueIndexAt(`**

```js
/* فهرس أول عنصر لم يكتمل عند زمن معيّن: ما قبله مكتوب، وما بعده لم يُكتب. */
```

**L4373 — `resyncToTime(`**

```js
/* كل السطور انتهت: الرسوم تكمل */
```

**L4394 — `if (`**

```js
/* الإيقاف برمجي لا من المستخدم */
```

**L4559 — `frag =`**

```js
/* صفوف القائمة تُبنى من القائمة الساكنة نفسها، فمصدر الحقيقة واحد،
         ولا يُقرأ manifest وقت التشغيل. */
```

**L4702 — `addEventListener(`**

```js
/* بداية الضغطة تُقرأ في مرحلة الالتقاط قبل أي معالجة أخرى، فالطيّ لا
         يخلط سحبًا بنقر خارجي. */
```
