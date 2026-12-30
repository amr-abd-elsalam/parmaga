# Parmaga — دفتر الأدلة المعماري

## 0. المنطقة النشطة — تُقرأ أولًا وتُكتب من الأعلى

سلطة هذه المنطقة ونطاقها: هي أول ما يُقرأ من هذا الدفتر، وتحمل الحالة التشغيلية الراهنة وعقد التسليم النشط. كل قيد جديد يُدرج مباشرة تحت هذا العنوان فيصير أحدث ما فيها، ويهبط ما قبله نحو سطر حدّ الأرشيف. ولا يبقى هنا إلا عقد التسليم النشط وحده: بكتابة عقد جديد يصير سابقه منسوخًا فيُنقل حرفيًا إلى ما تحت تعليق حدّ الأرشيف في ذيل الملف، بلا حذف ولا تلخيص ولا إعادة صياغة. فلا تتراكم العقود هنا، ولا يُحذف منها شيء. أمر القراءة الافتتاحي المعتمد: `awk '/^<!-- حدّ الأرشيف/{exit} {print}' docs/ai/ARCHITECT_EVIDENCE_LEDGER.md | head -n 120`، ولا يُقرأ الدفتر كاملًا. وتعليق `<!-- حدّ الأرشيف` هو السلسلة الحاملة لحدّ القراءة بـRBE-10: لا يُغيَّر نصه ولا يُدرج مثله ثانيةً في الملف، وتفرّده مقيس بإصابة واحدة. وعنوان `### عقد التسليم النشط` لا يُغيَّر نصه أيضًا، وقد زال اعتماد حدّ القراءة عليه. والحدّ 120 سقف أمان لا حدّ قراءة: يُتحقق من المخرَج بعدّ العنوان في بداية السطر بأمر `awk '/^<!-- حدّ الأرشيف/{exit} {print}' docs/ai/ARCHITECT_EVIDENCE_LEDGER.md | grep -c '^### عقد التسليم النشط'`، فإن لم يعطِ 1 بالضبط، أو بلغ المخرَج 120 سطرًا، فهو مبتور أو منفلت ويوجب التوقف. وذكرُ `head -n 80` فيما دون هذا القيد من عقود منسوخة سجلٌّ تاريخي لأمر متقادم، لا تعارض قائم.

ما تحت سطر حدّ الأرشيف نص تاريخي بترتيبه الأصلي: لا يُحرَّر، ولا يُعاد ترتيبه، ولا يُنقل منه سطر إلى هنا، ولا يُنسخ منه نص إلى هنا. وكل إشارة اتجاهية فيه — «أعلاه» و«أدناه» و«في النهاية» و«البلوك التالي» وأرقام الأسطر — تُقرأ بالنسبة إلى موضعها داخل الأرشيف وحده، لا بالنسبة إلى هذه المنطقة. والإحالة إلى الأرشيف تكون بعنوان القسم وتاريخه لا برقم سطر.

ترتيب السلطة عند التعارض وفق PROJECT_VISION.md §13: تعليمات المالك المباشرة الحديثة، ثم الحالة الفعلية الحالية للمستودع، ثم PROJECT_VISION.md، ثم بروتوكول الدور الحالي، ثم دفتر الأدلة وعقده النشط، ثم وثائق المرحلة المعتمدة، ثم الافتراضات السابقة والاقتراحات غير المعتمدة. والأرشيف سجل تاريخي لا حالة راهنة. واختلاف HEAD عمّا هو مقيَّد يوجب إعادة التحقق مما يمكن أن يكون التغيير قد أبطله، لا إعادة المشروع من الصفر.

### عقد التسليم النشط — 2026-12-30 (SW-CSS-1230) — بصمة CSS واحدة في CRITICAL وPRECACHE، وحارس باسمه، وتوثيق يعود إلى الحالة الفعلية
النطاق والاعتماد: ملاحظات مراجع خارجي وصلت عبر المالك في القناة الرئيسية، وثلاثتها تحقّقت منّي على `main` وعلى الشجرة قبل الكتابة. التغيير في `sw.js` و`tools/publish_lesson.py` و`tests/test_service_worker_contract.py` و`README.md` وهذا الدفتر، وبصمة البناء في 24 صفحة و`sitemap.xml`. ولا تخطيط ولا نصّ ظاهر ولا وسم ولا CSS.
1. العيب مقيسًا: `CRITICAL` في `sw.js` كان يحمل `/assets/css/parmaga.css?v=08cb89bc` بينما `PRECACHE` والصفحات الـ24 تحمل `?v=5c064880`. والسبب أن `stamp_service_worker` كان يكتب `BUILD` و`PRECACHE` وحدهما. والأثر: التركيب يطلب الورقة مرتين بمفتاحين مختلفين، لأن سطر الترشيح `CRITICAL.indexOf(url) === -1` لا يطابق أبدًا، ويبقى مفتاح ميت في الكاش؛ ولا يفشل التركيب لأن المضيف يجيب 200 لأي استعلام.
2. التغيير: `stamp_critical(body, precache)` يكتب داخل `CRITICAL` مدخل CSS نفسه المأخوذ من `PRECACHE`، فلا يفترق الرقمان ولو حُرّر الملف بيد. وأُضيف في `service_worker_build()` تحييد بصمة CSS داخل `CRITICAL` عند حساب البصمة، وإلا اعتمدت البصمة على ناتجها السابق؛ وبقية أعضاء `CRITICAL` تبقى داخلة في الحساب فتغيّر عضويتها يغيّر البصمة. والبصمة من `5be5a45c` إلى `5500420f`، وثبتت على ثلاث تشغيلات متتالية للختم، و`CRITICAL` صار `?v=5c064880`، والصفحات الـ24 تحمل `data-sw-build="5500420f"` و`?v=5c064880` معًا.
3. الحارس: اختباران جديدان في `tests/test_service_worker_contract.py` — `test_critical_css_hash_matches_precache_and_every_page` يقارن بصمة CSS في `CRITICAL` ببصمة `PRECACHE` وببصمة الملف نفسه وببصمة كل صفحة من الـ24، ويفشل باسمه وبرسالة تحمل الرقمين؛ و`test_stamp_rewrites_the_css_entry_inside_critical` يثبت أن الختم نفسه يُصلح مدخلًا قديمًا ولا يُضيع عضوًا غير CSS. ولم يُخفَّف أي اختبار قائم: 421 ← 423.
4. التوثيق: `README.md` (423 اختبارًا، عشر أدوات، `lesson_schema.py` في الشجرة وفي التعداد، وصف عناوين الأقسام في صفحة الدرس، وإعادة ترميز مقاطع 1-4 الستة، وما تحمله عقدة `LearningResource` وما أُخرج منها، وجملة `CRITICAL` في فقرة عامل الخدمة)، وهذا العقد. والعقد السابق (SW-WEBP-1225) نُقل حرفيًّا إلى ما تحت حدّ الأرشيف، بلا حذف ولا تلخيص.

الحالة المقيسة عند كتابة هذا العقد: 423 اختبارًا تمر، و`verify_lesson` PASS (0 errors)، و`schema: OK (23 pages)`، و`sitemap: OK (23 URLs)`، وبصمة البناء `5500420f` في `sw.js` وفي الصفحات الـ24، و`CRITICAL` و`PRECACHE` والورقة على `5c064880`.

Unknown قائم: التحقق على `parmaga.com` بعد النشر لم يقع؛ لا اعتماد كتابة في هذه الجلسة، فالتغيير التزام على فرع وحزمة مُصدَّرة لمن يملك مسار الكتابة. وطلب التركيب مرتين للورقة يُقاس بعد النشر بقراءة `sw.js` المخدوم: بصمة واحدة في الموضعين، وقشرة `parmaga-shell-5500420f`، و200 لكل مسار في `PRECACHE`.

الخطوة التالية الواحدة وشروط التوقف: دمج هذا التغيير ونشره، ثم قراءة `/sw.js` المخدوم والتحقق من تساوي البصمتين ووجود القشرة الجديدة. التوقف عند فشل حارس، أو اختلاف المخدوم عن الشجرة، أو تغيّر `main` فوق `7241485`.

### قيد تشغيل — 2026-12-22 (AUD-1) — الشرح المسجل يحتاج `data-audio-base` في الصفحة

العارض لا يعرض الشرح المسجل إلا إذا حمل عنصر `[data-viewer-controls]` سمة `data-audio-base` بقيمة غير فارغة، وهي مسار مجلد صوت الدرس. و`tools/publish_lesson.py` لا يكتب هذه السمة في أي مسار، فالالتزام بها يدوي: كل درس يُضاف صوته يحتاج سطرًا واحدًا في صفحته، بالشكل نفسه المستخدم في بقية الدروس: `data-audio-base="/assets/lessons/<course>/<term>/<chapter>/<lesson>/audio/"`.

وإذا غابت السمة عملت الصفحة بلا صوت بلا خطأ في الـconsole وبلا طلب 404، وظهرت رسالة «لا يوجد شرح مسجل لهذا الدرس»، فالفشل صامت ولا يكشفه فحص محلي للصفحة وحدها. وفحص القبول بعد كل إضافة صوت: الصفحة المخدومة لا تحمل تلك الرسالة، والعارض يطلب `audio/manifest.json` ثم `audio/timeline-<lang>.json` ثم `audio/page-NNN-<lang>.mp3`.

والأصول تُخزَّن في حافة Cloudflare بترويسة `cache-control: max-age=14400`، بينما تُقدَّم صفحات HTML بوصفها DYNAMIC بلا تخزين حافيّ، فالصفحة تظهر محدَّثة فورًا بينما يبقى رسمها القديم لمن يطلب مسار الأصل نفسه حتى ينتهي مدخل الحافة أو يُعاد التحقق منه، والنشر الجديد لا يمسح الحافة. فمن يدمج إصلاحًا على أصل ثم يرى الرسم القديم لا يستنتج أن الدمج فشل: يقرأ `cf-cache-status` و`age` في ترويسة الاستجابة، ويعيد القراءة بعد انتهاء المدخل.

### تصحيح مؤرَّخ — 2026-12-22 (P-1) — إذن الأصول: لا حظر ولا إباحة عامة

هذه الفقرة تصحّح قراءة «إذن المالك القائم» في (T4-3-1) بقدر ما يتعلق بأصول SVG، ولا تعدّل نصًّا تاريخيًّا ولا عقدًا سابقًا. القاعدة السارية بعد تصحيحي اليوم: أصل SVG ليس محرَّمًا ولا مباحًا بصفة عامة؛ كل تعديل على أصل يحتاج كلمة المالك الصريحة في ذلك التعديل بعينه، ثم يُسجَّل في المنطقة النشطة ببصمة الأصل وانحراف العهدة الذي ينتج عنه. ولا تُكتب بصمة قائمة أصول لا نستطيع حسابها، ولا دفع إلى `parmaga-content`، ولا يُفتح الأرشيف.

والتصحيحان في هذا اليوم: (T4-3-1) عدّل كلمة في page-001 من 4-3، وهو التعديل الوحيد على أصل، وانحراف العهدة الناتج مسجَّل فيه. و(T3-WEB-1) لم يعدّل أي أصل: رسوم page-001 في 3-1 و3-2 كانت تكتب «الويب» صحيحة، والخطأ في `displayTitleAr` وحده، فلم تتحرك بصمة أصل ولا بصمة عهدة.

وشروط التوقف التي تُقرأ في (L4-3) و(L4-4) و(T3-WEB-1) — ومنها «تعديل أصل SVG» — هي شروط عقودها يوم كُتبت، لا وصف للحالة الراهنة، ولا تُقرأ كحظر مستمر. ومن يريد تعديل أصل بعد اليوم يقرأ هذه الفقرة و(T4-3-1): كلمة المالك أولًا، ثم التسجيل، ولا شيء غيرهما.
<!-- حدّ الأرشيف: كل ما يلي بترتيبه الأصلي ولا يُحرَّر -->

### عقد التسليم النشط — 2026-12-25 (SW-WEBP-1225) — صورة الإعلان بلا اتصال: المقاسات الثلاثة في القشرة، وwebp في المطابق، وبايتاتها في البصمة
النطاق والاعتماد: طلب المالك عبر القناة الرئيسية، بصورة إصلاحٍ لا إضافة: «صورة م. عمرو عبدالسلام في الرئيسة لا تعمل بلا اتصال؛ أصلحها وتأكد أن التحديث يصل». والتغيير في `sw.js` و`tools/publish_lesson.py` و`tests/test_service_worker_contract.py` و`tests/test_publish_lesson.py` و`docs/`، وبصمة البناء في 24 صفحة و`sitemap.xml`. ولا تخطيط ولا نصّ ولا وسم ظاهر.
1. العيب مقيسًا على `parmaga.com` قبل التغيير: `PRECACHE` 16 مسارًا ومن الصور ثلاث أيقونات وحدها، و`STATIC_RE` بلا `webp`، فالمقاس الذي يختاره المتصفح لا يُخزَّن وقت التشغيل. وبلا اتصال: صورة مكسورة من 15 في الرئيسة، و`naturalWidth` صفر، والمقاسات الثلاثة `ERR`.
2. التغيير: `SW_AD_IMAGES` بالمقاسات الثلاثة (768 و1080 و1536) في القشرة فصارت 19 مسارًا، و`webp` في `STATIC_RE`، وبايتات المقاسات الثلاثة في `service_worker_build()`. والـPNG الاحتياطي (793,347 بايت، 6.1 أضعاف الثلاثة) لا يُحمَّل مسبقًا، و`png` في المطابق تخزّنه وقت التشغيل في أول زيارة متصلة، وهو ما يحصل عليه متصفح لا يفهم WebP بلا اتصال.
3. البصمة من `fdc28a39` إلى `ef33d9d2`، و24 صفحة تحملها، و`sitemap.xml` أُعيد توليده بـ23 عنوانًا بتاريخ 2026-12-25. ومسار التحديث لم يُغيَّر لأنه كان صحيحًا: `skipWaiting` في `install`، و`clients.claim` في `activate`، وإعادة تحميل واحدة عند `controllerchange`. والقياس بمتصفح حقيقي: زيارة واحدة على الشجرة الجديدة نقلت المتحكم إلى `/sw.js?v=ef33d9d2` و`waiting` فارغ، وقشرة `fdc28a39` حُذفت، والقشرة الجديدة 20 مدخلًا.
4. سقف الـ60 م.ب لا يتحرك ولا صوت يُخرَج: المقاسات في قشرة البناء لا في كاش المحتوى، ولا تدخل `__audio-index__` ولا `totalTracked` ولا `sweep`. ثمنها 129,100 بايت في القشرة، والقشرة تُمسح كاملة عند كل بصمة.
5. التوثيق: `README.md` (شجرة `docs/decisions`، وفقرة عامل الخدمة، 417←421 اختبارًا، سطر `ADR-0033`)، و`docs/decisions/ADR-0033-amendment-1-ad-image-offline.md`، وهذا العقد. والعقد السابق (DOC-1225) نُقل حرفيًا إلى ما تحت حدّ الأرشيف، بلا حذف ولا تلخيص.

الحالة المقيسة عند كتابة هذا العقد: 421 اختبارًا تمر، و`verify_lesson` PASS (0 errors)، و`schema: OK (23 pages)`، و`sitemap: OK (23 URLs)`، و`git diff --check` نظيف، وبصمة البناء `ef33d9d2`.

Unknown قائم: متصفح بلا WebP (Safari 13 وأقدم) لم يُشغَّل، وحكمه في البند 2 من قراءة الكود لا من قياس. والتحقق على `parmaga.com` بعد النشر لم يقع: لا اعتماد كتابة في تكامل GitHub في هذه الجلسة، فالتغيير التزام محلي على فرع ورقعة مُصدَّرة لمن يملك مسار الكتابة. وهاتف حقيقي ما زال غير مقيس كما في `ADR-0033`.

الخطوة التالية الواحدة وشروط التوقف: فتح طلب الدمج ودمجه ثم النشر، ثم قراءة `/sw.js` المخدوم: البصمة `ef33d9d2`، و19 مسارًا في `PRECACHE` منها الثلاثة، و200 لكل مسار، وقشرة `parmaga-shell-ef33d9d2`. التوقف عند فشل حارس، أو اختلاف المخدوم عن الشجرة، أو تغيّر `main` فوق `9218ab6`، أو تجاوز المنطقة النشطة 119 سطرًا.

### عقد التسليم النشط — 2026-12-22 (DOC-SYNC-4) — مزامنة README مع الشرح المسجل وأعداد الاختبارات

النطاق: `README.md` وهذا الدفتر في حزمة واحدة وطلب دمج واحد (#146). لا كود ولا صفحة ولا أصل ولا workflow ولا ADR.

الدافع: README كان يصف موقعًا بلا صوت. لم يذكر الشرح المسجل في أي سطر من سطوره الـ269، فكان قارئه يستنتج أن الدروس صفحات ثابتة بعارض اختياري، وأن الأربعة عشر لا تنطق. وهو أكبر ما تغيّر في الموقع منذ آخر مزامنة له.

ما تغيّر فيه: فقرة في «الحالة الحالية» تصف الشرح المسجل بالأرقام المقيسة وتقول إن نص الصفحة والصوت نسختان مستقلتان تُفحص مطابقتهما ولا تُفترض؛ وسطر `audio/` في شجرة الملفات بمحتواه؛ وخطوة ثامنة في «نشر درس جديد» للصوت تصل في طلب مستقل، وفيها سمة `data-audio-base` التي لا يكتبها الناشر، وفشلها الصامت؛ وفحص قبول للصوت في «التحقق» على المسار العادي لا على قراءة متجاوزة للكاش.

وما صُحح فيه: «305 اختبارات في سبعة ملفات» صارت 343 اختبارًا في تسعة ملفات، وأُضيف الملفان الغائبان `test_board_rail_behaviour.py` و`test_lesson_geometry.py` إلى الشجرة وإلى التعداد التساعي بترتيب الشجرة؛ وقيد «صُححت «الويب» في الرئيسة وحدها» صار يذكر تصحيح `displayTitleAr` للدرسين 3-1 و3-2 في 2026-12-22؛ وسطر «لم يُفحص `parmaga-content`» صار يذكر أنه فُحص ويعطي النتيجة: التزامان ينتهيان عند `6bd7b723` في 2026-08-26، و422 لالتزامات العهدة المسجَّلة.

المقاس في هذه المزامنة، من الشجرة لا منقولًا: 343 اختبارًا في تسعة ملفات؛ و`README.md` 269 سطرًا قبل التعديل و277 بعده؛ و673 أصل SVG بعدد لكل درس يطابق ما تقوله الشجرة؛ و14 Manifest و14 ملف سياق و14 config و14 صفحة؛ و15 مدخلًا في `sitemap.xml`؛ والصوت: 14 مجلدًا و1346 ملف mp3 (673 عربية و673 إنجليزية) و14 `manifest.json` و14 خط زمن لكل لغة، وحجم ظاهري 275,821,589 بايت.

الأدلة (Confirmed locally): `python3 tools/verify_lesson.py .` «All checks passed for 14 publication candidate or candidates» ثم PASS بلا أخطاء؛ و`python3 -m unittest discover -s tests -p 'test_*.py'` «Ran 343 tests» ثم `OK`. ودُمج في `9192cbdb` (الطلب #146)، وحُذف الفرع بعد تأكيد الدمج.

Unknown قائم: «Gate A مسجَّل Required على main» بقي كما هو في README لأنه مصدره إعدادات المستودع وتأكيد المالك، ولا يُقاس من الشجرة. وحالة `parmaga-content` تُقرأ فجوة لا قياسًا، كما في (STATE) و(T4-3-1).

الخطوة التالية الوحيدة: صفحة سياسة الاستخدام وحقوق النشر وسطر التذييل في صفحات الدروس والرئيسة، في فرع وعقد مستقلين.

### عقد التسليم النشط — 2026-12-22 (T1-3-1) — تصحيح تسمية الغلاف في رسم page-001 من الدرس 1-3

النطاق والاعتماد: تصحيح تسمية واحدة في رسم page-001 من الدرس 1-3، برفع المالك للحماية عن هذا الملف وحده، مع ما يصير باطلًا بها ولا شيء غيره: الأصل والـconfig والـManifest والصفحة وهذا الدفتر. لا عارض ولا أداة ولا اختبار ولا صفحة أخرى.

الدافع: كتب الرسم تسميته العربية برقمي «3-1» وكتب تسميته الإنجليزية «Lesson 1-3»، ومحتوى الصفحة درس 1-3، فكان الغلاف وحده يخالف نفسه، والخطأ ظاهر على الصفحة المخدومة.

التنفيذ: تغيّر عنصر نص واحد في page-001.svg: الرقمان إلى «1-3» مع بقاء علامتي الاتجاه U+200E على الجانبين، وبقاء الاتجاه والمرساة والخط والحجم واللون، وبقاء حجم الملف 23082 بايتًا. وتبدّلت معه جملة النص في `index.html`، وبصمة الصفحة وحجمها في الـManifest، وجملة النص في الـconfig.

الأدلة (Confirmed locally): `python3 tools/verify_lesson.py .` «All checks passed for 14 publication candidate or candidates.» ثم `RESULT: PASS (0 errors)`، و`python3 -m unittest discover -s tests -p 'test_*.py'` «Ran 343 tests» ثم `OK`. والغلاف في العارض المحلي يقرأ «الدرس ‎1-3‎» في موضعه.

بصمات sha256 (Confirmed locally): page-001 `5e1a863d1c2e11344fd432299afbdc9bc158190cf18de74d5f3887413a13a89b` (23082 بايتًا)، و`index.html` `363e4ddb016f0a056dc0a7acf5ee2646c3db384ab2a747d875f24ddc0702b276` (78532)، والـManifest `1e05f6fcd0a90b1a35fa0b95332933ca582b9eab70127bd12e35363fb991ec8a` (47691)، والـconfig `35c2251239295928fd62101a5caddaa95986048a0cff1a17e113be9e9d010899` (84048). والعارض والأدوات والاختبارات لم تتغير.

العهدة: كتلة page-001 في `parmaga-content` عند التزام العهدة المسجَّل في عقد نشر هذا الدرس في الأرشيف ما زالت بالرقمين القديمين، فالصفحة المنشورة لا تطابق كتلة العهدة لهذه الصفحة حتى يُدفع التزام عهدة مقابل. ولم يُنفَّذ هنا: الكتابة تحت حدّ الأرشيف خارج الإذن القائم، والدفع إلى `parmaga-content` ممنوع في العقود المسجَّلة، ولا أداة في المستودع ولا في CI تحسب بصمة قائمة الأصول. فالفارق مسجَّل لا مخفي.

الفرع: `fix/lesson-1-3-caption`، وفيه دمج `main` ثم هذا الالتزام. ويفتح المالك الطلب ويدمجه بـ«Create a merge commit».

الخطوة التالية الواحدة: التحقق الحي بعد الدمج — بصمة `page-001.svg` المخدومة مقابل الشجرة، ولقطة الغلاف من الصفحة المخدومة.

شروط التوقف: تغيّر ملف خارج الأربعة وهذا الدفتر، أو فشل يخالف PASS و343 OK، أو مساس بالعارض أو الأدوات أو الاختبارات، أو محاولة كتابة في `parmaga-content`.

### عقد التسليم النشط — 2026-12-22 (T3-WEB-1) — تصحيح «تطبيقات الوب» إلى «تطبيقات الويب» في الدرسين 3-1 و3-2

النطاق والاعتماد: تصحيح كلمة في سلسلة نشر الدرسين 3-1 و3-2 بأمر المالك: الـconfig والـManifest وملفا السياق وصفحتا الدرسين في هذا الدفتر. لا أصل SVG ولا عارض ولا أداة ولا اختبار. وأصل التسمية الخاطئة `ADR-0017`، وبقي فيه كما كُتب مع سطر تعديل مؤرَّخ في ذيله.

التحقق من الفرض قبل التعديل: لا يحتوي أي ملف SVG في المستودع كلمة «الوب». رسم page-001 في 3-1 يكتب «البنية العامة» ثم «لتطبيقات الويب» في سطرين، ورسم page-001 في 3-2 يكتب «طرق اتصال تطبيقات الويب». فالخطأ في النصوص المشتقة من `displayTitleAr` وحدها، ولم يُعدَّل أصل، ولم تتحرك بصمة أصل ولا بصمة عهدة.

التنفيذ: في كل درس تغيّر `displayTitleAr` (3-1 «البنية العامة لتطبيقات الويب»، و3-2 «طرق الاتصال في تطبيقات الويب») وجملة الوصف في الـconfig والـManifest، ثم أُعيد التوليد بأمر render فتبدّلت خمسة مواضع في صفحة كل درس: `title` و`meta description` و`og:title` و`og:description` و`h1`، وتبدّل سطر «العنوان العربي» في ملف السياق. والالتزام الأول `10f2d4f64e2cdac81ba15ebacb033005fb7e14e6` بثمانية ملفات: صفحتا الدرسين وملفا سياقهما والـconfig والـManifest لكل درس. والالتزام الثاني على الفرع نفسه يضيف سطر التعديل في `ADR-0017` وهذا العقد.

الأدلة (Confirmed locally): `python3 tools/verify_lesson.py .` «All checks passed for 14 publication candidate or candidates.» ثم `RESULT: PASS (0 errors)`، و`python3 -m unittest discover -s tests -p 'test_*.py'` «Ran 343 tests» ثم `OK`. و`grep -rn` للكلمة بعد التصحيح لا يعيد شيئًا خارج `ADR-0017` وأرشيف هذا الدفتر.

بصمات sha256 (Confirmed locally): صفحة 3-1 `6eb54f5bb4f663dba37244f8caa5604a88ec7f2b91a43288c20ed88dadeba185` (72144 بايتًا)، وصفحة 3-2 `2f288834f57c1e06232a5c099916549f6b710bfdde7279cc92559f70ccf0f6e3` (75088)، وconfig 3-1 `7be08a2b19f9f77dc7c3275fe95b470172af9d4eebb003b5dd2d20ebbc54d136` (78421)، وconfig 3-2 `ef0a695de4450295476ef571f14a5a493bd7ef0a6cebf02e70b1dddf43ed03f2` (81584)، وManifest 3-1 `579c0258ef1eec9edb9c8374c2831bb262ffe294866a3be0f76c98a849f38101` (40321)، وManifest 3-2 `053e6368a8af3d3a8e1c34f43a6521063e6b78899c564509417230d0448e2395` (45008)، وسياق 3-1 `becfe3e438f1aa44a27b75a5e3e7f8cbdb06f5181faedcc06c3e71c64de7552a` (6044)، وسياق 3-2 `6b00c4882c3ce11b86f28a0be8688cab22cd9d3181bcf53220b7a11c096f34ad` (7063). والعارض والأدوات والاختبارات والأصول الـ76 لم تتغير.

Unknown قائم: سطر تسمية الوحدة الرابعة في `ADR-0017` يكتب «تصميم الوب والوسائط»، وهو خارج نطاق ما أمر به المالك هنا ولم يُعدَّل ولا يعود إلى الموقع. ولا يمسّ هذا العقد العهدة: لم يتغير أصل، فكتل `parmaga-content` للدرسين كما هي، ولا بصمة قائمة أصول جديدة ولا قيمة مخترعة.

الفرع: `fix/chapter-03-web-word` من `8392c0a4`، والتزامان: الأول للتصحيح (8 ملفات) والثاني لسطر التعديل وهذا العقد. ويفتح المالك الطلب ويدمجه بـ«Create a merge commit».

الخطوة التالية الواحدة: التحقق الحي بعد الدمج — بصمة صفحتي الدرسين المخدومتين مقابل الشجرة، ولقطة واحدة لكل درس تُظهر `h1`.

شروط التوقف: تغيّر HEAD عن `8392c0a4`، أو تغيّر أصل SVG أو أداة أو اختبار، أو ظهور الكلمة في ملف آخر، أو فشل يخالف PASS و343 OK، أو مساس بالعهدة.

### عقد التسليم النشط — 2026-12-22 (T4-3-1) — تصحيح الكلمة الأولى في عنوان رسم page-001 من الدرس 4-3

النطاق والاعتماد: كلمة واحدة في رسم page-001 من الدرس 4-3، بأمر المالك المنقول، مع ما يصير باطلًا بها ولا شيء غيره: الأصل و`index.html` وملف السياق والـconfig والـManifest وهذا الدفتر. لا تعديل للعارض ولا للأدوات ولا للاختبارات ولا لصفحة أخرى ولا لأصل آخر من الأصول الـ69.

الدافع: عنوان الدرس في الرئيسة والـconfig والـManifest «أساليب تقييم المواقع الإلكترونية»، ورسم page-001 كان بالكلمة الأولى «طرق»، وهو الاختلاف الذي أثبته عقد (L4-3) في الأرشيف وبقي يومها بموافقة المالك. أمر المالك الآن بتصحيح الرسم ليطابق، فرُفعت الحماية عن أصل SVG لهذه الصفحة بقدر هذه الكلمة وحدها.

التنفيذ: تغيّر عنصر نص واحد في page-001.svg: `tspan` واحد من «طرق تقييم المواقع» إلى «أساليب تقييم المواقع»، وبقي السطر الثاني «الإلكترونية» كما هو، وبقيت نهايات CRLF 370 سطرًا. ثم `python3 tools/publish_lesson.py render … --in-place`، فتبدّل في `index.html` نص الفقرة العربية وحدها (1 insertion و1 deletion)، وتبدّلت في جدول الحجوم في ملف السياق خانة page-001 وحدها، وصُحّحت في الـconfig والـManifest جملتان صارتا باطلتين: جملة الحجم المقيس (المجموع 1221104 بايت وأكبر ملف 27746 في page-001)، وجملة العنوان التي كانت تصف الاختلاف قائمًا.

القياس: 69 ملفًا، والمجموع 1221104 بايت بعد 1221098، والمتوسط 17697 بايت بالتقريب إلى الأدنى، وأصغر ملف 12756 بايت في page-044، وأكبر ملف 27746 بايت في page-001 بعد 27740.

العرض: صفحة 1 في العارض المحلي عند 1100×900، وقيس صندوق النص بأمر `getBBox` على عنصر `tspan` المصحَّح: x = 523.02 وعرضه 411.98 فيكون حرفه الأيمن 935.0 وهو موضع الإرساء، وداخل اللوحة الكحلية التي تبدأ عند x = 105 وعرضها 870. فالكلمة الأطول لا تقترب من حافة اللوحة، والسطر الثاني في موضعه، واللقطة تُظهر الكلمتين بوصلهما الصحيح.

الأدلة (Confirmed locally): `python3 tools/verify_lesson.py .` «All checks passed for 14 publication candidate or candidates.» ثم `RESULT: PASS (0 errors)`، و`python3 -m unittest discover -s tests -p 'test_*.py'` «Ran 343 tests» ثم `OK`.

بصمات sha256 (Confirmed locally): page-001.svg `209fcc4983433dbffd02d3380862dacf3d994fb9f198838963598fa8c6358f57`، والـconfig `b4de5e03e0635ffc1d1d55f313a17cfb06d8ea81ef8b861835456c8c3c7c8c96`، والـManifest `eef9792a2e1ad9a3aff478c97046005e95ca2721523cbab3c4e3a7bef3ba164b`، و`index.html` `b8eb5a7a9d3755b24dd37723d58101a8203716f2a218c1430c04301c45adb100`، والسياق `a548d06adf31520dd83d69a520b72bc898d5d9ed965ec5d94612fc74aab4ac97` (8489 بايتًا). والدفتر بعد هذه الكتابة 3331 سطرًا بنهايات CRLF. والعارض و`tools/verify_lesson.py` و`tools/publish_lesson.py` وملفا الاختبار لم تتغير عن بصماتها في (L4-3).

Unknown قائم في هذه الخطوة، وسببه مقيس: العهدة أولًا، كتلة page-001 في `parmaga-content` عند التزام العهدة المسجَّل في (L4-3) ما زالت بالكلمة القديمة، فالصفحة المنشورة لا تطابق كتلة العهدة لهذه الصفحة حتى يُدفع التزام عهدة مقابل؛ ولم يُنفَّذ هنا لأن الكتابة تحت حدّ الأرشيف خارج الإذن القائم، والدفع إلى `parmaga-content` ممنوع في العقود المسجَّلة، وكلاهما يحتاج كلمة المالك. وثانيًا البصمة `2445c4bef1d7668d` لقائمة الأصول سُجّلت في (L4-3) وناتجة عن `r43_build.py`، وهو غير موجود في بيئة التنفيذ هذه؛ ولا أداة في المستودع ولا في CI تحسبها: `tools/verify_lesson.py` يفحص شكل `custodyRepository` و`custodySnapshot` فقط، و`.github/workflows/verify-lessons.yml` لا يذكر العهدة إلا في تعليق يقول إنه لا يصل إليها. فلا بصمة جديدة مقيسة، ولا قيمة مخترعة. وثالثًا مستودع `parmaga-content` الذي يصل إليه اعتماد هذه البيئة فيه التزامان وينتهي عند `6bd7b723` بتاريخ 2026-08-26، ويعيد 422 لالتزام العهدة المسجَّل، فحالة العهدة التي تحرس 4-3 غير مرئية من هنا أصلًا.

إذن المالك القائم: كما هو في (L4-3) بلا تغيير. ورفعُ الحماية عن أصل SVG في هذا العقد مقصور على هذه الكلمة في هذه الصفحة، ولا يجيز تعديل أصل آخر ولا فتح الأرشيف ولا الدفع إلى `parmaga-content`.

الفرع: `fix/lesson-4-3-title` من `2e200257`، بالتزام واحد فيه 6 ملفات: الأصل والـconfig والـManifest والصفحة والسياق وهذا الدفتر. ويفتح المالك الطلب ويدمجه بـ«Create a merge commit».

الخطوة التالية الواحدة: كلمة المالك في مسألة العهدة — التزام مقابل في `parmaga-content` أو إبقاء الأرشيف كما هو وتسجيل الاختلاف — ثم الدمج والتحقق من الصفحة الحية ومقارنة بصمة `page-001.svg` المخدومة بالشجرة.

شروط التوقف: تغيّر HEAD عن `2e200257`، أو تغيّر ملف خارج الستة، أو فشل يخالف PASS و343 OK، أو تعديل أصل آخر أو صفحة أخرى، أو مساس بالعارض أو الأدوات أو الاختبارات، أو محاولة كتابة في `parmaga-content`.

### عقد التسليم النشط — 2026-11-23 (DOC-SYNC-3) — مزامنة README بعد #108 و#109

النطاق المعتمد من المالك: README.md وهذا الدفتر في حزمة واحدة وطلب دمج واحد. التصحيح يثبت وجود روابط التنقل بين الدروس ويحدّث عدد الاختبارات المقيس فقط. لا تعديل للكود أو الاختبارات أو أدوات النشر أو البروتوكولات، ولا يتضمن النطاق إذنًا بالالتزام أو الدفع أو فتح طلب دمج.

baseline الفحص: f884b21b3ea49bd6d2d4a1eab17211c869f31ef8 على main في WSL عند /mnt/i/parmaga، مطابق لمرجع origin/main المحلي. أثبت git --no-pager log --first-parent --oneline "$base"..main أن هذا الالتزام دمج #109، حيث base هو 6cf280ad81cddc4353f44b611d7925d5a8f43cc0. لم تُفحص حالة الفرع البعيد الحية. الفرع المحدد للمرحلة: docs/sync-readme-after-109.

دليل التنقل: أعاد git --no-pager diff --quiet "$base"..HEAD -- . ':(top,exclude)docs/ai/ARCHITECT_EVIDENCE_LEDGER.md' الرمز 0، فلم يظهر فرق خارج الدفتر عن baseline دليل DOC-SYNC-2. الروابط تتبع ترتيب #lessons في الرئيسية: السابق يمينًا، والرئيسية وسطًا، والتالي يسارًا؛ بلا سابق في أول درس أو تالٍ في آخره. لا يثبت ذلك أن all --in-place يعيد توليد الجيران.

دليل العدد: شغّل المالك PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_*.py' 2>&1 باستخدام Python 3.12.3. النتيجة Ran 305 tests in 33.818s ثم OK ورمز خروج 0، بلا حالات تخطٍّ مُبلَّغ عنها. بقي HEAD وحالة Git كما هما قبل التشغيل وبعده، بما فيها الملفات غير المتتبعة الموجودة مسبقًا داخل tests/__pycache__/ وtools/__pycache__/.

بصمة README.md قبل التعديل من Git: 81cff88cd8fc595bea87d05415982e4231a022af. بصمة ناتج README.md المقترح من معاينة git hash-object --stdin في الذاكرة، دون كتابة: 5eba7e21eeadd2a9b269ca58a5ac6fd092932278. نهايات أسطر الملفين في baseline هي CRLF.

حدود التحقق: لم يُعَد تشغيل أداة التحقق من الدروس أو Browser baseline، ولم يُفحص الموقع الحي. لا يتغير HEAD بمجرد تطبيق حزمة التعديل؛ يتغير بالالتزام، وهو خارج إذن هذه الحزمة.

الخطوة التالية الوحيدة — مراجعة الفرق الفعلي المحروس للملفين قبل طلب إذن stage. توقف عند تغير HEAD أو ظهور تغيير غير متوقع أو فشل أي حارس، دون تنظيف أو إصلاح تلقائي.

### عقد التسليم النشط — 2026-11-23 (DOC-SYNC-2) — مصالحة الدفتر بعد #107 و#108

النطاق: مصالحة هذا الدفتر وحده مع حالة المستودع، ونقل DOC-SYNC-1 حرفيًا إلى ذيل الأرشيف دون تحرير محتواه أو الأرشيف القائم. لا تعديل لـREADME أو الموقع أو أدوات النشر أو الاختبارات. لا يتضمن النطاق إذنًا بالالتزام أو الدفع أو فتح طلب دمج.

baseline: أعاد المالك التحقق في WSL عند /mnt/i/parmaga من تطابق main ومرجع origin/main المحلي عند 6cf280ad81cddc4353f44b611d7925d5a8f43cc0، ومن عدم وجود تغييرات متتبعة؛ ظهر فقط tests/__pycache__/ وtools/__pycache__/ الموجودان مسبقًا. لم يُنفَّذ fetch في فحص خط الأساس. الفرع المقترح لهذه المصالحة: docs/reconcile-ledger-after-108.

إغلاق #107: دُمج في d1e46795e1a087c4c4bdfe6c3c316fb5216ebee1 في 2026-11-17، وأبواه 64ac8495d8026d773b3292141ee7483d621c448d وff13fb65ec2689c9bebdede01fe324be9394d2bb. أثبت git diff --name-status عن الأب الأول أن النطاق كان README.md وهذا الدفتر فقط، وأثبت git log -1 --format='%H%nParents: %P%nCommit date: %cI%n%s' HEAD -- docs/ai/ARCHITECT_EVIDENCE_LEDGER.md أن ff13fb65 هو آخر التزام غيّر الدفتر عند baseline. استكمال #107 لم يعد عملًا معلقًا؛ يبقى وصفه السابق سجلًا تاريخيًا في DOC-SYNC-1.

تنفيذ #108: دُمج في 6cf280ad81cddc4353f44b611d7925d5a8f43cc0 في 2026-11-18، وأبواه d1e46795e1a087c4c4bdfe6c3c316fb5216ebee1 وfcd2d2c989828798dca135f4084879f229b5071e. أثبت git diff --name-status وgit diff --shortstat عن الأب الأول تغيير 18 ملفًا، بـ314 إضافة و15 حذفًا: 14 صفحة درس، وassets/css/parmaga.css، وtools/publish_lesson.py، وtools/templates/lesson-page.html.tmpl، وtests/test_publish_lesson.py. لم تتغير الرئيسية أو أصول SVG أو ملفات config أو Manifest أو السياق في هذا الدمج. زامن المالك main محليًا بـff-only، وحذف فرع المرحلة محليًا وبعيدًا وفق المخرجات التي أرسلها.

التنقل: الروابط تتبع ترتيب الدروس المنشورة في #lessons من الرئيسية. السابق يمينًا وسهمه قبل النص، والرئيسية في الوسط، والتالي يسارًا وسهمه بعد النص؛ بلا أرقام. لا سابق في 1-1 ولا تالٍ في 4-4. أثبتت مقارنة التوليد التي أرسلها المالك أن فروق الصفحات الـ14 محصورة في التذييل مع حفظ CRLF، وأن الحصيلة 13 سابقًا و13 تاليًا و14 للرئيسية، وأن تعديل موضع سهم التالي أبقى الصفحة الأخيرة مطابقة لنسختها قبل تعديل السهم.

حدّ الناشر: أظهرت مقتطفات المالك من tools/publish_lesson.py أن published_lesson_paths تقرأ #lessons وتتحقق من المسارات والترتيب والوجهات، وأن build_html يستخدمها لتوليد التذييل. لم يتغير تسلسل render ثم patch ثم verify داخل cmd_all؛ لا يعيد all --in-place توليد الجيران. عند تغير قائمة المنشور، تُعاد صراحةً توليد الصفحات المتأثرة بعد تحديث الرئيسية، مع فحص الفرق قبل النسخ.

حدّ الاختبارات: أظهرت مقتطفات tests/test_publish_lesson.py أن اختبار المطابقة يفحص التذييلات المنشورة، وأن الحالة المعزولة عند إضافة رابط تكشف التقادم في الدرس الجديد والجارين. يعيد الاختبار بناء تذييلات حالته المعزولة ليثبت زوال التقادم؛ لا يثبت إصلاحًا تلقائيًا ولا يمثل نشر درس فعليًا.

الأدلة المحلية بعد دمج #108: أرسل المالك عند 6cf280ad مخرج python3 -m unittest discover -s tests -p 'test_*.py' وفيه Ran 305 tests in 33.611s ثم OK، ومخرج python3 tools/verify_lesson.py . وفيه تحقق 14 مرشح نشر وRESULT: PASS (0 errors). لم يُعَد تشغيلهما أثناء إعداد المصالحة. نتيجة 302 اختبار في DOC-SYNC-1 تخص تشغيل 2026-11-17 وتبقى كما هي.

CI من مخرجات المالك، لا من إعادة فحص في المصالحة: أبلغ بنجاح فحصَي PR #108. سجل Browser baseline بعد الدمج، run 44384091995، يخص الدرس 1-1؛ أظهر 49 مرجع SVG وBASELINE: PASS (0 blocking failures)، وأنتج PNG وPDF بوصفهما مخرجين فقط. لا يثبت إنتاجهما مراجعة التذييل أو الطباعة بصريًا.

حدود التحقق: راجع المالك الواجهة وأرسل لقطات أثناء التنفيذ وأفاد بأنها تعمل كما خُطط لها. لا يوجد في أدلة المصالحة تقرير منفصل يثبت كلًّا من اللمس أو ترتيب التركيز أو التنقل دون JavaScript أو الروابط العميقة أو معاينة الطباعة. فحص Reduced Motion وغيره من شكوك الكود مسار منفصل؛ لا يُصنَّف هنا كود على أنه ميت ولا يُعتمد إصلاح أو حذف.

الخطوة التالية الوحيدة — بانتظار الاعتماد: مراجعة الفرق المحروس لهذه المصالحة. لا توجد مهمة منتج جديدة معتمدة. توقف عند تغيّر HEAD أو ظهور تغيير محلي غير متوقع أو فشل حارس؛ لا تنظف الشجرة ولا توسع النطاق.


## 1. الغرض والسلطة

هذا الدفتر عقد الاستئناف بين النماذج، ومصدر الحالة التشغيلية الحالية للمشروع.

- هو المرجع الأول الذي يُقرأ قبل أي ملف آخر في بداية أي جلسة معمارية أو تنفيذية.
- لا يحل محل `PROJECT_VISION.md` ولا محل ADRs، ولا يغيّر قرارًا معماريًا معتمدًا.
- يمنع إعادة إثبات الحقائق المسجَّلة فيه ما لم يوجد دليل على تغيّر الـbaseline.
- يجب تحديثه عند إغلاق كل مرحلة، وفي أي handoff معماري.
- عند تعارضه مع ADR أو `PROJECT_VISION.md`، يسود مصدر الحقيقة الأعلى، ثم يُصحَّح الدفتر.

الدفتر وثيقة تشغيلية دائمة، لا سجل ملاحظات حر. لا يُكتب فيه إلا ما تحقق بأمر فعلي أو ورد نصًا من مالك المشروع.

---

## 2. Baseline الحالي

```text
Repository: /mnt/i/parmaga
Branch: main
HEAD at phase approval: fb5e09034b1a852d9cc6e3eaeb0d17fc8efa6cc2
Expected initial tree state: clean
HEAD at Phase 0 content commit: acfc10ef51476640cfd3a17d54f7e7d04e9d0d0d
HEAD at Phase 0 closing commit: e808ec155ced11e08dd21cf1eaf740cbce189416
HEAD at Phase 1 approval: e808ec155ced11e08dd21cf1eaf740cbce189416
HEAD at Phase 1 closing commit: f2734b551cecf31c8431bfbcc1d6038e343103ae
HEAD at Phase 2 implementation commit: 0de5f31127bff85fa6fab1fdecda10b7f0c15382
HEAD at Phase 2 merge commit (PR #1): 6783a8373b4fafe59d8b1706bede3c5c5e9990b3
HEAD at Phase 3 implementation commit: c03fa8e8b893da1d711b01bb64517d96e0c0e503
HEAD at Phase 3 merge commit (PR #2): 48ecb877d16252eeb2b864ed396b7270d49aca5b
Phase 3 merge parents: 6783a8373b4fafe59d8b1706bede3c5c5e9990b3 + c03fa8e8b893da1d711b01bb64517d96e0c0e503
Baseline HEAD at Phase 3 Closeout approval: 48ecb877d16252eeb2b864ed396b7270d49aca5b
Baseline tree state: clean — main = origin/main
HEAD at Phase 3 Closeout implementation commit: 99b0d2a85ea30c3a781d8bf7134d5d6ab76f0cfa
HEAD at Phase 3 Closeout merge commit (PR #3): d40d3b842143e607a06c71bd8c6dbd25677ab74b
Baseline HEAD at Phase 4 approval: c29a6b1ab2559d36438e1be96e200c56182e066c
Baseline tree state at Phase 4 approval: clean — main = origin/main، والفرع المحلي الوحيد main
Previous phase: Phase 3 — Closeout Reconciliation (Closed — 2026-08-29، مدموجة في d40d3b8)
HEAD at Phase 4 implementation commit: dd32b51828f521984cc6be98d918a15240afe7ef
HEAD at Phase 4 merge commit (PR #4): 1fdbfa791de9df2f18480c12fadb573a2d2400be
Phase 4 merge parents: c29a6b1ab2559d36438e1be96e200c56182e066c + dd32b51828f521984cc6be98d918a15240afe7ef
Phase 4 status: Closed — 2026-08-29 (مدموجة في 1fdbfa7)
Baseline HEAD at Phase 5 approval: 8324aa083993294095e69f7662713e42a5f85e8e
HEAD at Phase 5 implementation commit: f7e1f4672541a7d060ef7a377191ec8e063ca730
HEAD at Phase 5 merge commit (PR #6): cf41d264216cc952c0ee41770274757a284a0ccc
Phase 5 merge parents: 8324aa083993294095e69f7662713e42a5f85e8e + f7e1f4672541a7d060ef7a377191ec8e063ca730
Baseline HEAD at Phase 5 Closeout approval: cf41d264216cc952c0ee41770274757a284a0ccc
Baseline tree state at Phase 5 Closeout approval: clean — main = origin/main، ولا ملفات غير متعقَّبة
Baseline HEAD at Phase 6 approval: 6ebe8f52116860ed85eec1818184d0a59d7493b9
HEAD at Phase 6 merge commit (PR #8): 398485d579fc024e737be2376ce65b2125e84616
Baseline HEAD at Phase 6.1 approval: 398485d579fc024e737be2376ce65b2125e84616
HEAD at Phase 6.1 fix merge commit (PR #10): 61a72c3
HEAD at Phase 6.1 ADR-0009 merge commit (PR #9): c7fb02e0d77930c3e9ae9bbeb762a52a4e9defcf
Current approved phase: Phase 6.1 — إصلاح امتثال بعد مراجعة UX/UI
Current phase status: Closed — الإصلاح مدموج وADR-0009 معتمد، وبنود الفحص اليدوي مفتوحة
HEAD at Phase 6.2 merge commit (PR #13): efade0c38f682134aa3b2a1810eeba401c5cb127
Phase 6.2 merge parents: 2a2b79d2610d4d30a6ed7099cae7763196648fd2 + 9e385232a06a73bd6176bc90c86a913d8065fb53
Phase 6.2 status: Closed — 2026-09-01 (مدموجة في efade0c)
Baseline HEAD at Phase 7 approval: efade0c38f682134aa3b2a1810eeba401c5cb127
Baseline tree state at Phase 7 approval: dirty — تعديل parmaga.css وملف ADR-0011 غير متعقَّب، طُبِّقا على main ثم نُقلا إلى فرع قبل أي التزام
HEAD at Phase 7 implementation commit: b845baede67f2c3b101972698942bba3c3372840
HEAD at Phase 7 merge commit (PR #14): 1ca43c1348341deb67c0a9c78e587a35038d2508
Phase 7 merge parents: efade0c38f682134aa3b2a1810eeba401c5cb127 + b845baede67f2c3b101972698942bba3c3372840
Phase 7 merged baseline: 1ca43c1348341deb67c0a9c78e587a35038d2508
Phase 7 Gate A run on PR #14 head b845bae: 33467915910 — event pull_request، conclusion success
Phase 7 Gate A run on main 1ca43c1: 33467942178 — event push، conclusion success
Phase 7 status: Closed — 2026-09-02 (مدموجة في 1ca43c1)
Current approved phase: Phase 7 — عقد الطباعة (ADR-0011) — Closed
Next phase: لا مرحلة تالية محجوزة — المرحلة 8 (الهوية والمشاركة والسيو) لا تُفتح إلا باعتماد مالك مستقل، ولا يُحجز لها رقم ADR
Baseline HEAD at Phase 7.1 ADR approval: f1ca028e141b57684cce45c326a810f529072ac6
Baseline tree state at Phase 7.1 ADR approval: clean — main = origin/main، ومخرج git status --porcelain فارغ
Current approved phase: Phase 7.1 — ADR-0012 (قرار فقط، بلا إذن تنفيذ)
Phase 7.1 ADR: ADR-0012-full-view-default-and-unified-floating-controls.md — Accepted 2026-09-02، وأعلى رقم قبله ADR-0011
Baseline HEAD at Phase 7 Closeout reconciliation: 1ca43c1348341deb67c0a9c78e587a35038d2508
Baseline tree state at Phase 7 Closeout reconciliation: clean — main = origin/main، ومخرج git status --porcelain فارغ
HEAD at Phase 7.1 ADR merge commit (PR #16): fe9f9cfe25e91f82964d0059147d53f6beca5b87
HEAD at Phase 7.1 implementation commit: e640f1ae03f5493c22df91013ab3b7dfbacd8dd8
HEAD at Phase 7.1 merge commit (PR #17): f9df9df4697bf407f1c3028c792cdf9e9d7994b8
Phase 7.1 merge parents: fe9f9cfe25e91f82964d0059147d53f6beca5b87 + e640f1ae03f5493c22df91013ab3b7dfbacd8dd8
Phase 7.1 merged baseline: f9df9df4697bf407f1c3028c792cdf9e9d7994b8
Phase 7.1 Gate A run on PR #17 head e640f1a: 33613351199 — event pull_request، conclusion success
Phase 7.1 Gate A run on main f9df9df: 33613399178 — event push، conclusion success
Phase 7.1 status: Closed — 2026-09-03 (مدموجة في f9df9df)
Baseline HEAD at Phase 7.1 Closeout reconciliation: f9df9df4697bf407f1c3028c792cdf9e9d7994b8
Baseline tree state at Phase 7.1 Closeout reconciliation: clean — main = origin/main، ومخرج git status --porcelain فارغ
Current approved phase: Phase 7.1 — تنفيذ ADR-0012 — Closed
HEAD at Phase 7.1 Closeout merge commit (PR #18): 34e65716fb4ad9ba0a063efc480e8539895196cf
Phase 7.1 Closeout merge parents: f9df9df4697bf407f1c3028c792cdf9e9d7994b8 + 5617088ef3ab428635e52a0242f8593ad679e13e
Baseline HEAD at Phase 7.2 approval: 34e65716fb4ad9ba0a063efc480e8539895196cf
Baseline tree state at Phase 7.2 approval: clean — main = origin/main، ومخرج git status --porcelain فارغ بعد تحديث stat cache
Current approved phase: Phase 7.2 — امتثال عقد العارض وبدء الحركة بإيماءة واحدة وتعليق مهلة الخمول
Current phase status: In Progress — ADR-0013 Accepted، وتسليم القرار وحده مأذون؛ التنفيذ غير مأذون
Phase 7.2 ADR: ADR-0013-viewer-conformance-and-single-gesture-motion.md — Accepted 2026-09-03، وأعلى رقم قبله ADR-0012
Phase 7.2 implementation commit: 01f3d6ad39dcb6cadcad8caff353dac7b8ca4f1c
Phase 7.2 ledger commit: 70f345303ff10c1bc086767a9de3f35ecbdcad4c
Phase 7.2 merge parents: 4f7e8c361874960b0934ab4f30f09f050e1e7fad + 70f345303ff10c1bc086767a9de3f35ecbdcad4c
Phase 7.2 merged baseline: 0f6cb3cde89e5ddbec5673d6016932460ae081f1
Phase 7.2 Gate A run on PR #20 head 70f3453: 33897875834 — event pull_request، conclusion success
Phase 7.2 Gate A run on main 0f6cb3c: 33897910289 — event push، conclusion success
Phase 7.2 status: Closed — 2026-09-04 (مدموجة في 0f6cb3c)
Current approved phase: Phase 7.2 — تنفيذ ADR-0013 — Closed
Current phase status: Closed — 2026-09-04، ولا مرحلة تالية مفتوحة ولا رقم ADR محجوز
Baseline HEAD at Phase 7.2 Closeout reconciliation: 0f6cb3cde89e5ddbec5673d6016932460ae081f1
Baseline tree state at Phase 7.2 Closeout reconciliation: clean — main = origin/main
Phase 7.3 ADR: ADR-0014-viewer-control-affordance.md — Accepted 2026-09-05، وأعلى رقم قبله ADR-0013
Baseline HEAD at Phase 7.3 approval: db3866b8cdc9a0458056e2d105f979db5df50967
Baseline tree state at Phase 7.3 approval: clean — main = origin/main
Phase 7.3 implementation commit: b360a8f2d1ae5d11320c458fe44e59e930232414
Phase 7.3 merge parents: db3866b8cdc9a0458056e2d105f979db5df50967 + b360a8f2d1ae5d11320c458fe44e59e930232414
Phase 7.3 merged baseline: 76a9f03e15458d00c614ef97c82cb3ba73aa64c2
Phase 7.3 Gate A run on PR #22 head b360a8f: 33970771778 — event pull_request، conclusion success
Phase 7.3 Gate A run on main 76a9f03: 33970813066 — event push، conclusion success
Phase 7.3 status: Closed — 2026-09-05 (مدموجة في 76a9f03)
Current approved phase: Phase 7.3 — تنفيذ ADR-0014 — Closed
Current phase status: Closed — 2026-09-05، ولا مرحلة تالية مفتوحة ولا رقم ADR محجوز
Baseline HEAD at Phase 7.3 Closeout reconciliation: 76a9f03e15458d00c614ef97c82cb3ba73aa64c2
Baseline tree state at Phase 7.3 Closeout reconciliation: clean — main = origin/main
Phase 7.4 scope: نقل AI_ARCHITECT_PROTOCOL.md وAI_EXECUTOR_PROTOCOL.md إلى docs/ai/ وضبط المراجع — بلا ADR
Baseline HEAD at Phase 7.4 approval: 5607bb1948a7dc05c8b4896588a65fcfa3b927e5
Baseline tree state at Phase 7.4 approval: clean — main = origin/main
Phase 7.4 part 1 implementation commit: 0103aa85cf2f01712b7d8d635cdcf8ab120e53d6
Phase 7.4 part 1 merge parents: 5607bb1948a7dc05c8b4896588a65fcfa3b927e5 + 0103aa85cf2f01712b7d8d635cdcf8ab120e53d6
Phase 7.4 part 1 merged baseline: bed266ac81cac17685670bc8ab283aad44d5500f
Phase 7.4 part 1 Gate A run on PR #24 head 0103aa8: 34012116341 — event pull_request، conclusion success
Phase 7.4 part 1 Gate A run on main bed266a: 34012133424 — event push، conclusion success
Phase 7.4 part 2 implementation commit: 2163af58a3387c8d5f494ae7bbf02cae5dd46193
Phase 7.4 part 2 merge parents: bed266ac81cac17685670bc8ab283aad44d5500f + 2163af58a3387c8d5f494ae7bbf02cae5dd46193
Phase 7.4 part 2 merged baseline: 39875ec0f36670c4a88a8a3439af79cb3d22cd3e
Phase 7.4 part 2 merged tree: ebeabb1e1ee41fc84efe22c28f256f7b6d6102f5
Phase 7.4 part 2 Gate A run on PR #25 head 2163af5: 34012639707 — event pull_request، conclusion success
Phase 7.4 part 2 Gate A run on main 39875ec: 34012658726 — event push، conclusion success
Phase 7.4 status: Closed — 2026-09-06 (مدموجة على دفعتين في bed266a و39875ec)
Current approved phase: Phase 7.4 — نقل البروتوكولين وضبط المراجع — Closed
Current phase status: Closed — 2026-09-06، ولا مرحلة تالية مفتوحة ولا رقم ADR محجوز
Baseline HEAD at Phase 7.4 Closeout reconciliation: 39875ec0f36670c4a88a8a3439af79cb3d22cd3e
Baseline tree state at Phase 7.4 Closeout reconciliation: clean — main = origin/main
Phase ADR-0019 decision implementation commit: 3e00ec67dcc01731c24447f69274195519d87abf
Phase ADR-0019 decision merge parents: d011f68e0d3d74360d5fc2d1e2f25f1993cad044 + 3e00ec67dcc01731c24447f69274195519d87abf
Phase ADR-0019 decision merged baseline: 60a37480515235ad4dac8693466ef4a70be1b4a6 via PR #34
Phase ADR-0019 decision merged tree: 5eb68c20e5bab33ab611035a61874e9209e5bdc1 — مطابقة لشجرة implementation commit
Phase ADR-0019 decision status: Closed — 2026-09-11
قيد تصحيح — 2026-09-13: سطرا Current approved phase وCurrent phase status أعلاه يصفان آخر baseline للمرحلة 7.4، ولا يمثلان الحالة الراهنة بعد دمج ADR-0019. يبقيان سجلًا تاريخيًا، وتُقرأ الأسطر التالية بوصفها الحالة الأحدث.
Current approved phase: ADR-0019 decision — Closed
Current phase status: Awaiting Approval — تنفيذ واجهة Install Promotion يحتاج إذن مالك مستقلًا ولم يبدأ
Baseline HEAD at ADR-0019 post-merge reconciliation: 60a37480515235ad4dac8693466ef4a70be1b4a6
Baseline tree state at ADR-0019 post-merge reconciliation: clean — main = local origin/main tracking ref; live remote state Unknown
```

حالة الشجرة عند اعتماد المرحلة أُثبتت بالأمر `git status --short --branch`، ومخرجه سطر الفرع وحده دون أي سطر حالة.

حالة الشجرة قبل الـstaging أُثبتت بالأمر `git status --short`، ومخرجه ثلاثة مسارات فقط لا رابع لها. أثر الـcommit وأدلة ما بعده مقيَّدة في §8.

SHA الخاص بـcommit الإغلاق لا يُكتب هنا مسبقًا؛ يُقيَّد في §8 بعد تنفيذه فعليًا.

### عرف نهايات الأسطر وأمر الفحص المعتمد

كان توصيف المستودع عند القياس الأول أنه CRLF بالكامل، بناءً على خمسة ملفات كانت النسبة فيها 100%. القياس عند baseline المرحلة 7.2 أثبت أن التوصيف لا يصلح تعميمًا راهنًا: README والدفتر وADR-0012 ملفات CRLF، بينما خمسة ملفات أخرى مقيسة — منها `.gitattributes` وADR-0010 — ملتزمة بصيغة LF. فالمستودع مختلط النهايات، ويُحفظ عرف كل ملف كما هو بلا تطبيع شامل. و`core.autocrlf` و`core.eol` و`core.whitespace` غير مضبوطة في البيئة المقيسة.

يترتب على ذلك أن `git diff --check` بالإعداد الافتراضي يبلّغ `trailing whitespace` عن **كل** سطر مضاف، لأنه يعدّ CR في نهاية السطر مسافة زائدة. هذا إنذار كاذب بنيوي، لا عيب في المحتوى.

أمر الفحص المعتمد في هذا المستودع، وهو وحده الذي يصلح معيار قبول:

```text
git -c core.whitespace=cr-at-eol diff --check <base> <head>
```

لا يجوز علاج هذا الإنذار بتحويل الملفات إلى LF ولا بإضافة `* text=auto`، فذلك ما رفضه `ADR-0005` في بديله التاسع صراحةً.

---

## 3. القرارات المعتمدة حرفيًا

هذه نصوص مالك المشروع كما وردت. لا تُعاد صياغتها ولا تُحوَّل إلى افتراضات.

> الأصول ستُنسخ إلى parmaga للنشر.

> مستودع العهدة يبقى مصدر الأصل والإثبات، لا مسار تقديم.

> لا وصول من CI إلى مستودع العهدة الخاص.

> دور مستودع العهدة بعد النشر — مصدر يستمر التزامن معه.

> النشر الأول يقتصر على هذا الدرس.

> ابدأ بالنسخ اليدوي لهذا الدرس الواحد مع تحقق آلي صارم.

> الأتمتة تُصمَّم بعد مشاهدة الخطوة كاملة مرة واحدة على الأقل.

> GitHub Pages يبقى على Deploy from a branch.

> البوابة لا تُفعّل قبل أن تثبت صلاحيتها، والنشر لا ينتظر اكتمال البوابة.

> موافق على المرحلة 0 مع توثيق المراحل التالية كمراحل يجب أن تتابع هذه المرحلة وهكذا.

> (ج): og:image صورة موقع واحدة ثابتة.

> أعطيت الإذن: الإغلاق التوثيقي، وتصحيح نص §6، وفتح المرحلة 7

> **أوافق تماما على ماتم تنفيذه و هو الوضع الحالى قلم واحد يظهر ويختفى - هذا حقا كافى جدا** ولابد أن نغلق هذه النقطة تماما

> **تم تأكيدى لذلك ويعمل ذلك فى كل الحالات حتى أنظمة ios** ولابد أن نغلق هذه النقطة تماما

> **الـ Favicon ثابت على كامل الموقع حيث هذه هى الهوية الموحدة لكل مشاريعى وليس المشروع الحالي فقط - فاللتزام بالـ asset الموجودة ليس مجالا للمناقشة لاحقا**

> **وافقت قديما على مدة الـ ثمان ثواني ظنا منى أن النموذج المنفذ يفترض ذلك (أنها مدة من اخر تفاعل مع المستخدم للزر وهذه مدة كبيرة على ظهور أزرار كان ممكن تلخيصها لخمس ثوانى و المدة الباقية للمعالجة الداخلية - وهذا مااكتشفت عدم تواجده أثناء تعاملى مع الدرس فعليا**

> **أؤكد أن تغييرات نهايات الأسطر الخمسة غير مقصودة، وأعتمد استعادتها حرفيًا من HEAD. وأعتمد فتح المرحلة 7.2 وإصدار ADR-0013 مستقل يعدّل ADR-0012 وفق البنود الأربعة في عقد التسليم.**

> **هيا بنا تعنى الإذن يا هندسه**

> **محتاج أمر الرفع و التايتل و الوصف للـ pr**

---

## 4. سلسلة الثقة

```text
محليًا: manifest ≡ العهدة عند اللقطة المثبتة.
في CI: المنشور ≡ manifest.
بالتعدي: المنشور ≡ العهدة المثبتة.
```

القيود الملزمة:

- CI لا يصل إلى مستودع العهدة الخاص بأي حال.
- قابلية وصول لقطة العهدة تُثبت محليًا قبل تثبيتها في manifest.
- manifest لا يجوز أن يشير إلى لقطة ميتة.
- اللقطة المعتمدة حاليًا من التكليف: `6bd7b72303be65404915c85ef8e2239b6e0a7e4c`.
- المرجع الميت السابق `7f0daba…` ممنوع استخدامه في أي manifest أو وثيقة أو أمر.

---

## 5. خارطة المراحل الملزمة

خارطة المراحل توثيق لترتيب العمل، وليست إذنًا بتنفيذ أي مرحلة لم تُعتمد صراحةً.

### المرحلة 0 — إغلاق فقدان السياق

- إنشاء دفتر الأدلة.
- تعديل بروتوكولي المعماري والمنفذ.
- جعل القراءة الموجهة وعقد التسليم إلزاميين.
- لا تحتاج ADR.
- لا تنفذ أي عمل نشر أو تحقق من المحتوى.

### المرحلة 1 — ADR-0006

يقرر فقط:

- مسار نشر الأصول داخل `parmaga`.
- أداة التحقق الرسمية.
- تثبيت مستودع العهدة ولقطته داخل manifest.
- حدود النسخ من ADR-0005.
- ما يبقى من ADR-0005 دون تغيير.
- منع وصول CI إلى العهدة.
- الحفاظ على Pages بوضع Deploy from a branch.

لا يبدأ قبل إغلاق المرحلة 0 واعتماد الانتقال.

### المرحلة 2 — أداة التحقق وGate A

- تنفيذ واحد ببايثون والمكتبة القياسية فقط.
- الاستدعاء المحلي وGitHub Actions متطابق.
- لا يتكرر منطق التحقق في YAML أو heredoc.
- إزالة منطق الجرد التنفيذي المكرر من `CONTENT_INTAKE.md`.
- إنشاء workflow للتحقق فقط.
- workflow لا ينشر Pages ولا يصل إلى العهدة.
- Gate A في هذه المرحلة إشارة تحقق، وليست حماية دمج إلزامية بعد.

شرط البدء: قبول ADR-0006 — استوفي.

الحالة: أُغلقت. implementation commit هو 0de5f31، وmerge commit هو 6783a83 عبر PR #1.

### المرحلة 3 — النشر الأول

- درس واحد فقط.
- نسخ يدوي لـ22 ملف SVG.
- التحقق من `.gitattributes` وتطبيع الأسطر قبل النسخ.
- تثبيت لقطة العهدة في manifest.
- تشغيل أداة التحقق محليًا.
- فتح PR حقيقي.
- نجاح Gate A.
- الدمج والنشر من الفرع.
- لا أتمتة لنسخ الأصول في هذه المرحلة.

شرط البدء: نجاح المرحلة 2 — استوفي.

الحالة: أُغلقت. implementation commit هو c03fa8e، وmerge commit هو 48ecb87 عبر PR #2، وأبواه 6783a83 و c03fa8e.

نُفِّذ النطاق الأضيق المقرر في §9: نشر أصول الدرس والتحقق منها بأداة التحقق وGate A، دون إنشاء صفحة HTML للدرس ودون viewer. ولذلك بقي الرابط الدائم للدرس على 404، وهو سلوك متوقع في نطاق المرحلة 3 لا إخفاق.

قيد نطاق زمني — 2026-08-30: عبارة بقاء الرابط على 404 صحيحة لنطاق المرحلة 3 وحده، وهي الآن `Superseded` بوصفها حالة راهنة. أنشأت المرحلة 5 صفحة الدرس ودُمجت في cf41d264، وصار الرابط الدائم يعيد HTTP 200. الدليل مقيَّد في §8.

### المرحلة 4 — Gate B

- ينفذه المالك من واجهة GitHub.
- لا يُفعّل إلا بعد نجاح Gate A مرة واحدة على الأقل على PR حقيقي.
- يجعل check المطلوب إلزاميًا على `main`.
- لا يغيّر GitHub Pages عن Deploy from a branch.

لا تبدأ قبل إتمام النشر الأول وإثبات نجاح Gate A.

### المرحلة 7.2 — امتثال عقد العارض وبدء الحركة بإيماءة واحدة

- إصدار ADR-0013 مستقل يعدّل ADR-0012.
- إقرار القلم الواحد القائم وإغلاق انحراف §11.
- إقرار النقر الخارجي امتثالًا لمسار اللوحة الواحد.
- جعل الدخول والتشغيل طلبًا صريحًا واحدًا.
- خفض مهلة اللوحة إلى 5000ms وتعليقها أثناء التشغيل.
- اقتران بدء الحركة وتعليق المهلة إلزامي.
- تسليم القرار منفصل عن التنفيذ.
- لا HTML ولا CSS في التنفيذ المقترح.
- عقد الطباعة مجمد.
- المرحلة 8 خارج النطاق ولا تُفتح بهذا القرار.

شرط البدء: اعتماد المالك الصريح الصادر في 2026-09-03، واستعادة baseline نظيف عند 34e6571 — استوفي.

---

## 6. قواعد الانتقال بين المراحل

- الترتيب الرقمي التصاعدي للمراحل إلزامي، ولا يجوز تخطي مرحلة ولا دمج مرحلتين. وتُرقَّم المراحل الفرعية بكسر عشري تحت مرحلتها الأم فتأخذ موضعها في الترتيب نفسه. والصيغة `0 → 1 → 2 → 3 → 4` كانت خارطة زمنها لا حصرًا للمراحل، وقد تجاوزها التنفيذ إلى المرحلة 6.2 ثم المرحلة 7.
- لا توجد مرحلتان نشطتان في الوقت نفسه.
- لا يبدأ نموذج المرحلة التالية من تلقاء نفسه.
- إغلاق المرحلة لا يساوي اعتماد المرحلة التالية تلقائيًا.
- يجب أن يحدد تقرير الإغلاق: المرحلة المغلقة، وحالة القبول، والانحرافات، وHEAD الجديد، وحالة الشجرة، والمرحلة التالية الوحيدة، والاعتماد المطلوب قبل بدئها.
- إذا فشلت معايير القبول، تبقى المرحلة الحالية هي المرحلة الوحيدة المسموحة.
- الملاحظات خارج النطاق تُسجَّل تحت Deferred Observations ولا تُنفَّذ.

---

## 7. حالة المراحل

| المرحلة | الحالة | شرط البدء | شرط الإغلاق |
|---|---|---|---|
| 0 | Closed | موافقة المالك موجودة | تحقق — الملفات الثلاثة ملتزمة في acfc10e، وcommit الإغلاق e808ec1 |
| 1 | Closed | الانتقال معتمد من المالك؛ خطة المرحلة معتمدة | تحقق — ADR-0006 صادر بحالة Accepted وملتزم في f2734b5، وفهرسته في README تمت |
| 2 | Closed | قبول ADR-0006 واعتماد الانتقال — مستوفى في 2026-08-27 | تحقق — الأداة والاختبارات وworkflow التحقق ملتزمة في 0de5f31 ومدموجة في 6783a83 |
| 3 | Closed | إغلاق المرحلة 2 واعتماد الانتقال | تحقق — أصول الدرس منشورة في c03fa8e ومدموجة في 48ecb87، وGate A ناجحة على PR #2 |
| 3-Closeout | Closed | اعتماد المالك لخطة مصالحة الإغلاق | تحقق — implementation 99b0d2a، merge d40d3b8 عبر PR #3، وGate A ناجحة في run 33237283840 |
| 4 | Closed | نجاح Gate A على PR حقيقي وإغلاق المرحلة 3 — مستوفى، واعتماد المالك ببدء المرحلة صدر في 2026-08-29 | تحقق — ruleset 21795074 مفعّلة، وGate A إلزامية بوسم Required على PR #4، وnجحت في run 33246791746، وimplementation dd32b51 مدموج في 1fdbfa7 عبر PR #4، وPages بلا تغيير |
| 5 | Closed — COMPLETE WITH KNOWN LIMITATIONS | إغلاق المرحلة 4 — مستوفى، واعتماد المالك ببدء المرحلة 5 صدر في 2026-08-29 | تحقق — الملفات الستة مدموجة في cf41d264 عبر PR #6 من implementation f7e1f467، وGate A نجحت على الـPR في run 33278871310 وبعد الدمج على main في run 33278902692، والرابط الدائم يعيد HTTP 200 حيًّا، والاختبارات الـ61 وverify_lesson.py يمران على baseline الدمج. العقد البنيوي مغلق، وتبقى ديون UX معلنة في §8 لا تمنع الإغلاق ولا تُنفَّذ هنا |
| 6 | Closed | اعتماد المالك ببدء المرحلة 6 وإصدار ADR-0008 صدر في 2026-08-30 نصًّا: «أعتمد فتح المرحلة 6 — Mobile Lesson Viewer UX/UI — وإصدار ADR-0008، بتاريخ 30 أغسطس 2026» | لم يُستوفَ بعد — يشترط الإغلاق: diff محصور في الملفات الستة، وثبات بصمة الأصول الـ22 وmanifest، ونجاح الاختبارات وverify_lesson.py بعد التطبيق، ونجاح Gate A على PR وعلى push إلى main، وتحققًا يدويًا لمعايير القبول 1–37 مع تصنيف كل ما لم يُقَس `Unknown` — استوفيت الشروط ودُمجت في 398485d عبر PR #8 |
| 6.1 | Closed | رصد مخالفة جسيمة بعد دمج المرحلة 6 واعتماد المالك للإصلاح | تحقق — الإصلاح مدموج في 61a72c3 عبر PR #10 وADR-0009 في c7fb02e عبر PR #9، وGate A نجحت على main في run 33303393733، وعرض الصورة 304 من 320 مقاسًا حيًّا. وبنود الفحص اليدوي تبقى `Unknown` ولا تمنع الإغلاق |
| 6.2 / 6.2R | Closed | اعتماد المالك بتنفيذ ADR-0009 وفق عقد ADR-0010 | تحقق — الحزمة مدموجة في efade0c عبر PR #13 من رأس الفرع 9e38523 بأربعة commits هي f990782 و5e31200 وcd44530 و9e38523، وأبوا الدمج 2a2b79d و9e38523، وGate A ناجحة. V2 لم يُنفَّذ ولم يُؤذن به. وبنود Unknown تبقى مفتوحة ولا تمنع الإغلاق |
| 7 | Closed | إذن المالك الصادر في 2026-09-01 نصًّا: «أعطيت الإذن: الإغلاق التوثيقي، وتصحيح نص §6، وفتح المرحلة 7» | لم يُستوفَ بعد — يشترط الإغلاق: diff محصور في الملفات الأربعة، وصفر مساس بـSVG وmanifest وtools وtests و.github، ونجاح الاختبارات وverify_lesson.py، وdiff --check نظيفًا بـcr-at-eol، و22 ورقة بالضبط على A5 وA4 وLetter مقيسة بعدّ PDF، ونجاح Gate A على PR وعلى main — استوفي جزئيًا مع تنازل مالك صريح في 2026-09-02: تحقق — diff محصور في أربعة ملفات هي README.md وassets/css/parmaga.css والدفتر وADR-0011، وصفر مساس بـSVG وmanifest وtools وtests و.github، وdiff --check صفر بـcr-at-eol، و61 اختبارًا OK وverify_lesson.py يعطي RESULT: PASS (0 errors)، والتنفيذ b845bae مدموج في 1ca43c1 عبر PR #14 بmerge commit حقيقي بأبوين، وبصمة شجرة الدمج مطابقة لبصمة شجرة التنفيذ، وGate A ناجحة على رأس الـPR في run 33467915910 وعلى main في run 33467942178. ولم يُستوفَ شرط «22 ورقة بالضبط على A5 وA4 وLetter مقيسة بعدّ PDF»: تنازل المالك عنه صريحًا وقبل الإغلاق على أساس مشاهدة بصرية بلا إنشاء PDF، والأعداد مصنَّفة Reported / owner-accepted — not Confirmed by retained PDF measurement. ونص الشرط الأصلي يبقى مقروءًا في هذا الصف ولا يُحذف |
| 7.1 | Closed | إذن المالك الصادر في 2026-09-02 بإصدار ADR للمرحلة 7.1 بعد دمج مصالحة المرحلة 7 ونجاح Gate A على main عند f1ca028، وقراره نصًّا في مسألة الترقيم: «يأخذ Phase 7.1 الرقم 0012، ويُصحَّح سطر §2 ليزيل الحجز البائت دون أن يحجز رقمًا بديلًا للمرحلة 8» | لم يُستوفَ بعد — يشترط إغلاق تسليم القرار: diff محصور في ADR-0012 وREADME.md والدفتر، وصفر Production Code، وصفر مساس بـindex.html وassets وtools وtests و.github وADR-0011 و@media print، ونجاح الاختبارات وverify_lesson.py، وdiff --check نظيفًا بـcr-at-eol، ونجاح Gate A على PR وعلى main. ويشترط إغلاق المرحلة كلها تنفيذًا لاحقًا بإذن مالك مستقل بعد دمج القرار — استوفي الشرطان في 2026-09-03: تحقق — تسليم القرار دُمج في fe9f9cf عبر PR #16 بثلاثة ملفات، وأُذن بالتنفيذ فنُفِّذ في e640f1a مقصورًا على خمسة ملفات بإحصاء 957 إضافة و192 حذفًا، ودُمج في f9df9df عبر PR #17 بmerge commit حقيقي بأبوين، وبصمة شجرة الدمج مطابقة لبصمة شجرة التنفيذ عند 1388fe1c، وصفر مساس بـassets/lessons و.github وtools وdocs/decisions، وبصمة كتلة الطباعة ثابتة على f8bf32aa بـ98 سطرًا، وCRLF 100% في الملفات الخمسة، وdiff --check صفر بـcr-at-eol، و124 اختبارًا OK وverify_lesson.py يعطي RESULT: PASS (0 errors)، وGate A ناجحة على رأس الـPR في run 33613351199 وعلى main في run 33613399178. وانحرافا ADR-0012 §11 والنقر الخارجي قائمان بلا تسوية ولا يمنعان الإغلاق، وبنود Unknown تبقى مفتوحة. ونص الشرط الأصلي يبقى مقروءًا في هذا الصف ولا يُحذف |
| 7.2 | Closed | اعتماد المالك الصادر في 2026-09-03 نصًّا: «أعتمد فتح المرحلة 7.2 وإصدار ADR-0013 مستقل يعدّل ADR-0012 وفق البنود الأربعة في عقد التسليم»، وbaseline نظيف عند 34e6571 | يشترط إغلاق تسليم القرار: diff محصور في ADR-0013 وREADME.md والدفتر، وصفر Production Code وصفر مساس بـindex.html وassets وtools وtests و.github وADR-0011 و@media print و@page، ونجاح 124 اختبارًا وverify_lesson.py، وdiff --check نظيفًا بـcr-at-eol، وثبات بصمة الطباعة، ونجاح Gate A على PR وعلى main. ولا يبدأ التنفيذ إلا بإذن مالك مستقل بعد دمج القرار وإعطاء baseline جديد — استوفي الشرطان في 2026-09-04: تحقق — تسليم القرار دُمج في 4f7e8c3 عبر PR #19 بثلاثة ملفات، ثم صدر إذن مالك مستقل بالتنفيذ وbaseline عند 4f7e8c3، فنُفِّذ في 01f3d6a للكود والاختبارات و70f3453 للدفتر، ودُمجا في 0f6cb3c عبر PR #20 بmerge commit حقيقي بأبوين 4f7e8c3 و70f3453، بثلاثة ملفات لا رابع لها بإحصاء 228 إضافة و19 حذفًا، وصفر مساس بـindex.html وCSS وSVG وmanifest وtools و.github وdocs/decisions، وبصمة كتلة الطباعة ثابتة على f8bf32aa بـ98 سطرًا، وw/crlf محفوظ، وdiff --check صفر بـcr-at-eol، و139 اختبارًا OK وverify_lesson.py يعطي RESULT: PASS (0 errors) على baseline الدمج، وGate A ناجحة على رأس الـPR في run 33897875834 وعلى main في run 33897910289. وانحرافا ADR-0012 D3 وD4 أُغلقا نصًّا بترقية المرجع إلى ADR-0013 §2 و§3. وبنود V2 المتصفحية تبقى Unknown ولا تمنع الإغلاق. ونص الشرط الأصلي يبقى مقروءًا في هذا الصف ولا يُحذف |
| 7.3 | Closed | تكليف المالك الصريح الصادر في 2026-09-05 بتنفيذ المرحلة 7.3 وADR-0014 ضمن خمسة ملفات محددة، بعد دمج مصالحة إغلاق المرحلة 7.2 في db3866b، وbaseline نظيف عند db3866b | يشترط الإغلاق: diff محصور في خمسة ملفات لا سادس لها، وصفر مساس بـassets/js/lesson-viewer.js وindex.html وSVG وmanifest وtools و.github وADR السابقة، ونجاح المجموعة الكاملة وverify_lesson.py، وdiff --check نظيفًا بـcr-at-eol، وثبات بصمة كتلة الطباعة، وحفظ CRLF، ونجاح Gate A على PR وعلى main، وقبول بصري صريح من المالك بلقطات متصفح فعلية — استوفي في 2026-09-05: تحقق — التنفيذ b360a8f2 مقصور على خمسة ملفات بإحصاء 407 إضافة و12 حذفًا هي README.md وassets/css/parmaga.css وtests/test_lesson_ui_contract.py والدفتر وADR-0014 المنشأ، ودُمج في 76a9f03 عبر PR #22 بmerge commit حقيقي موقَّع بأبوين db3866b وb360a8f2، وبصمة شجرة الدمج ba70dc14 مطابقة لبصمة شجرة التنفيذ، وصفر مساس بالملفات المحمية ببصمتين ثابتتين قبل وبعد هما 01422204 لـlesson-viewer.js و38c46784 لـindex.html، وبصمة كتلة الطباعة ثابتة على f8bf32aa بـ98 سطرًا، وw/crlf محفوظ، وdiff --check صفر، و146 اختبارًا OK منها سبعة عقد جديدة لـADR-0014 وحرس الطباعة منفردًا 2/2 OK، وverify_lesson.py يعطي RESULT: PASS (0 errors)، وGate A ناجحة على رأس الـPR في run 33970771778 وعلى main في run 33970813066، والقبول البصري صدر صريحًا من المالك بلقطات فعلية للحالات الأربع. وثلاثة انحرافات إجرائية قائمة لا تمنع الإغلاق: صدور ADR-0014 وتنفيذه في PR واحد بلا PR مستقل لتسليم القرار خلافًا لنمط 7.1 و7.2، وحزم الكود والاختبارات والوثائق في commit واحد بلا commit دفتر منفصل خلافًا لنمط 7.2، ورفض بصري أول قبل المراجعة سُجِّل نصًّا في §8 ولم يُحذف. ونص الشرط الأصلي يبقى مقروءًا في هذا الصف ولا يُحذف |
| 7.4 | Closed | تكليف المالك الصريح الصادر في 2026-09-06 بنقل البروتوكولين إلى docs/ai/ وضبط المراجع، بعد دمج مصالحة إغلاق المرحلة 7.3 في 5607bb1، وbaseline نظيف عند 5607bb1 | يشترط الإغلاق: قصر الأثر على نقل ملفين وتحديث المراجع في README والبروتوكولين والدفتر، وصفر مساس بـindex.html وassets وSVG وmanifest وtools و.github وdocs/decisions وPROJECT_VISION.md، وحفظ CRLF بلا سطر LF-only، وdiff --check نظيفًا بـcr-at-eol، ونجاح المجموعة الكاملة وverify_lesson.py، ونجاح Gate A على PR وعلى main، وصفر مرجع باقٍ إلى المسار القديم في الجذر — استوفي في 2026-09-06 على دفعتين: تحقق — دفعة النقل 0103aa8 نُفِّذت بـgit mv فحُفظت هوية الـblob، ودُمجت في bed266a عبر PR #24 بmerge commit موقَّع بأبوين 5607bb1 و0103aa8 بإحصاء صفر إضافة وصفر حذف وحالة renamed 100% للملفين؛ ودفعة المراجع 2163af5 دُمجت في 39875ec عبر PR #25 بأبوين bed266a و2163af5 بشجرة ebeabb1e، وانحصرت في أربعة ملفات هي README.md والبروتوكولان والدفتر بإحصاء 65 إضافة و44 حذفًا، و146 اختبارًا OK وverify_lesson.py يعطي RESULT: PASS (0 errors) بمرشح نشر واحد، وفحص awk صفر سطر LF-only، وdiff --check صفر بـcr-at-eol، وفحص grep صفر مرجع في الجذر، وGate A ناجحة أربع مرات: 34012116341 و34012133424 لدفعة النقل، و34012639707 و34012658726 لدفعة المراجع. وانحرافان إجرائيان قائمان لا يمنعان الإغلاق: تنفيذ مرحلة واحدة على PR-ين بدل PR واحد، وبقاء PROJECT_VISION.md في الجذر بقرار مالك صريح خلافًا لتجميع وثائق الحكم تحت docs/ai. ونص الشرط الأصلي يبقى مقروءًا في هذا الصف ولا يُحذف |

أُغلقت المرحلة 1 بـcommit فعلي هو f2734b5، وقُيِّد SHA في §2 و§8.

الفقرة التي كانت هنا قبل 2026-08-29 نصّت على أن المرحلة 2 لم تبدأ ولم يُنشأ لها شيء. كانت صحيحة في تاريخها، وهي الآن `Superseded`: نُفِّذت المرحلة 2 ودُمجت، ثم نُفِّذت المرحلة 3 ودُمجت. لا يُحذف النص التاريخي، بل يُقيَّد إبطاله هنا وفي §8.

الفقرة التي كانت هنا قبل 2026-08-29 نصّت على أن المرحلة 4 لم تبدأ وأن Gate B غير مفعّلة لغياب أي Ruleset. كانت صحيحة في تاريخها، وهي الآن `Superseded`: صدر اعتماد المالك ببدء المرحلة 4، وأُنشئت Branch Ruleset واحدة هي 21795074 باسم «Gate B - Main lesson verification» بحالة Active تستهدف refs/heads/main وحده، وفحصها المطلوب الوحيد «Gate A - Lesson verification». لا يُحذف النص التاريخي، بل يُقيَّد إبطاله هنا وفي §8.

اكتمل شرط الإغلاق المذكور أعلاه فعليًا: فُتح PR #4 من الفرع phase-4-gate-b إلى main حاملًا تعديل الدفتر وحده، وظهر فحص «Gate A - Lesson verification» فيه موسومًا Required بفعل ruleset 21795074، ثم نجح في run 33246791746، ثم صار الـPR Ready to merge ودُمج بmerge commit حقيقي هو 1fdbfa7 بأبويه c29a6b1 وdd32b51. فحالة المرحلة 4 هي `Closed`. وتبقى حماية الفرع التقليدية غائبة عمدًا، فلا حماية موازية.

قيد أمانة على دليل الحجب: ثبت بالمعاينة أن الـPR فُتح بحالة `Checks pending` وعدّاد Checks صفر، وثبت وسم Required على الفحص، وثبت من الـAPI أن الفحص بدأ 10:00:28Z وانتهى 10:00:37Z. ولم تُلتقط صورة لصندوق الدمج وهو محجوب بالنص الصريح، لقصر مدة الفحص. فالحجب أثناء pending `Inferred` من مجموع هذه القرائن لا `Confirmed` بمشاهدة مباشرة، ولم يُعطَّل أي workflow لصناعة الحالة.

اكتمل شرط إغلاق المرحلة 5 فعليًا: نُفِّذت الملفات الستة في f7e1f467 فوق 8324aa08، وفُتح PR #6 «feat(lesson): publish lesson-01 static page with progressive viewer (ADR-0007)»، ونجحت Gate A عليه في run 33278871310، ثم دُمج بmerge commit حقيقي cf41d264 بأبويه 8324aa08 وf7e1f467 — لا squash ولا rebase — ونجحت Gate A بعد الدمج على main في run 33278902692. فحالة المرحلة 5 هي `Closed` بالوصف `COMPLETE WITH KNOWN LIMITATIONS`.

قيد على معنى الإغلاق: الإغلاق يشهد لعقد المرحلة البنيوي وحده — صفحة درس ثابتة على المسار الدائم بمراسٍ ونص كامل بلا JavaScript، وعارض متدرج اختياري. ولا يشهد لجودة تجربة الاستخدام. ديون UX الست مقيَّدة في §8 بحالاتها الصحيحة، ولم يُنفَّذ منها شيء في هذه المصالحة، ولا تفتح أي منها مرحلة تلقائيًا.

---

## 8. سجل الأدلة

حالات الحقيقة: `Confirmed` أُثبتت بأمر فعلي في هذا المستودع، و`Needs Verification` وردت من مصدر لم يُتحقق منه بأمر، و`Superseded` أُبطلت بدليل أحدث.

| التاريخ UTC | المرحلة | HEAD | الشجرة | المصدر | السطور | الأمر المنفذ حرفيًا | الحقيقة | الحالة |
|---|---|---|---|---|---|---|---|---|
| 2026-08-26 | 0 | fb5e090 | clean | مستودع parmaga | — | `git status --short --branch` | الفرع main متزامن مع origin/main ولا توجد تغييرات غير ملتزمة | Confirmed |
| 2026-08-26 | 0 | fb5e090 | clean | مستودع parmaga | — | `git rev-parse HEAD` | HEAD = fb5e09034b1a852d9cc6e3eaeb0d17fc8efa6cc2 | Confirmed |
| 2026-08-26 | 0 | fb5e090 | clean | مستودع parmaga | — | `git branch --show-current` | الفرع الحالي main | Confirmed |
| 2026-08-26 | 0 | fb5e090 | clean | AI_EXECUTOR_PROTOCOL.md | عدّ فقط | `git show HEAD:AI_EXECUTOR_PROTOCOL.md \| wc -l` | الملف 832 سطرًا، يتجاوز حد 120 فتلزمه القراءة بالنطاقات | Confirmed |
| 2026-08-26 | 0 | fb5e090 | clean | AI_ARCHITECT_PROTOCOL.md | عدّ فقط | `git show HEAD:AI_ARCHITECT_PROTOCOL.md \| wc -l` | الملف 756 سطرًا، يتجاوز حد 120 فتلزمه القراءة بالنطاقات | Confirmed |
| 2026-08-26 | 0 | fb5e090 | clean | AI_EXECUTOR_PROTOCOL.md | العناوين | `git show HEAD:AI_EXECUTOR_PROTOCOL.md \| grep -n '^#\|^##\|^###'` | 25 قسمًا مرقّمًا، آخرها «العبارة الحاكمة» عند السطر 830 | Confirmed |
| 2026-08-26 | 0 | fb5e090 | clean | AI_ARCHITECT_PROTOCOL.md | العناوين | `git show HEAD:AI_ARCHITECT_PROTOCOL.md \| grep -n '^#\|^##\|^###'` | 19 قسمًا مرقّمًا، آخرها «عبارة الدور الحاكمة» عند السطر 754 | Confirmed |
| 2026-08-26 | 0 | fb5e090 | clean | docs/ | — | `ls -a docs` | docs يحتوي content و decisions فقط، ولا وجود لـdocs/ai قبل هذه المرحلة | Confirmed |
| 2026-08-26 | 0 | fb5e090 | clean | AI_EXECUTOR_PROTOCOL.md | 246–310 | `git show HEAD:AI_EXECUTOR_PROTOCOL.md \| awk 'NR>=246 && NR<=310'` | تعديل الملفات الموجودة يكون بـFIND/REPLACE حرفي وفريد، ويُرتَّب من الأعلى إلى الأسفل | Confirmed |
| 2026-08-26 | 0 | fb5e090 | clean | AI_EXECUTOR_PROTOCOL.md | 311–339 | `git show HEAD:AI_EXECUTOR_PROTOCOL.md \| awk 'NR>=311 && NR<=339'` | الملفات الجديدة تُقدَّم بمحتوى كامل بلا اختصار أو `...` | Confirmed |
| 2026-08-26 | 0 | fb5e090 | clean | AI_EXECUTOR_PROTOCOL.md | 810–832 | `git show HEAD:AI_EXECUTOR_PROTOCOL.md \| awk 'NR>=810 && NR<=832'` | القسم 25 هو خاتمة الملف، فيصلح مرساةً فريدة للإلحاق | Confirmed |
| 2026-08-26 | 0 | fb5e090 | clean | AI_ARCHITECT_PROTOCOL.md | 735–756 | `git show HEAD:AI_ARCHITECT_PROTOCOL.md \| awk 'NR>=735 && NR<=756'` | القسم 19 هو خاتمة الملف، فيصلح مرساةً فريدة للإلحاق | Confirmed |
| 2026-08-26 | 0 | fb5e090 | clean | AI_ARCHITECT_PROTOCOL.md | 80–116 | `git show HEAD:AI_ARCHITECT_PROTOCOL.md \| awk 'NR>=80 && NR<=116'` | القسم 4 يحدد ترتيب القراءة الأولى ولم يكن يذكر دفتر الأدلة | Confirmed |
| 2026-08-26 | 0 | fb5e090 | clean | ADR-0004 و ADR-0005 | نص كامل | لا أمر — نص ملصق في المحادثة | مسار manifest، وسلسلة الثقة الثلاثية، و22 أصل SVG بنهايات CRLF، وخصوصية parmaga-content | Needs Verification |
| 2026-08-26 | 0 | fb5e090 | dirty | مستودع parmaga | — | `git status --short` | ثلاثة مسارات فقط: تعديل البروتوكولين وإضافة docs/ai — لا ملف رابع | Confirmed |
| 2026-08-26 | 0 | acfc10e | clean | مستودع parmaga | — | `git commit -m "الحالية: 0 — إغلاق فقدان السياق"` | 3 files changed, 325 insertions(+), 1 deletion(-) — الحذف الوحيد سطر «ابدأ بمحاولة قراءة:» المستبدل في القسم 4 | Confirmed |
| 2026-08-26 | 0 | acfc10e | clean | origin/main | — | `git push origin main` | fb5e090..acfc10e main -> main — الدفع نجح دون force | Confirmed |
| 2026-08-26 | 0 | acfc10e | dirty | خمسة ملفات نصية | عدّ فقط | `grep -c ""` مقابل `grep -c $'\r$'` | المستودع CRLF بنسبة 100%: البروتوكولان 803 و873، والدفتر 236، وREADME 116، وADR-0005 336 | Confirmed |
| 2026-08-26 | 0 | acfc10e | dirty | إعداد git | — | `git config --get core.autocrlf` و `--get core.whitespace` | كلاهما unset على جهاز العمل | Confirmed |
| 2026-08-26 | 0 | acfc10e | dirty | فرق fb5e090..acfc10e | — | `git -c core.whitespace=cr-at-eol diff --check fb5e090 acfc10e \| wc -l` | صفر — لا مسافة زائدة حقيقية؛ الـ650 تحذيرًا الافتراضية كلها CR في نهاية السطر | Confirmed |
| 2026-08-26 | 0 | acfc10e | dirty | فرق fb5e090..acfc10e | — | `git diff --name-only fb5e090 acfc10e` | ثلاثة ملفات فقط لا رابع لها — النطاق محصور | Confirmed |
| 2026-08-26 | 0 | acfc10e | dirty | البروتوكولان | — | `git grep -c "ARCHITECT_EVIDENCE_LEDGER"` | إحالتان في المعماري وواحدة في التنفيذي | Confirmed |
| 2026-08-26 | 0 | acfc10e | dirty | docs/decisions و README.md | 57–61، 110–114 | `ls docs/decisions` و `grep -n "ADR-000" README.md` | نمط التسمية `ADR-000N-<slug>.md`، وREADME يفهرس القرارات في موضعين فيلزم تحديثه مع أي ADR جديد | Confirmed |
| 2026-08-26 | 0 | acfc10e | dirty | ADR-0005 | العناوين | `git show HEAD:docs/decisions/ADR-0005-content-intake-and-asset-custody.md \| grep -n '^## \|^### '` | موضعا الإحلال: السطر 100 مخطط الـmanifest الإصدار 1، والسطر 268 رفض السكريبت الملتزم | Confirmed |
| 2026-08-26 | 0 | acfc10e | dirty | ../parmaga-content | — | `git -C ../parmaga-content log -1 --format=%H` | 6bd7b72303be65404915c85ef8e2239b6e0a7e4c — اللقطة المعتمدة حيّة ومطابقة، فاستوفي شرط §4 | Confirmed |
| 2026-08-26 | 0 | acfc10e | dirty | مستودع parmaga | — | `git ls-files \| grep -E '\.(py\|yml\|yaml\|svg)$'` | none — لا أداة ولا workflow ولا أصل، أرضية المرحلة 2 نظيفة | Confirmed |
| 2026-08-27 | 0 — مُرحَّل | e808ec1 | clean | مستودع parmaga | — | `git rev-parse HEAD` | commit إغلاق المرحلة 0 هو e808ec155ced11e08dd21cf1eaf740cbce189416؛ الصف مُرحَّل لأن §2 قيّدت commit المحتوى acfc10e ولم تقيّد SHA الإغلاق | Confirmed |
| 2026-08-27 | 1 | e808ec1 | clean | مستودع parmaga | — | `git status --short --branch` | main متزامن مع origin/main بلا تغييرات غير ملتزمة — baseline المرحلة 1 مطابق للمتوقع | Confirmed |
| 2026-08-27 | 1 | e808ec1 | clean | مستودع parmaga | — | `git status --porcelain` | مخرج فارغ — الشجرة نظيفة قبل أي تعديل في هذه المرحلة | Confirmed |
| 2026-08-27 | 1 | e808ec1 | clean | docs/ai/ARCHITECT_EVIDENCE_LEDGER.md | 1–266 | `grep -n "" docs/ai/ARCHITECT_EVIDENCE_LEDGER.md` | الدفتر 266 سطرًا بعشرة أقسام؛ جدول §8 ينتهي عند صف 2026-08-26 الخاص بـls-files، و§10 نشط عند المرحلة 0 | Confirmed |
| 2026-08-27 | 1 | e808ec1 | clean | ثلاثة ملفات نصية | عدّ فقط | `grep -c ""` مقابل `grep -c $'\r$'` | CRLF 100%: الدفتر 266/266، وREADME 116/116، وADR-0005 336/336 — عرف §2 مؤكَّد مجددًا | Confirmed |
| 2026-08-27 | 1 | e808ec1 | clean | README.md | 50–70، 104–120 | `grep -n "" README.md \| sed -n '50,70p'` و `sed -n '104,120p'` | موضعا الفهرسة: شجرة تنتهي عند السطر 61 بمحرف `└──` قبل ADR-0005، وقائمة وصفية تنتهي عند السطر 114 | Confirmed |
| 2026-08-27 | 1 | e808ec1 | clean | ADR-0005 | 100–135 | `grep -n "" docs/decisions/ADR-0005-content-intake-and-asset-custody.md \| sed -n '92,145p'` | `Decision §7` يثبّت schemaVersion = 1 ويعدّد حقول الدرس والصفحة، فالإحلال يقتصر على رقم الإصدار وإضافة حقلين | Confirmed |
| 2026-08-27 | 1 | e808ec1 | clean | ADR-0005 | 268–270 | `grep -n "" docs/decisions/ADR-0005-content-intake-and-asset-custody.md \| sed -n '258,280p'` | `Alternatives §7` رفض السكريبت المُلتزَم بحجة صفر Dependencies وصفر Build Step وصفر CI، ونصّ على جواز إعادة النظر بقرار مستقل | Confirmed |
| 2026-08-27 | 1 | e808ec1 | clean | docs/decisions/ | — | `ls -1 docs/decisions/` | خمسة قرارات، آخرها ADR-0005؛ مسار ADR-0006-asset-publication-and-verification.md شاغر | Confirmed |
| 2026-08-27 | 1 | e808ec1 | dirty | حزمة المرحلة 1 | — | `git status --porcelain` و `git -c core.whitespace=cr-at-eol diff --check` | ثلاثة مسارات فقط: ADR-0006 الجديد وREADME.md والدفتر — لا ملف .py أو .yml أو .yaml أو .svg، ولا مسافة زائدة حقيقية | Confirmed |
| 2026-08-27 | 1 | e808ec1 | dirty | حزمة المرحلة 1 | عدّ فقط | `grep -c ""` مقابل `grep -c $'\r$'` و `grep -n "^### [1-7]\."` | ADR-0006 بـ212 سطرًا CRLF 100%، وحالته Accepted، وبنوده السبعة عند 25 و41 و70 و87 و96 و110 و118؛ وREADME 118/118، والدفتر 282/282 كما قيس قبل تحويل هذا الصف إلى Confirmed | Confirmed |
| 2026-08-27 | 1 | f2734b5 | clean | مستودع parmaga | — | `git -c core.whitespace=cr-at-eol diff --cached --check` و `git diff --cached --name-only` | لا مسافة زائدة حقيقية، وثلاثة مسارات لا رابع لها قبل الالتزام | Confirmed |
| 2026-08-27 | 1 | f2734b5 | clean | مستودع parmaga | — | `git commit -m "الحالية: 1 — ADR-0006"` | 3 files changed, 251 insertions(+), 20 deletions(-) — ADR-0006 بوضع create mode 100644، والحذوف كلها أسطر مستبدَلة في §2 و§7 و§8 و§10 | Confirmed |
| 2026-08-27 | 1 | f2734b5 | clean | مستودع parmaga | — | `git rev-parse HEAD` و `git status --short --branch` | commit إغلاق المرحلة 1 هو f2734b551cecf31c8431bfbcc1d6038e343103ae، والشجرة نظيفة والفرع ahead 1 قبل الدفع | Confirmed |
| 2026-08-29 | 3-Closeout | 48ecb87 | clean | مستودع parmaga | — | `git rev-parse HEAD` و `git rev-parse origin/main` | HEAD = origin/main = 48ecb877d16252eeb2b864ed396b7270d49aca5b — baseline المصالحة مطابق للمتوقع | Confirmed |
| 2026-08-29 | 3-Closeout | 48ecb87 | clean | مستودع parmaga | — | `git rev-list --parents -n 1 HEAD` | أبوا merge المرحلة 3 هما 6783a8373b4fafe59d8b1706bede3c5c5e9990b3 و c03fa8e8b893da1d711b01bb64517d96e0c0e503 | Confirmed |
| 2026-08-29 | 3-Closeout | 48ecb87 | clean | مستودع parmaga | — | `git status --porcelain=v1 --untracked-files=all` و `find . -path ./.git -prune -o \( -name '__pycache__' -o -name '*.pyc' \) -print` | مخرجان فارغان — الشجرة نظيفة تمامًا ولا توجد مخلفات بايثون قبل التنفيذ | Confirmed |
| 2026-08-29 | 3-Closeout | 48ecb87 | clean | مستودع parmaga | — | `git rev-parse 0de5f31` | implementation commit للمرحلة 2 هو 0de5f31127bff85fa6fab1fdecda10b7f0c15382، ومerge commit لها 6783a83 عبر PR #1 | Confirmed |
| 2026-08-29 | 3-Closeout | 48ecb87 | dirty | tests/ | — | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_*.py'` | Ran 61 tests — OK، ولم تُكتب أي bytecode في الشجرة | Confirmed |
| 2026-08-29 | 3-Closeout | 48ecb87 | dirty | tools/verify_lesson.py | — | `PYTHONDONTWRITEBYTECODE=1 python3 tools/verify_lesson.py .` | Publication candidates: 1 — المرشح programming-ai-baccalaureate-2/term-1/chapter-01/lesson-01 — RESULT: PASS (0 errors) | Confirmed |
| 2026-08-29 | 3-Closeout | 48ecb87 | clean | assets/lessons | — | `find assets/lessons -type f -name '*.svg' \| wc -l` و `find assets/lessons -type l \| wc -l` و `find … -printf '%s\n' \| awk` | جرد النشر: 22 ملف SVG، و0 symlinks، ومجموع 245304 بايت | Confirmed |
| 2026-08-29 | 3-Closeout | 48ecb87 | clean | manifest الدرس 01 | 1–20 | `grep -n -E '"(schemaVersion\|status\|declaredPageCount\|custodyRepository\|custodySnapshot)"'` | schemaVersion = 2، status = published، declaredPageCount = 22، custodyRepository = parmaga-content، custodySnapshot = 6bd7b72303be65404915c85ef8e2239b6e0a7e4c | Confirmed |
| 2026-08-29 | 3-Closeout | 48ecb87 | clean | GitHub Actions API | — | `GET /repos/amr-abd-elsalam/parmaga/actions/runs?head_sha=c03fa8e…` | Gate A على PR #2: run 33053914907، workflow «Verify lessons»، event pull_request، status completed، conclusion success | Confirmed |
| 2026-08-29 | 3-Closeout | 48ecb87 | clean | GitHub Actions API | — | `GET /repos/amr-abd-elsalam/parmaga/actions/runs/33053914907/jobs` | الوظيفة «Gate A - Lesson verification» success على ubuntu-24.04، وخطوة «Run the verification tool test suite» success، وخطوة «Verify published lessons» success | Confirmed |
| 2026-08-29 | 3-Closeout | 48ecb87 | clean | GitHub Actions API | — | `GET …/actions/runs?head_sha=48ecb877…` | run ما بعد الدمج 33054434898 على main، event push، conclusion success — التحقق ناجح على الفرع الرئيسي أيضًا | Confirmed |
| 2026-08-29 | 3-Closeout | 48ecb87 | clean | النشر الحي | — | `GET https://parmaga.com/assets/lessons/…/lesson-01/page-001.svg` مقابل `wc -c` و `gzip -c \| wc -c` و `sha256sum` | الأصل يُقدَّم حيًّا بنوع image/svg+xml وContent-Length 3931 وهو الجسم المضغوط؛ المحلي 15489 بايت خامًا و3883 بايت مضغوطًا وبصمته e0fc2dc9b44a042212137ef761181a0f236f92b3976091ed77e5caa5d51171f8 — الفارق ضغط نقل لا اختلاف محتوى | Confirmed |
| 2026-08-29 | 3-Closeout | 48ecb87 | clean | النشر الحي | — | `GET https://parmaga.com/courses/programming-ai-baccalaureate-2/term-1/chapter-01/lesson-01/` | HTTP 404 مع صفحة 404 الرسمية للمشروع — `expected-404`: الأصول منشورة وصفحة الدرس غير منشأة عمدًا، فالسلوك صحيح لا إخفاق | Confirmed |
| 2026-08-29 | 3-Closeout | 48ecb87 | clean | إعدادات GitHub | — | معاينة المالك لواجهة المستودع | لا توجد Rulesets ولا حماية فرع تقليدية على main، وGitHub Pages على Deploy from a branch من main و/(root) — فGate B غير مفعّلة | Reported |
| 2026-08-29 | 3-Closeout | 48ecb87 | dirty | الملفات الأربعة | عدّ فقط | `grep -c ""` مقابل `grep -c $'\r$'` | بعد التعديل: المعماري 854/854، والمنفّذ 917/917، وREADME 166/166، والدفتر 313/313 — CRLF 100% محفوظ وعرف §2 قائم | Confirmed |
| 2026-08-29 | 3-Closeout | 48ecb87 | — | صف 2026-08-26 الخاص بـ`git ls-files` | — | مقارنة بالحالة الراهنة | «none — لا أداة ولا workflow ولا أصل» كان صحيحًا في تاريخه، وأبطله تنفيذ المرحلتين 2 و3: الأداة والworkflow و22 أصلًا موجودة الآن | Superseded |
| 2026-08-29 | 4 | c29a6b1 | clean | مستودع parmaga | — | `git branch --show-current` و `git rev-parse HEAD` و `git rev-parse origin/main` و `git branch --list` و `git status --short --branch` | baseline المرحلة 4: الفرع main، وHEAD = c29a6b1ab2559d36438e1be96e200c56182e066c مطابق لـorigin/main، والفرع المحلي الوحيد main، والشجرة clean | Confirmed |
| 2026-08-29 | 4 | c29a6b1 | clean | GitHub API | — | `GET /repos/amr-abd-elsalam/parmaga/branches/main` قبل التفعيل | protected = false، وprotection.enabled = false، وrequired_status_checks.enforcement_level = "off" بقائمتي contexts وchecks فارغتين — لا classic protection. وorigin/main = c29a6b1ab2559d36438e1be96e200c56182e066c وأبوه d40d3b842143e607a06c71bd8c6dbd25677ab74b | Confirmed |
| 2026-08-29 | 4 | c29a6b1 | clean | إعدادات GitHub | — | معاينة المالك قبل التفعيل: Settings ← Rules ← Rulesets، وSettings ← Branches، وSettings ← Pages | «You haven't created any rulesets»، و«Classic branch protections have not been configured»، وPages على Deploy from a branch من main و/(root) بنطاق parmaga.com وEnforce HTTPS مفعّل | Reported |
| 2026-08-29 | 4 | c29a6b1 | clean | GitHub Rulesets API | — | `GET /repos/amr-abd-elsalam/parmaga/rulesets` | قاعدة واحدة لا غير: id 21795074، الاسم «Gate B - Main lesson verification»، target = branch، source_type = Repository، enforcement = active، created_at = 2026-08-29T09:41:01.637Z | Confirmed |
| 2026-08-29 | 4 | c29a6b1 | clean | GitHub Rulesets API | — | `GET /repos/amr-abd-elsalam/parmaga/rulesets/21795074` | conditions.ref_name.include = refs/heads/main وexclude فارغة؛ وقاعدة واحدة فقط من نوع required_status_checks؛ وstrict_required_status_checks_policy = false؛ وdo_not_enforce_on_create = false؛ والفحص المطلوب الوحيد context = «Gate A - Lesson verification» بـintegration_id 15368 أي GitHub Actions | Confirmed |
| 2026-08-29 | 4 | c29a6b1 | clean | GitHub Rulesets API ومعاينة المالك | — | فحص حقل bypass_actors في مخرج القاعدة، ومعاينة كتلة Bypass list قبل الحفظ وبعده | لا standing bypass: الحقل غائب من استجابة الـAPI، والواجهة تعرض «Bypass list is empty» بلا أي actor | Confirmed |
| 2026-08-29 | 4 | c29a6b1 | clean | إعدادات GitHub | — | معاينة المالك بعد الحفظ: Settings ← Rules ← Rulesets، وSettings ← Branches، وSettings ← Pages | القائمة تعرض «Gate B - Main lesson verification» وحدها بحالة Active و«1 branch rule • targeting 1 branch»؛ وBranches ما زالت «Classic branch protections have not been configured» فلا حماية موازية؛ وPages ما زالت Deploy from a branch من main و/(root) بلا أي تغيير | Reported |
| 2026-08-29 | 4 | c29a6b1 | clean | GitHub API | — | `GET /repos/amr-abd-elsalam/parmaga/branches/main/protection` | الاستجابة 401 Requires authentication بلا مصادقة — النداء لا يثبت شيئًا في أي اتجاه، وإثبات غياب الحماية التقليدية مصدره معاينة الواجهة وحدها | Confirmed |
| 2026-08-29 | 4 | c29a6b1 | clean | مستودع parmaga | — | `git branch --list` | عبارة Deferred Observations عن بقاء الفرع المحلي phase-2-verification-gate-a عند 0de5f31 لم تعد صحيحة: المخرج `* main` وحده، فالفرع لم يعد موجودًا محليًا | Superseded |
| 2026-08-29 | 4 | c29a6b1 | clean | صف 2026-08-29 المؤرَّخ بحالة Reported عن إعدادات GitHub | — | مقارنة بالحالة الراهنة | «لا توجد Rulesets ولا حماية فرع تقليدية على main فGate B غير مفعّلة» كان صحيحًا في تاريخه، وأبطله تفعيل ruleset 21795074: Gate B مفعّلة الآن، وتبقى حماية الفرع التقليدية غائبة وPages بلا تغيير | Superseded |
| 2026-08-29 | 4 | dd32b51 | dirty ثم clean | مستودع parmaga | — | `git checkout -b phase-4-gate-b` و `git status --short` و `git diff --name-only` | الملف المتغير الوحيد docs/ai/ARCHITECT_EVIDENCE_LEDGER.md، ولا مسار ثانٍ | Confirmed |
| 2026-08-29 | 4 | dd32b51 | clean | مستودع parmaga | — | `git commit` و `git show --stat --oneline HEAD` | implementation commit للمرحلة 4 هو dd32b51828f521984cc6be98d918a15240afe7ef بإحصاء 1 file changed, 30 insertions(+), 13 deletions(-) — لا commit فارغ | Confirmed |
| 2026-08-29 | 4 | dd32b51 | clean | docs/ai/ARCHITECT_EVIDENCE_LEDGER.md | عدّ فقط | `grep -c ""` مقابل `grep -c $'\r$'` | 360 مقابل 360 — CRLF 100% محفوظ بعد التعديل، وعرف §2 قائم | Confirmed |
| 2026-08-29 | 4 | dd32b51 | clean | فرق c29a6b1..dd32b51 | — | `git -c core.whitespace=cr-at-eol diff --check c29a6b1 dd32b51` | مخرج فارغ تمامًا — أمر الفحص المعتمد في §2 اجتاز بلا أي إنذار | Confirmed |
| 2026-08-29 | 4 | dd32b51 | clean | GitHub Actions API | — | `GET /repos/amr-abd-elsalam/parmaga/actions/runs?head_sha=dd32b51…` | Gate A على PR #4: run 33246791746، workflow «Verify lessons»، event pull_request، base main عند c29a6b1، status completed، conclusion success | Confirmed |
| 2026-08-29 | 4 | dd32b51 | clean | GitHub Actions API | — | `GET /repos/amr-abd-elsalam/parmaga/actions/runs/33246791746/jobs` | الوظيفة 99085544316 باسم «Gate A - Lesson verification» success على ubuntu-24.04، وخطوتا «Run the verification tool test suite» و«Verify published lessons» success، من 10:00:31Z إلى 10:00:37Z | Confirmed |
| 2026-08-29 | 4 | dd32b51 | clean | واجهة PR #4 | — | معاينة المالك لصندوق الدمج | الفحص «Verify lessons / Gate A - Lesson verification (pull_request)» يظهر موسومًا Required — الإلزام نافذ بفعل ruleset 21795074 لا بإعداد آخر | Reported |
| 2026-08-29 | 4 | dd32b51 | clean | واجهة PR #4 | — | معاينة المالك عند الفتح وبعد النجاح | عند الفتح: شارة «Checks pending» وعدّاد Checks صفر وزر الدمج غير مفعّل. وبعد النجاح: «All checks have passed — 1 successful check» و«No conflicts with base branch» وشارة «Ready to merge» وزر الدمج مفعّل | Reported |
| 2026-08-29 | 4 | dd32b51 | clean | واجهة PR #4 | — | محاولة التقاط صندوق الدمج أثناء pending | لم تُلتقط صورة للحجب بالنص الصريح لقصر مدة الفحص (‏6 ثوانٍ)؛ الحجب مستنتَج من شارة Checks pending ووسم Required لا مشاهَد مباشرة، ولم يُعطَّل أي workflow لصناعة الحالة | Inferred |
| 2026-08-29 | 4 | 1fdbfa7 | clean | GitHub API | — | `GET /repos/amr-abd-elsalam/parmaga/pulls/4` | PR #4 «docs: activate Gate B ruleset and record phase 4 evidence»: merged = true، merged_by = amr-abd-elsalam، commits = 1، changed_files = 1، additions = 30، deletions = 13 | Confirmed |
| 2026-08-29 | 4 | 1fdbfa7 | clean | مستودع parmaga | — | `git pull --ff-only origin main` و `git rev-parse HEAD` و `git rev-parse origin/main` و `git status --short --branch` | التحديث fast-forward من c29a6b1 إلى 1fdbfa7 بلا دمج محلي، وHEAD = 1fdbfa791de9df2f18480c12fadb573a2d2400be مطابق لـorigin/main، والشجرة clean | Confirmed |
| 2026-08-29 | 4 | 1fdbfa7 | clean | مستودع parmaga | — | `git rev-list --parents -n 1 HEAD` و `git log --oneline -3` و `git diff --stat c29a6b1 HEAD` | merge commit حقيقي 1fdbfa7 بأبوين c29a6b1ab2559d36438e1be96e200c56182e066c و dd32b51828f521984cc6be98d918a15240afe7ef — لا squash ولا rebase؛ والفرق عن baseline مسار واحد فقط هو دفتر الأدلة | Confirmed |
| 2026-08-29 | 4 | 1fdbfa7 | clean | GitHub Actions API | — | `GET /repos/amr-abd-elsalam/parmaga/actions/runs?head_sha=1fdbfa79…` | بعد الدمج على main: run 33248659193، workflow «Verify lessons»، event push، conclusion success — التحقق ناجح على الفرع الرئيسي أيضًا | Confirmed |
| 2026-08-29 | 4 | 1fdbfa7 | clean | GitHub Checks API ومعاينة المالك | — | `GET /repos/.../commits/1fdbfa79…/check-runs` ومعاينة Settings ← Pages بعد الدمج | Pages ثابتة: Deploy from a branch من main و/(root) والموقع حي على parmaga.com؛ وفحوص build وdeploy وreport-build-status نجحت في run 33248658930 ببيئة github-pages وdeployment 6154928824 — وهي ليست required فالنشر مستقل عن بوابة الدمج | Confirmed |
| 2026-08-29 | 4 | 1fdbfa7 | clean | إعدادات GitHub | — | معاينة المالك بعد الدمج | لا حماية فرع تقليدية، وruleset 21795074 وحدها Active، ولا bypass — الحالة النهائية مطابقة للتصميم المعتمد | Reported |
| 2026-08-30 | 5-Closeout | cf41d26 | clean | مستودع parmaga | — | `git branch --show-current` و `git rev-parse HEAD` و `git rev-parse origin/main` و `git status --short --untracked-files=all` و `git ls-remote origin refs/heads/main` | baseline المصالحة: الفرع main، وHEAD = cf41d264216cc952c0ee41770274757a284a0ccc مطابق لـorigin/main محليًا وعلى الريموت، ومخرج الحالة فارغ تمامًا بما فيه الملفات غير المتعقَّبة | Confirmed |
| 2026-08-30 | 5-Closeout | cf41d26 | clean | مستودع parmaga | — | `git rev-list --parents -n 1 HEAD` | merge commit حقيقي cf41d264 بأبوين 8324aa083993294095e69f7662713e42a5f85e8e و f7e1f4672541a7d060ef7a377191ec8e063ca730 — لا squash ولا rebase | Confirmed |
| 2026-08-30 | 5-Closeout | cf41d26 | clean | مستودع parmaga | — | `git log -1 --format=%H%n%P%n%an%n%aI%n%s f7e1f467…` | implementation commit للمرحلة 5 هو f7e1f4672541a7d060ef7a377191ec8e063ca730، أبوه الأول 8324aa08 وهو نفسه الأب الأول للدمج، بتاريخ 2026-08-30T01:14:47+03:00 من amr-abd-elsalam | Confirmed |
| 2026-08-30 | 5-Closeout | cf41d26 | clean | مستودع parmaga | — | `git diff --name-only 8324aa08 f7e1f467` و `git diff --stat 8324aa08 f7e1f467` | فرق المرحلة 5 محصور في ستة ملفات لا سابع لها: README.md و assets/css/parmaga.css و assets/js/lesson-viewer.js و courses/programming-ai-baccalaureate-2/term-1/chapter-01/lesson-01/index.html و docs/ai/ARCHITECT_EVIDENCE_LEDGER.md و docs/decisions/ADR-0007-lesson-page-and-progressive-viewer.md، بإحصاء 2083 insertions(+) و 22 deletions(-) | Confirmed |
| 2026-08-30 | 5-Closeout | cf41d26 | clean | GitHub API | — | `GET /repos/amr-abd-elsalam/parmaga/pulls/6` | PR #6 «feat(lesson): publish lesson-01 static page with progressive viewer (ADR-0007)»: state closed، merged = true، merged_by = amr-abd-elsalam، merged_at = 2026-08-29T22:33:58Z، merge_commit_sha = cf41d264216cc952c0ee41770274757a284a0ccc، commits = 1، changed_files = 6، additions = 2083، deletions = 22 — مطابق حرفيًا للإحصاء المحلي فتطابق مصدران مستقلان | Confirmed |
| 2026-08-30 | 5-Closeout | cf41d26 | clean | GitHub Actions API | — | `GET /repos/amr-abd-elsalam/parmaga/actions/runs?head_sha=f7e1f467…` | Gate A على PR #6: run 33278871310، workflow «Verify lessons» بمسار .github/workflows/verify-lessons.yml، event pull_request، head_branch phase-5-lesson-viewer، status completed، conclusion success، من 22:33:15Z إلى 22:33:25Z؛ وعدد النتائج على هذا الـSHA واحد لا غير | Confirmed |
| 2026-08-30 | 5-Closeout | cf41d26 | clean | GitHub Actions API | — | `GET /repos/amr-abd-elsalam/parmaga/actions/runs?head_sha=cf41d264…` | بعد الدمج على main: run 33278902692، workflow «Verify lessons»، event push، head_branch main، run_number 13، status completed، conclusion success، من 22:34:00Z إلى 22:34:07Z — التحقق ناجح على الفرع الرئيسي أيضًا | Confirmed |
| 2026-08-30 | 5-Closeout | cf41d26 | clean | GitHub Actions API | — | `GET …/actions/runs?head_sha=cf41d264…` مع `GET /repos/amr-abd-elsalam/parmaga/actions/workflows` | الاستعلام يعيد total_count = 2 على merge SHA، والمستودع يملك workflowين فقط هما «Verify lessons» و«pages-build-deployment»، فالتشغيل الثاني يعود لworkflow النشر استنتاجًا لا قراءةً لسجله | Inferred |
| 2026-08-30 | 5-Closeout | cf41d26 | clean | GitHub Actions API | — | لم يُقرأ سجل التشغيل الثاني على merge SHA | نتيجة تشغيل pages-build-deployment على cf41d264 غير معلومة، ولا تُوصف بنجاح ولا بفشل. وهي ليست فحصًا مطلوبًا، فلا أثر لها على بوابة الدمج | Unknown |
| 2026-08-30 | 5-Closeout | cf41d26 | clean | مجموعة الاختبارات | — | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_*.py'` | Ran 61 tests in 2.011s — OK، بلا إخفاق ولا خطأ، على baseline الدمج cf41d264 | Confirmed |
| 2026-08-30 | 5-Closeout | cf41d26 | clean | أداة التحقق | — | `PYTHONDONTWRITEBYTECODE=1 python3 tools/verify_lesson.py .` | Publication candidates: 1 وهو programming-ai-baccalaureate-2/term-1/chapter-01/lesson-01، والمخرج «All checks passed» و«RESULT: PASS (0 errors)» | Confirmed |
| 2026-08-30 | 5-Closeout | cf41d26 | clean | مستودع parmaga | — | `git status --short --untracked-files=all` بعد تشغيل الاختبارات والفاحص | المخرج فارغ — لم تترك أدوات الاختبار أي مخلَّف ولا ملف غير متعقَّب | Confirmed |
| 2026-08-30 | 5-Closeout | cf41d26 | clean | النشر الحي | — | `GET https://parmaga.com/courses/programming-ai-baccalaureate-2/term-1/chapter-01/lesson-01/` | HTTP 200 بنوع text/html; charset=utf-8 وحجم 10909 bytes. والمستجاب يحمل canonical للمسار نفسه، ووصلة /assets/css/parmaga.css، وسكربت /assets/js/lesson-viewer.js بسمة defer، وقائمة صفحات بمراسٍ page-1 فصاعدًا، وصور svg بأبعاد صريحة 1080×1350 مع loading=lazy من الصفحة الثانية، وnص كامل بالعربية والإنجليزية داخل details لكل صفحة | Confirmed |
| 2026-08-30 | 5-Closeout | cf41d26 | — | صف 2026-08-29 المؤرَّخ بحالة `expected-404` على الرابط الدائم | — | إعادة الجلب أعلاه | «HTTP 404 مع صفحة 404 الرسمية — expected-404» كان صحيحًا في تاريخه على baseline المرحلة 3، وأبطله دمج المرحلة 5: الرابط الدائم يعيد الآن HTTP 200 بصفحة الدرس | Superseded |
| 2026-08-30 | 5-Closeout | cf41d26 | clean | assets/js/lesson-viewer.js | 852 و 856 | `grep -n "location.hash\|function goTo\|goTo(" assets/js/lesson-viewer.js` | الدالة goTo(n, fromHash) معرَّفة عند 852، وتكتب window.location.hash = 'page-' + n عند 856 داخل try، وتُستدعى من مستمعي زرَّي السابق والتالي عند 976 و977. كتابة الـhash مثبتة من المصدر | Confirmed |
| 2026-08-30 | 5-Closeout | cf41d26 | clean | lesson-viewer.js و index.html | عدّ وبحث | `grep -n -i "pause\|resume\|data-viewer-play"` على الملفين | لا يوجد زر تشغيل أو إيقاف مؤقت: لا أثر لـdata-viewer-play، والورود الوحيد في JavaScript هو الدالة pauseFor عند 321 وهي حساب تأخير محارف يُستدعى عند 714، والورود الوحيد في HTML هو نص الدرس «Pause and Think» عند 275 لا عنصر تحكم | Confirmed |
| 2026-08-30 | 5-Closeout | cf41d26 | clean | assets/css/parmaga.css | 208–215 و 603–604 | `grep -n "outline" assets/css/parmaga.css` | توجد قاعدتا outline: مؤشر التركيز عند 214–215، وقاعدة عند 603–604 تضبط outline وoutline-offset بعرض حد قوي. ولم يُقرأ محدِّد القاعدة عند 603 ولا فُحص وجود قاعدة إخفاء للقائمة الساكنة، فلا يصح وصف معالجة الازدواج بأنها outline فقط | Needs Verification |
| 2026-08-30 | 5-Closeout | cf41d26 | clean | parmaga.css و lesson-viewer.js | 607 و 972 | `grep -n -i "prefers-reduced-motion\|reducedMotion"` على الملفين | تفضيل تقليل الحركة مكتشَف في الطبقتين: استعلام وسائط عند parmaga.css:607، وmatchMedia عند lesson-viewer.js:972. أما ما يفعله هذا الاكتشاف بأزرار الإعادة والتخطي وبالقلم فلم يُقرأ في هذه المصالحة | Needs Verification |
| 2026-08-30 | 5-Closeout | cf41d26 | clean | index.html للدرس 01 | عدّ فقط | `grep -c "data-viewer-" courses/…/lesson-01/index.html` | تسعة ورودات لسمات data-viewer- في الصفحة، وهي عدد سمات لا عدد أزرار؛ فلا يُقيَّد منها عدد أزرار طبقة التحكم | Confirmed |
| 2026-08-30 | 6 | 6ebe8f5 | clean | مستودع parmaga | — | `git rev-parse --abbrev-ref HEAD` و `git rev-parse HEAD` و `git rev-parse origin/main` و `git rev-list --parents -n 1 HEAD` و `git status --porcelain=v1 --untracked-files=all` و `git ls-remote origin refs/heads/main` | baseline المرحلة 6: الفرع main، وHEAD = 6ebe8f52116860ed85eec1818184d0a59d7493b9 مطابق لـorigin/main محليًا وعلى الريموت، وأبواه cf41d264 و12ffb5a7، ومخرج الحالة فارغ تمامًا بما فيه غير المتعقَّب، ولا stash | Confirmed |
| 2026-08-30 | 6 | 6ebe8f5 | clean | docs/decisions/ | — | `git ls-files docs/decisions/` و `ls -la docs/decisions/` و `git log --all --oneline --name-only -- 'docs/decisions/*0008*'` | القرارات السبعة ADR-0001…ADR-0007 هي كل الموجود متعقَّبًا وعلى القرص؛ ولا أثر لأي ملف يحمل الرقم 0008 على القرص ولا في تاريخ أي مرجع من المراجع الأربعة ولا في الوسم pre-phase-01. فالرقم ADR-0008 حر، ونمط التسمية ADR-000N-<slug>.md مثبت | Confirmed |
| 2026-08-30 | 6 | 6ebe8f5 | clean | tools/verify_lesson.py و tests/test_verify_lesson.py | بحث نمطي | `grep -n "index.html\|\.html\|<img\|button\|select\|details\|data-viewer\|lesson-page\|page-index"` على الأداة، ونظيره على الاختبارات | صفر نتائج في الملفين. مجال الفاحص هو manifest والأصول والمعرّفات، ولا يقرأ بنية HTML للدرس ولا يفرض عليها عقدًا. فإدخال select وdetails وأزرار جديدة لا يمكن أن يُسقط Gate A، ولا حاجة لتعديل tools/ أو tests/ | Confirmed |
| 2026-08-30 | 6 | 6ebe8f5 | clean | .github/workflows/verify-lessons.yml | كامل الملف | `cat .github/workflows/verify-lessons.yml` | Gate A تستدعي أمرين لا غير: `python3 -m unittest discover -s tests -p 'test_*.py' -v` ثم `python3 tools/verify_lesson.py .`، بلا منطق تحقق مكرر داخل الـworkflow. فأوامر §M هي هذان الأمران بعينهما لا أوامر مخترعة | Confirmed |
| 2026-08-30 | 6 | 6ebe8f5 | clean | أصول الدرس وmanifest | عدّ وبصمة | `git ls-files -- '*.svg' \| wc -l` و `git ls-files -s -- '*.svg' \| sha256sum` و `git ls-files -s docs/content/manifests/…/lesson-01.json` | خط أساس السلامة قبل التطبيق: 22 ملف SVG تحت assets/lessons/… لا تحت courses/، وبصمة فهرس الأصول 0bf7782af37faf016a43ae53db4ba59dc9eec3bd79d498599ede25ff77c2fce6، وblob الـmanifest 06c96f83a96dc643a65575004143764ad859400f. أي اختلاف بعد التطبيق يُسقط المرحلة | Confirmed |
| 2026-08-30 | 6 | 6ebe8f5 | clean | assets/css/parmaga.css | 437 و 595–615 | `sed -n '595,615p'` و `grep -n "viewer\|stage\|controls\|data-"` | القاعدة الوحيدة تحت [data-viewer-active] هي عند 602–604 وتضيف outline وoutline-offset فقط. لا قاعدة إخفاء ولا طي للقائمة الساكنة. والتعليقان عند 437 و600–601 يَعِدان بطيّ الصفحات وإخفائها، وهو وعد بلا تنفيذ. فصف 2026-08-30 المصنَّف Needs Verification عن معالجة الازدواج يتحول إلى مؤكَّد: المعالجة outline فقط، والازدواج المرئي قائم | Confirmed |
| 2026-08-30 | 6 | 6ebe8f5 | clean | assets/js/lesson-viewer.js | 117–147 و 626–729 | `sed -n` على النطاقين و `grep -n "setTimeout\|later("` | محرك الحركة سلسلة مؤقتات ذات نقطة اختناق واحدة: كل جدولة تمر حصريًا عبر later(gen, fn, delay) عند 117، ومؤشرات التقدم at وidx وbuffer محفوظة في closures حية لا يدمرها إلغاء المؤقت. فالإيقاف الحقيقي والاستئناف من الموضع ممكنان بتسجيل الاستمرارية عند الجدولة، دون إعادة بناء المحرك ودون Pause زائف | Confirmed |
| 2026-08-30 | 6 | 6ebe8f5 | clean | assets/js/lesson-viewer.js | 852–861 و 900–908 | `grep -n "location.hash\|hashchange\|popstate\|pushState\|replaceState"` | لا وجود لـpushState ولا replaceState ولا popstate في الملف إطلاقًا. goTo تُسند window.location.hash مباشرة عند 856، وهو السبب الميكانيكي لقفزة التمرير إلى المرساة الساكنة التي بلّغ عنها المالك — فتتحول من Reported إلى مفسَّرة من المصدر | Confirmed |
| 2026-08-30 | 6 | 6ebe8f5 | clean | assets/js/lesson-viewer.js | 765–768 و 910–922 | `sed -n '740,779p'` و `sed -n '900,939p'` | Reduced Motion يُكتشف بـmatchMedia عند 972 ويُطبَّق بتعطيل الأزرار: replay وskip وpen تُضبط disabled = state.reduced وتبقى ظاهرة. وapplyReduced يلغي كل شيء ويدمر القلم ويستعيد المحتوى. فصف Needs Verification عن سلوك تقليل الحركة يتحول إلى مؤكَّد، ومخالفته لمعيار «لا أدوات ميتة» ثابتة من المصدر | Confirmed |
| 2026-08-30 | 6 | 6ebe8f5 | clean | assets/js/lesson-viewer.js | 741 مقابل 836–846 | مقارنة مسارَي التراجع | عيب كامن: showStaticFallback يرفع data-viewer-active عند 741، بينما مسار فشل الجلب لصفحة واحدة عند 836–846 يخفي المسرح ولا يرفع السمة. وهو غير ضار اليوم لأن القاعدة outline فقط، لكنه يصبح فقدان محتوى فور تطبيق الطي. فتصحيحه شرط لازم لمعيار القبول 26 لا تحسين اختياري | Confirmed |
| 2026-08-30 | 6 | 6ebe8f5 | clean | الملفات الأربعة التنفيذية | — | `file` على index.html و lesson-viewer.js و parmaga.css و README.md | الأربعة CRLF بنسبة كاملة، موافقةً لعرف §2. فالتطبيق يجب أن يحافظ على \r\n، وأي تحويل إلى LF يُظهر الملفات كاملة في الـdiff ويبطل معنى قاعدة الستة ملفات | Confirmed |
| 2026-08-30 | 6 | 6ebe8f5 | clean | حزمة المرحلة 6 | — | لم تُطبَّق بعد | نتائج الاختبارات وverify_lesson.py وGate A والنشر والتحقق اليدوي وCLS ومدة حركة الصفحات الـ22 وقارئ الشاشة والهاتف الحقيقي: لم يُقَس أي منها على الحزمة. لا يُكتب لها نجاح ولا إخفاق قبل التطبيق والقياس الفعلي | Unknown |
| 2026-08-30 | 6.1 | 398485d | clean | assets/css/parmaga.css | 486–570 مقابل 577–661 | `diff <(sed -n '486,570p') <(sed -n '577,661p')` | خرج فارغًا ثم IDENTICAL: كتلة أدوات العارض مكتوبة مرتين بتطابق حرفي كامل. الأثر البصري صفر بالبرهان لتطابق القواعد، والكلفة حجم زائد على شبكة بطيئة ودَين صيانة. حُذفت النسخة الثانية في 6d58236 وبقي `grep -c 'viewer-primary {'` يساوي 1 | Confirmed |
| 2026-08-30 | 6.1 | 398485d | clean | assets/css/parmaga.css و index.html | 115 و 444 و 12 | `sed -n '95,130p'` و `sed -n '435,456p'` و `grep -n '<body'` | لا نقطة كسر للجوال في الملف كله؛ النقطتان القائمتان min-width 800 و1100 تخدمان الصفحة الرئيسة. حشوة body ستةَ عشرَ وحشوة page-lesson main ستةَ عشرَ تقتطعان أربعة وستين بكسلًا من أصل 320، فيبقى للمسرح 256 ويهبط مقياس ملف 1080 إلى 23.7٪. وbody يحمل class page-lesson فعلًا فالمحدِّد نافذ | Confirmed |
| 2026-08-30 | 6.1 | a2d14b2 | clean | assets/css/parmaga.css | 699–713 | `git diff -U0 \| grep '^+'` | كتلة max-width 479px واحدة تصفّر padding-inline على page-lesson وتقلّصه إلى pg-space-1 أي ثمانية على page-lesson main. تقع بعد القاعدة الأساس عند 440 فتغلبها بترتيب المصدر، وقبل كتلة الطباعة فتبقى الطباعة آخر كلمة. المكسب المحسوب ثمانية وأربعون بكسلًا: 256 إلى 304 | Confirmed |
| 2026-08-30 | 6.1 | a2d14b2 | clean | العرض الحي عند 320px | — | مجسّ console يقرأ scrollWidth وinnerWidth وgetBoundingClientRect وgetComputedStyle | scrollWidth = innerWidth = 320 فلا فيض أفقي؛ وpadding-inline لـbody صفر ولـpage-lesson main ثمانية؛ وعرض lesson-page-image أربعة وثلاثمائة. فمكسب الثمانية والأربعين بكسلًا مُثبت تجريبيًا: 256 إلى 304 بزيادة 18.75٪. وقيمة stage = HIDDEN وضع ساكن افتراضي لا عطل | Confirmed |
| 2026-08-30 | 6.1 | a2d14b2 | clean | العارض على العرض الحي | — | مجسّ console يقرأ وجود lesson-stage وحالة lesson-viewer-controls وlesson-stage-svg | المسرح منشأ، وطبقة التحكم ظاهرة غير hidden، وSVG محمَّل. فالتهيئة نجحت ولا مسار فشل. والمجسّ الأول الذي قرأ data-viewer-active من documentElement كان خاطئًا: السمة تُرفع على ol.lesson-pages لا على html | Confirmed |
| 2026-08-30 | 6.1 | c7fb02e | clean | مستودع parmaga | — | `git log --oneline -6 origin/main` و `git branch -r --contains a2d14b2` و `git pull --ff-only` | حزمة 6.1 مدموجة: PR #10 بmerge commit 61a72c3، وPR #9 بmerge commit c7fb02e وهو رأس main. والتحديث المحلي fast-forward من 398485d بثلاثة ملفات: parmaga.css والدفتر وADR-0009 الجديد | Confirmed |
| 2026-08-30 | 6.1 | c7fb02e | clean | GitHub Actions API | — | `GET /repos/amr-abd-elsalam/parmaga/actions/runs` | Gate A بعد الدمج على main: run 33303393733، workflow «Verify lessons»، event push، head_sha c7fb02e، run_number 21، conclusion success | Confirmed |
| 2026-08-30 | 6.1 | c7fb02e | clean | النشر الحي | — | `GET https://parmaga.com/` و `GET https://parmaga.com/sitemap.xml` | صفحة الدرس يتيمة: الصفحة الرئيسة لا تحمل أي وصلة إليها، وsitemap.xml يعيد 404. فلا وصول إلا بلصق الرابط الكامل، ولا فهرسة. انحراف مفتوح مسجَّل للقرار لا منفَّذ هنا | Confirmed |
| 2026-08-30 | 6.1 | 398485d | clean | assets/css/parmaga.css | 681 | `grep -n 'aspect-ratio'` | lesson-stage يحمل aspect-ratio 1080/1350، فنسبة الأبعاد محجوزة قبل وصول الصفحة كما يلزم ADR-0008 §11. والصور الـ22 تحمل width وheight صريحين. فشرط CLS مؤمَّن بنيويًا، وإن بقي الرقم نفسه غير مقاس | Confirmed |
| 2026-08-30 | 6.1 | 398485d | clean | assets/css/parmaga.css | 211–215 | `grep -n 'focus-visible'` | مؤشر التركيز معرَّف بمحدِّد واحد يشمل a وbutton وsummary، لا بقاعدة منافسة، مطابقًا لـADR-0007 §12. وoutline مستبدَل لا ملغى | Confirmed |
| 2026-08-30 | 6.1 | 398485d | clean | assets/css/parmaga.css | 15–21 | حساب نسب التباين من القيم الفعلية | navy-700 على paper يعطي 8.51:1 وslate-600 يعطي 7.18:1، وكلاهما يتجاوز WCAG AA إلى AAA. الزر المعطَّل بعد opacity 0.55 ينزل إلى 2.55:1 وهو مستثنى صراحة لأن حالته معلنة بسمة disabled لا باللون. والحدّ pg-rule يعطي 1.31:1 فيكاد يختفي، وهو تجميلي مسجَّل ولم يُصلح | Confirmed |
| 2026-08-30 | 6.1 | 398485d | clean | assets/js/lesson-viewer.js | 659–666 و 821 | `sed -n '655,748p'` | finish يخفي القلم ويصفّر running وpaused ويمحو resume قبل استدعاء onDone، فيتحقق شرط التعطيل عند 821 لحظة إعلان اكتمل العرض. فبند اكتمال العرض مطابق لـADR-0008 §5، والاشتباه السابق بزر يبقى مفعَّلًا منتفٍ | Confirmed |
| 2026-08-30 | 6.1 | 398485d | clean | assets/js/lesson-viewer.js | كامل الملف | `grep -nE 'focus\(\)\|scrollIntoView'` | لا وجود لأي استدعاء focus في الملف إطلاقًا، فسرقة التركيز مستحيلة بنيويًا لا مستبعدة. وscrollIntoView في موضع يتيم عند 801 محكوم بعلم alignOnFirstMount الذي يُضبط من وجود fragment ويُطفأ قبل التنفيذ: محاذاة واحدة عند فتح page-N، ولا تمرير إطلاقًا بلا fragment | Confirmed |
| 2026-08-30 | 6.1 | 398485d | clean | مراجعة UX/UI للمرحلة 6 | — | لم يُنفَّذ | معاينة الطباعة وحجب الشبكة والرجوع والتقدم والرابط المباشر page-7 ورقم CLS المقاس ومخرجات الConsole في جلسة كاملة وقارئ الشاشة والهاتف الحقيقي: لم يُقَس أي منها. لا نجاح ولا إخفاق | Unknown |
| 2026-08-31 | 6.2 | 2a2b79d | clean | مستودع parmaga | — | `python3 -m unittest discover -s tests -p 'test_*.py' -v` و`python3 tools/verify_lesson.py .` قبل التعديل | خط أساس أخضر قبل أي تغيير: 61/61 OK وRESULT: PASS (0 errors). فأي إخفاق لاحق منسوب إلى تعديل V1 وحده | Confirmed |
| 2026-08-31 | 6.2 | 2a2b79d | clean | docs/ai/AI_ARCHITECT_PROTOCOL.md | — | `ls -1 docs/ai` و`grep -rn 'AI_ARCHITECT_PROTOCOL'` | المسار الوارد في برومبت التنفيذ خاطئ: الملف في جذر المستودع لا في docs/ai. لا فقدان ولا حذف | Confirmed |
| 2026-08-31 | 6.2 | f990782 | clean | assets/js/lesson-viewer.js | 812–835 و1026–1042 قبل التعديل | `sed -n '540,1191p'` | ثلاث فجوات امتثال في المصدر قبل V1: نص «استئناف العرض» بدل «متابعة العرض» و«العودة إلى العارض» بدل «العودة إلى العارض التفاعلي»، وانعدام أي مسار لبدء الحركة بطلب صريح لأن زر التشغيل يُعطَّل عند الخمول، وإعلان تغيّر السرعة وحالة القلم في role=status خارج قائمة ADR-0010 §14 | Confirmed |
| 2026-08-31 | 6.2 | f990782 | clean | assets/js/lesson-viewer.js | كامل الملف قبل التعديل | `grep -cE 'aria-expanded\|aria-controls'` | النتيجة صفر: لا إدارة إظهار ولا تركيز ولا Escape في المصدر السابق، فكل عقد ADR-0009 للتحكم عمل جديد لا تعديل قائم | Confirmed |
| 2026-08-31 | 6.2 | f990782 | clean | مستودع parmaga | — | `git diff --check` ثم `git -c core.whitespace=cr-at-eol diff --check` ثم `git diff -U0 \| grep -cE '^\+[^+].*[ \t]$'` | كل ملفات الشجرة CRLF وكل ملف متسق داخليًا: CR يساوي عدد الأسطر تمامًا في الملفات الثلاثة. الإبلاغ كان عن CR وحده لا عن مسافة طرفية حقيقية بدليل صفر مطابقة في الفحص المستقل عن git. وضُبط core.whitespace=cr-at-eol محليًا وغير متعقَّب، فعاد diff --check نظيفًا. الشرط سابق لهذا العمل بدليل أن blob README عند 8da4917 يعطي 180 سطرًا كلها CRLF | Confirmed |
| 2026-08-31 | 6.2 | f990782 | clean | مستودع parmaga | — | `git diff --check` و`unittest` و`verify_lesson.py` بعد V1 | البوابات الثلاث ناجحة بعد التعديل: 61/61 OK وPASS بصفر أخطاء وdiff نظيف | Confirmed |
| 2026-08-31 | 6.2 | f990782 | clean | مستودع parmaga | — | `git diff --name-only -- '*.svg' 'manifest*' tools tests .github CNAME .gitattributes docs/decisions` | المخرج فارغ: صفر مساس بأي SVG أو manifest أو أداة أو اختبار أو سير عمل أو ADR. والفرق أربعة ملفات مسموحة: index.html وparmaga.css وlesson-viewer.js وREADME.md بمجموع 366 إضافة و84 حذفًا | Confirmed |
| 2026-08-31 | 6.2 | f990782 | clean | صفحة الدرس والملفات الثلاثة | — | `grep -c` للأدوات و`grep -o 'id="[^"]*"' \| uniq -d` و`grep -c 'viewer-more\|data-viewer-motion'` | مصدر حقيقة واحد مثبت: عقدة واحدة لكل أداة، وصفر IDs مكررة، وصفر بقايا للبنية القديمة في الملفات الثلاثة، وaria-expanded مع aria-controls على زرين لا ثالث | Confirmed |
| 2026-08-31 | 6.2 | f990782 | clean | assets/js/lesson-viewer.js | خمسة عشر موضعًا | `grep -n 'setStatus'` | محتوى role=status محصور في: تغيّر الصفحة والتحميل والتشغيل والإيقاف والاستئناف والاكتمال والتخطي وتقليل الحركة والفشل. صفر إعلان للسرعة أو القلم أو فتح اللوحات. مطابق لقائمة ADR-0010 §14 المسموحة | Confirmed |
| 2026-08-31 | 6.2 | f990782 | clean | واجهة GitHub — فحوص الـPR | — | لم يُنفَّذ أمرًا؛ المصدر واجهة GitHub Checks | Gate A ناجحة على الـPR: فحص واحد مطلوب باسم Verify lessons / Gate A - Lesson verification (pull_request)، ناجح في 5 ثوانٍ، ولا فحص آخر | Confirmed |
| 2026-08-31 | 6.2 | f990782 | clean | قياس حي في DevTools | — | سكربت قياس في Console عند 320 و360 و390 و768 و1280 في النمطين | انتفاء الفيض الأفقي مطلقًا: hOverflow صفر في العروض الخمسة وفي النمطين. وكل هدف ظاهر في كتلة التحكم لا يقل عن 44×44 في كل عرض. وعند 320 و360 و390 و768 زران عائمان فقط بقياس 44×44 وفاصل 8 وصندوق حاصر 96×44، أي داخل سقف 104×104 المقرر في ADR-0010 §13 | Confirmed |
| 2026-08-31 | 6.2 | f990782 | clean | قياس حي في DevTools | — | القياس نفسه عند 1280 | التحكم داخل التدفق على الشاشات الواسعة: الزران بـdisplay:none، واللوحتان مفتوحتان بارتفاع 46 و45 بكسل أي صف واحد لكل لوحة بلا التفاف، مع صفر فيض أفقي وصفر هدف تحت 44. فشرط ADR-0010 §8 لظهور الأدوات الثانوية داخل التدفق متحقق قياسًا عند 1280، ويبقى تكبير 200% وحده غير مقيس | Confirmed |
| 2026-08-31 | 6.2 | f990782 | clean | قياس حي في DevTools | — | القياس نفسه عند 768 مع لوحة التنقل مفتوحة | ارتفاع اللوحة المفتوحة 74 بكسل مقابل سقف 358 أي نصف viewport، فميزانية 50dvh متحققة عند 768. ولوحة واحدة مفتوحة والأخرى hidden في الوقت نفسه، فقاعدة اللوحة الواحدة متحققة في القياس لا في الكود وحده | Confirmed |
| 2026-08-31 | 6.2 | f990782 | clean | قياس حي في DevTools | — | نسبة scrollHeight إلى innerHeight في النمطين | دليل يخص V2 لا V1: النسبة في النمط التفاعلي بين 1.56 و2.03، وفي نمط الدرس الكامل بين 22.97 و31.83. وشرط أهلية زر الأعلى في ADR-0010 §11 هو أربعة أمثال ارتفاع viewport، فالزر لن يصبح مؤهلًا في النمط التفاعلي على أي من العروض الخمسة، وسيظهر في نمط الدرس الكامل وحده. لا يخالف «يعمل في النمطين» لأن العمل مشروط بالأهلية، لكنه يحصر الأثر العملي في نمط واحد | Confirmed |
| 2026-08-31 | 6.2 | f990782 | clean | قياس حي في DevTools | — | لم يُنفَّذ | ميزانية §13 عند فتح لوحة على 320 تحديدًا: لم تُفتح أي لوحة في جولات 320، فارتفاع اللوحة وعدم حجب سطر الحالة وقابلية تمريرها عند أضيق عرض غير مقيسة | Unknown |
| 2026-08-31 | 6.2 | f990782 | clean | صفحة الدرس | — | لم يُنفَّذ | تكبير 200% عند 1280 و390، ومعاينة الطباعة، والهاتف الحقيقي في portrait وlandscape، وTab وEscape وعودة التركيز إلى زر disclosure، وTab للخروج من اللوحة بلا حصر، وتغيير viewport مع تركيز داخل التحكم، وسلوك Reduced Motion على متصفح حقيقي، ورقم CLS المقاس، وسجل Console في جلسة كاملة، وقارئ الشاشة: لم يُقَس أي منها. لا نجاح ولا إخفاق | Unknown |
| 2026-08-31 | 6.2 | f990782 | clean | AI_ARCHITECT_PROTOCOL.md | 807–845 | `sed -n '807,845p'` | §21 تفرض قراءة الملفات فوق 120 سطرًا بنطاقات لا تتجاوز 40 سطرًا ولا تمنح استثناءً. وطُلب في هذه المرحلة نطاق 175 سطرًا ثم 651 سطرًا من lesson-viewer.js. يُقيَّد انحرافًا معلنًا عن §21 لا امتثالًا، وتبريره بترابط طبقة التحكم لا يرفع القاعدة | Confirmed |
| 2026-09-02 | 7-Closeout | 1ca43c1 | clean | مستودع parmaga | — | `git rev-parse HEAD` و `git status --porcelain` | HEAD = 1ca43c1348341deb67c0a9c78e587a35038d2508 والمخرج فارغ، فbaseline مصالحة الإغلاق مطابق للمتوقع والشجرة نظيفة قبل أي تعديل | Confirmed |
| 2026-09-02 | 7-Closeout | 1ca43c1 | clean | مستودع parmaga | — | `git rev-list --parents -n 1 HEAD` | أبوا الدمج efade0c38f682134aa3b2a1810eeba401c5cb127 و b845baede67f2c3b101972698942bba3c3372840، فالدمج merge commit حقيقي بأبوين لا squash ولا rebase | Confirmed |
| 2026-09-02 | 7-Closeout | 1ca43c1 | clean | مستودع parmaga | — | `git rev-parse b845bae^{tree} 1ca43c1^{tree}` | البصمتان متطابقتان عند 3ff8176e8e53636ddfdf20dbbe495b73ad641ab5، فالدمج لم يُدخل أي تغيير فوق commit التنفيذ ولم يُعدَّل شيء بعد الدمج | Confirmed |
| 2026-09-02 | 7-Closeout | 1ca43c1 | clean | فرق efade0c..b845bae | — | `git diff --name-only efade0c b845bae` | أربعة ملفات لا خامس لها: README.md وassets/css/parmaga.css وdocs/ai/ARCHITECT_EVIDENCE_LEDGER.md وdocs/decisions/ADR-0011-lesson-print-contract.md — وصفر SVG وصفر manifest وصفر tools وصفر tests وصفر .github | Confirmed |
| 2026-09-02 | 7-Closeout | 1ca43c1 | clean | فرق efade0c..b845bae | — | `git -c core.whitespace=cr-at-eol diff --check efade0c b845bae \| wc -l` | صفر — لا مسافة زائدة حقيقية في فرق المرحلة 7 | Confirmed |
| 2026-09-02 | 7-Closeout | 1ca43c1 | clean | tests/ | — | `python3 -m unittest discover -s tests -p 'test_*.py'` | Ran 61 tests in 2.155s — OK، وهو الأمر نفسه المعرَّف في .github/workflows/verify-lessons.yml السطر 42 | Confirmed |
| 2026-09-02 | 7-Closeout | 1ca43c1 | clean | tools/verify_lesson.py | — | `python3 tools/verify_lesson.py .` | Publication candidates: 1 — programming-ai-baccalaureate-2/term-1/chapter-01/lesson-01، وAll checks passed، وRESULT: PASS (0 errors)، وهو الأمر نفسه المعرَّف في workflow السطر 45 | Confirmed |
| 2026-09-02 | 7-Closeout | 1ca43c1 | clean | GitHub Actions REST العامة | — | `GET /repos/amr-abd-elsalam/parmaga/actions/runs/33467915910` | Gate A على رأس PR #14: run 33467915910، workflow «Verify lessons» بمسار .github/workflows/verify-lessons.yml، event pull_request، head_branch phase-7-print-contract، head_sha b845bae، run_number 31، status completed، conclusion success، من 03:54:47Z إلى 03:54:57Z | Confirmed |
| 2026-09-02 | 7-Closeout | 1ca43c1 | clean | GitHub Actions REST العامة | — | `GET /repos/amr-abd-elsalam/parmaga/actions/runs/33467942178` | Gate A بعد الدمج على main: run 33467942178، نفس الـworkflow، event push، head_branch main، head_sha 1ca43c1، run_number 32، status completed، conclusion success، من 03:55:12Z إلى 03:55:22Z | Confirmed |
| 2026-09-02 | 7-Closeout | 1ca43c1 | clean | GitHub REST العامة | — | `GET /repos/amr-abd-elsalam/parmaga/pulls/14` | PR #14 «fix(print): width-driven print contract, 22 sheets per lesson (ADR-0011)»: state closed، merged = true، merged_by = amr-abd-elsalam، merged_at = 2026-09-01T03:55:10Z، merge_commit_sha = 1ca43c1348341deb67c0a9c78e587a35038d2508، commits = 1، changed_files = 4، additions = 169، deletions = 4، author_association = OWNER — وعدد الملفات مطابق حرفيًا للإحصاء المحلي فتطابق مصدران مستقلان | Confirmed |
| 2026-09-02 | 7-Closeout | 1ca43c1 | clean | مستودع parmaga | — | `git ls-files -s assets/lessons \| wc -l` و `git rev-parse HEAD:<path>` | بصمات ما يجب ألا يتحرك في مصالحة الإغلاق: assets/lessons = 22 ملفًا بشجرة 19e1bc0b6d0e76d43a74f6dedf68811ff0d15725، وassets/css/parmaga.css = 0b9bb4b33a81af9aaa1e7e11acd18461c3730644، وassets/js/lesson-viewer.js = ede7bf9edabe463918539f89e8c1d21273400299، وADR-0011 = e1e901cddd780f6f7ff8deed3fb53f4d4a8a620e | Confirmed |
| 2026-09-02 | 7-Closeout | 1ca43c1 | clean | قرار المالك في جلسة 2026-09-02 — إعادة صياغة المنفِّذ لا نص حرفي | — | لم يُنفَّذ أمرًا؛ المصدر تصريح المالك | المالك قرر ألا يُنشأ ملف PDF، وصرّح بأنه شاهد النتيجة بصريًا وقبل إغلاق المرحلة 7 على هذا الأساس. ولا يوجد PDF في هذا المستودع ولا خارجه ضمن هذه المصالحة، ولا يوجد مخرج أداة لعدّ الصفحات، ولا يُدَّعى وجود أيهما | Reported |
| 2026-09-02 | 7-Closeout | 1ca43c1 | clean | معاينة طباعة المالك البصرية | — | لم يُنفَّذ أمرًا؛ ولا مخرج عدّ صفحات محفوظًا | أعداد الأوراق للأحجام الثلاثة: A5 = 22، وA4 = 22، وLetter = 22 — Reported / owner-accepted — not Confirmed by retained PDF measurement. وسابقة §10 سجّلت A5 وLetter من معاينة متصفح لا من عدّ PDF، وA4 لا سابقة تسجيل له وهذا أول تقييد له بتصريح المالك | Reported |
| 2026-09-02 | 7-Closeout | 1ca43c1 | clean | تقييم مخاطر مصالحة الإغلاق | — | لم يُنفَّذ | مخاطرة مقبولة معلنة: لا يوجد artifact PDF ولا قياس محفوظ قابل لإعادة التشغيل عبر محركات الطباعة. فأعداد الأوراق غير قابلة للتحقق المستقل من هذا المستودع، وأي انحراف في محرك طباعة أو إعداد هامش لن يُكتشف إلا بمعاينة بشرية جديدة. المالك قبل هذه المخاطرة صراحة وأغلق المرحلة عليها | Reported |
| 2026-09-02 | 7-Closeout | 1ca43c1 | clean | قرار المالك في جلسة 2026-09-02 — إعادة صياغة المنفِّذ | — | لم يُنفَّذ أمرًا؛ المصدر تصريح المالك | عقد الطباعة الحالي مجمد: ADR-0011 وكتلة @media print وقواعد @page لا يُعاد فتحها ولا تُعدَّل، ولا يُنشأ لها قرار معدِّل، إلا بطلب مستقل صريح من المالك. والتجميد يشمل المراحل اللاحقة فلا يمسّ أي منها الطباعة تلقائيًا | Reported |
| 2026-09-02 | 7-Closeout | 1ca43c1 | clean | §10 عقد التسليم النشط قبل هذه المصالحة | 494–508 | `sed -n '476,508p'` | بلوك دفتر التسليم كان عالقًا على المرحلة 6.2 بحالة «In Progress — الدمج موقوف … وPR #13 مفتوح غير مدموج». كان صحيحًا في تاريخه، وأبطله الواقع: دُمج PR #13 في efade0c كما يقيّده §2، ثم دُمجت المرحلة 7 في 1ca43c1. لا يُحذف النص التاريخي، ويُقيَّد إبطاله في §10 نفسه | Superseded |
| 2026-09-02 | 7-Closeout | 1ca43c1 | clean | docs/decisions/ و§2 | 63 | `grep -rn 'ADR-0012' --include='*.md' .` و `git ls-files 'docs/decisions/ADR-*.md' \| sort -V` | تصادم ترقيم مرصود لا محسوم: ADR-0012 مذكور في موضع واحد فقط هو سطر Next phase في §2 بوصفه رقمًا محجوزًا للمرحلة 8، ولا ملف قرار بهذا الرقم موجود، وأعلى قرار موجود فعليًا هو ADR-0011. فالرقم المتاح التالي لأي قرار جديد هو 0012 نفسه. لم يُحجز رقم ولم يُحسم التصادم في هذه المصالحة، وحسمه قرار مالك مستقل | Confirmed |
| 2026-09-02 | 7.1-ADR | f1ca028 | clean | مستودع parmaga | — | `git pull --ff-only origin main` و `git rev-parse HEAD` و `git status --porcelain` | baseline التسليم B مطابق للمتوقع: HEAD = f1ca028e141b57684cce45c326a810f529072ac6 بعد fast-forward من 1ca43c1 بملف واحد هو الدفتر (+53 −2)، والمخرج فارغ بعد إزالة tests/__pycache__ وtools/__pycache__ غير المتعقَّبين | Confirmed |
| 2026-09-02 | 7.1-ADR | f1ca028 | clean | GitHub REST العامة | — | `GET /repos/amr-abd-elsalam/parmaga/pulls?state=closed` | PR #15 «docs(ledger): close Phase 7 in the evidence ledger — reconciliation only»: state closed، merged_at = 2026-09-02T04:15:00Z، merge_commit_sha = f1ca028e141b57684cce45c326a810f529072ac6، رأس الفرع 6e9b7a9b22db60a5a4bdc193162ed30a5a60c6c3 | Confirmed |
| 2026-09-02 | 7.1-ADR | f1ca028 | clean | GitHub Actions REST العامة | — | `GET /repos/amr-abd-elsalam/parmaga/actions/runs?branch=main` | Gate A بعد دمج مصالحة المرحلة 7: run 33590087701، workflow «Verify lessons»، event push، head_branch main، head_sha f1ca028، run_number 34، status completed، conclusion success، من 04:15:02Z إلى 04:15:13Z | Confirmed |
| 2026-09-02 | 7.1-ADR | f1ca028 | clean | docs/decisions/ | — | `git ls-files 'docs/decisions/ADR-*.md' \| sort -V` | أحد عشر قرارًا، وأعلى رقم موجود فعليًا هو ADR-0011، فالرقم المتاح التالي 0012. ولم يظهر أي ADR أحدث، ولم يُفترَض الرقم بل قيس | Confirmed |
| 2026-09-02 | 7.1-ADR | f1ca028 | clean | صف 2026-09-02 الخاص بتصادم ترقيم ADR-0012 | — | قرار المالك الصادر في 2026-09-02 | التصادم المرصود صار محسومًا: ADR-0012 لـلمرحلة 7.1، وسطر Next phase في §2 يُصحَّح فتُزال إشارة الحجز دون حجز رقم بديل للمرحلة 8. فوصف «مرصود لا محسوم» بطل | Superseded |
| 2026-09-02 | 7.1-ADR | f1ca028 | clean | القرارات الأحد عشر | 3–5 | `grep -n -A2 '^## Status' docs/decisions/ADR-00*.md` | المفردة المعتمدة للحالة في المستودع هي Accepted في القرارات الأحد عشر كلها، والأحدثان ADR-0009 وADR-0010 بصيغة «Accepted — 2026-08-30.»، ويقرن ADR-0010 الحالة بجملة أن القرار توثيقي للاعتماد ولا يمنح إذن تنفيذ | Confirmed |
| 2026-09-02 | 7.1-ADR | f1ca028 | clean | AI_ARCHITECT_PROTOCOL.md | 263–300 | `sed -n '263,300p'` و `grep -n 'ADR'` | لا قاعدة في البروتوكول المعماري تمنع إصدار قرار بحالة Accepted مباشرة ولا تفرض حالة وسيطة. القسم 9 يمنع كتابة ملف Production أو Patch في مرحلة التصميم ولا يقيّد وسم الحالة، وإحالة ADR الوحيدة في البروتوكول تخص حل التعارض لصالح مصادر الحقيقة الأعلى. فحالة Accepted بإذن المالك موافقة للبروتوكول وللعرف | Confirmed |
| 2026-09-02 | 7.1-ADR | f1ca028 | clean | ADR-0010 | 168–223 | `sed -n '168,196p'` و `sed -n '196,223p'` | §7 يفرض مصدر حقيقة واحدًا وعقدة ومستمعًا واحدًا لكل أداة ويمنع نسخ responsive، وADR-0012 يبنى عليه ولا ينقضه. و§8 يشترط ظهور أدوات بعينها داخل التدفق على الشاشات الواسعة بشروط قياس، ولا يحمل نصًّا يقول «لوحتان مفتوحتان دائمًا». فالاستبدال الجزئي في ADR-0012 §1 مصوغ على نموذج العرض داخل التدفق وعلى التنفيذ المشتق منه المقيس عند 1280 في صف 2026-08-31، لا على نص لا يحمله القرار | Confirmed |
| 2026-09-02 | 7.1-ADR | f1ca028 | clean | ADR-0010 | 128–168 | لم يُقرأ | §5 «سياسة autoplay» و§4 «معاني حالات الحركة» لم يُقرأ نصهما في هذا التسليم. فصيغ ADR-0012 §1 قاعدة أسبقية محصورة بمجال نقطة البداية وautoplay ونموذج عرض الأدوات بدل استشهاد مسمّى، ويبقى تحويلها إلى استشهاد مسمّى معلّقًا على قراءة النطاق | Unknown |
| 2026-09-02 | 7.1-ADR | f1ca028 | clean | README.md | 72–82، 172–182 | `grep -n 'ADR-00' README.md` | فهرس القرارات قائم في موضعين: شجرة تنتهي عند ADR-0011 بمحرف `└──` عند السطر 82، وقائمة وصفية تنتهي عند السطر 182. فالفهرسة تقتضي تعديل الموضعين، وهو أقل تعديل وثائقي لازم | Confirmed |
| 2026-09-02 | 7.1-ADR | f1ca028 | clean | نطاق تسليم القرار | — | لم يُنفَّذ | حدود معلنة لهذا التسليم: صفر Production Code، وصفر ملف اختبار، وصفر مساس بـindex.html وassets/** و.github/** وtools/** وtests/** وADR-0011 و@media print و@page، ولا حجز رقم ADR لأي مرحلة تالية، ولا بدء للمرحلة 8. وADR-0012 لا يمنح إذن تنفيذ بنصه | Reported |
| 2026-09-02 | 7.1-ADR | f1ca028 | clean | ADR-0009 وADR-0012 | — | مقارنة نصية | توسعة نطاق معلنة لا استبدال مضمون: نموذج الزرين العائمين في ADR-0009 كان مقررًا للشاشات الصغيرة، ويصير في ADR-0012 النموذج الوحيد لكل المقاسات. وهذه التوسعة لم تُذكر في توجيه المالك الذي حصر الاستبدال الجزئي في ADR-0010، وهي لازم منطقي لبند «الأدوات عائمة على جميع أحجام الشاشة»، ومقيَّدة هنا لعلم المالك لا لتمريرها صامتة | Reported |
| 2026-09-02 | 7.1-ADR | f1ca028 | clean | Deferred Observations | — | `git status --porcelain` | ملاحظة مؤجلة: تشغيل Gate A محليًا يولّد tests/__pycache__ وtools/__pycache__ غير متعقَّبين فيتّسخ مخرج status. لا .gitignore يغطيهما. إضافة .gitignore خارج نطاق هذا التسليم ولم تُنفَّذ، وهي مسجَّلة لقرار مستقل | Reported |
| 2026-09-03 | 7.1-Closeout | f9df9df | clean | مستودع parmaga | — | `git checkout main && git pull --ff-only origin main` و `git rev-parse HEAD HEAD^{tree}` و `git status --porcelain=v1 --untracked-files=all \| wc -l` و `git rev-list --count main..origin/main` | baseline المصالحة مطابق للمتوقع: fast-forward من fe9f9cf إلى f9df9df بلا دمج، وHEAD = f9df9df4697bf407f1c3028c792cdf9e9d7994b8، وشجرته 1388fe1c862b3a546869c2cbef9ab046665ef1b4، ومخرج الحالة صفر سطر بما فيه غير المتعقَّب، وصفر فارق مع origin/main | Confirmed |
| 2026-09-03 | 7.1-Closeout | f9df9df | clean | مستودع parmaga | — | `git rev-list --parents -n 1 f9df9df` | أبوا الدمج fe9f9cfe25e91f82964d0059147d53f6beca5b87 و e640f1ae03f5493c22df91013ab3b7dfbacd8dd8 — merge commit حقيقي بأبوين لا squash ولا rebase، على عرف PR #13 حتى #17 | Confirmed |
| 2026-09-03 | 7.1-Closeout | f9df9df | clean | مستودع parmaga | — | `git log -1 --format=%P e640f1a` | commit التنفيذ له أب واحد هو fe9f9cfe25e91f82964d0059147d53f6beca5b87، فهو ليس دمجًا وهو جالس مباشرة فوق دمج القرار PR #16، والأب الأول للدمج مطابق له | Confirmed |
| 2026-09-03 | 7.1-Closeout | f9df9df | clean | مستودع parmaga | — | `git rev-parse e640f1a^{tree} f9df9df^{tree}` | البصمتان متطابقتان عند 1388fe1c862b3a546869c2cbef9ab046665ef1b4، فالدمج لم يُدخل أي تغيير فوق commit التنفيذ ولم يُعدَّل شيء بعد الدمج | Confirmed |
| 2026-09-03 | 7.1-Closeout | f9df9df | clean | فرق fe9f9cf..e640f1a | — | `git diff --name-only fe9f9cf e640f1a` و `git diff --shortstat fe9f9cf e640f1a` | خمسة ملفات لا سادس لها: assets/css/parmaga.css وassets/js/lesson-viewer.js وcourses/programming-ai-baccalaureate-2/term-1/chapter-01/lesson-01/index.html وdocs/ai/ARCHITECT_EVIDENCE_LEDGER.md وtests/test_lesson_ui_contract.py مُنشأً، بإحصاء 957 insertions(+) و 192 deletions(-) | Confirmed |
| 2026-09-03 | 7.1-Closeout | f9df9df | clean | فرق fe9f9cf..e640f1a | — | `git diff --name-only fe9f9cf e640f1a -- assets/lessons .github tools docs/decisions \| wc -l` و `git rev-parse f9df9df:assets/lessons f9df9df:docs/decisions/ADR-0011-lesson-print-contract.md` | G1 مستوفاة: صفر مسار في المجالات الأربعة، وشجرة assets/lessons = 19e1bc0b6d0e76d43a74f6dedf68811ff0d15725 وبصمة ADR-0011 = e1e901cddd780f6f7ff8deed3fb53f4d4a8a620e — مطابقتان حرفيًا لما قُيِّد في صف 2026-09-02 الخاص بمصالحة المرحلة 7 | Confirmed |
| 2026-09-03 | 7.1-Closeout | f9df9df | clean | assets/css/parmaga.css | 880 إلى نهاية الملف | `tail -n +880 assets/css/parmaga.css \| sha1sum` و `tail -n +880 assets/css/parmaga.css \| wc -l` و `sed -n '30,33p' tests/test_lesson_ui_contract.py` | G4 مستوفاة: البصمة f8bf32aa9b06dd8d72704d6abab9a37a987a14c3 و98 سطرًا، مطابقتان لثابتَي PRINT_BLOCK_SHA1 وPRINT_BLOCK_LINES في الاختبار. وكتلة @media print تبدأ عند السطر 880 والملف 977 سطرًا | Confirmed |
| 2026-09-03 | 7.1-Closeout | f9df9df | clean | tests/test_lesson_ui_contract.py | 454–466 | `sed -n '445,470p' tests/test_lesson_ui_contract.py` | حارس G4 مؤتمت لا تقريري: الاختبار يقرأ الملف بايتات، ويجد الموضع `\r\n@media print {`، ويهش من هناك إلى نهاية الملف بلا حد أدنى، ويؤكد عدد الأسطر والبصمة. فالكتلة مفتوحة من الأسفل، ويلزم أن تسبق أي قاعدة CSS جديدة السطر 880 وإلا كسرت البصمة بلا أي مساس بالطباعة. وتطبيع نهايات الأسطر قبل الهاش ينتج قيمة أخرى بنص وثيقة الاختبار | Confirmed |
| 2026-09-03 | 7.1-Closeout | f9df9df | clean | فرق fe9f9cf..e640f1a | — | `git -c core.whitespace=cr-at-eol diff --check fe9f9cf e640f1a \| wc -l` | G6 مستوفاة: صفر — لا مسافة زائدة حقيقية في فرق المرحلة 7.1، بالأمر المعتمد في §2 لا بالإعداد الافتراضي | Confirmed |
| 2026-09-03 | 7.1-Closeout | f9df9df | clean | الملفات الخمسة | عدّ فقط | `grep -c $'\r$' <file>` مقابل `grep -c "" <file>` | G5 مستوفاة: CRLF 100% في كلٍّ منها — parmaga.css 977/977، وlesson-viewer.js 1544/1544، وindex.html للدرس 575/575، وtest_lesson_ui_contract.py 505/505، والدفتر 611/611 | Confirmed |
| 2026-09-03 | 7.1-Closeout | f9df9df | clean | tests/ | — | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_*.py'` | G7a مستوفاة: Ran 124 tests in 2.461s — OK على baseline الدمج، وهو الأمر نفسه المعرَّف في .github/workflows/verify-lessons.yml. وارتفاع العدد من 61 إلى 124 مصدره ملف الاختبار المُنشأ في المرحلة 7.1 | Confirmed |
| 2026-09-03 | 7.1-Closeout | f9df9df | clean | tools/verify_lesson.py | — | `PYTHONDONTWRITEBYTECODE=1 python3 tools/verify_lesson.py .` | G7b مستوفاة: All checks passed for 1 publication candidate، وRESULT: PASS (0 errors) | Confirmed |
| 2026-09-03 | 7.1-Closeout | f9df9df | clean | GitHub Actions REST العامة | — | `GET /repos/amr-abd-elsalam/parmaga/actions/runs?head_sha=e640f1ae…` | Gate A على رأس PR #17: run 33613351199، workflow «Verify lessons» بمسار .github/workflows/verify-lessons.yml، event pull_request، head_branch feat/adr-0012-viewer-implementation، run_number 37، status completed، conclusion success، من 09:18:06Z إلى 09:18:14Z، وعدد النتائج على هذا الـSHA واحد لا غير | Confirmed |
| 2026-09-03 | 7.1-Closeout | f9df9df | clean | GitHub Actions REST العامة | — | `GET /repos/amr-abd-elsalam/parmaga/actions/runs?head_sha=f9df9df4…` | Gate A بعد الدمج على main: run 33613399178، نفس الـworkflow، event push، head_branch main، run_number 38، status completed، conclusion success، من 09:18:38Z إلى 09:18:46Z — التحقق ناجح على الفرع الرئيسي أيضًا | Confirmed |
| 2026-09-03 | 7.1-Closeout | f9df9df | clean | GitHub Actions REST العامة | — | الاستعلام أعلاه يعيد total_count = 2 على merge SHA، ولم يُقرأ سجل التشغيل الثاني | المستودع يملك workflowين فقط هما «Verify lessons» و«pages-build-deployment»، فالتشغيل الثاني يعود لworkflow النشر استنتاجًا لا قراءةً لسجله، ونتيجته غير مقروءة فلا تُوصف بنجاح ولا بفشل. وهو ليس فحصًا مطلوبًا فلا أثر له على بوابة الدمج — على سابقة صفَّي 2026-08-30 المقابلين | Inferred |
| 2026-09-03 | 7.1-Closeout | f9df9df | clean | GitHub REST العامة | — | `GET /repos/amr-abd-elsalam/parmaga/pulls/17` | PR #17 «feat(viewer): full-view default, unified floating controls, realistic pen (ADR-0012)»: state closed، merged = true، merge_commit_sha = f9df9df4697bf407f1c3028c792cdf9e9d7994b8، merged_at = 2026-09-02T09:18:36Z، commits = 1، changed_files = 5، additions = 957، deletions = 192، author_association = OWNER — والإحصاء مطابق حرفيًا للإحصاء المحلي فتطابق مصدران مستقلان | Confirmed |
| 2026-09-03 | 7.1-Closeout | f9df9df | clean | GitHub REST العامة | — | `GET /repos/amr-abd-elsalam/parmaga/pulls/16` | PR #16 «docs(adr): issue ADR-0012 — full-view default, explicit interactive session, unified floating controls»: state closed، merge_commit_sha = fe9f9cfe25e91f82964d0059147d53f6beca5b87 على base f1ca028، رأس الفرع 0d25310a911cc7f8e615d1468aa14a2ea41196e5، commits = 1، changed_files = 3، additions = 429، deletions = 2 — فتسليم القرار وتسليم التنفيذ منفصلان بـPRين لا واحد | Confirmed |
| 2026-09-03 | 7.1-Closeout | f9df9df | clean | §10 عقد التسليم النشط قبل هذه المصالحة | 583 و 599 | `sed -n '556,594p'` و `sed -n '595,611p'` | بلوكان في §10 بطلا معًا: بلوك تسليم القرار عند 583 يقول «In Progress — صدر ADR-0012 بحالة Accepted، ولم يُؤذن بالتنفيذ ولم يبدأ»، وبلوك التنفيذ عند 599 يقول «In Progress — التنفيذ مكتمل محليًا، والدمج موقوف على PR وGate A». كانا صحيحين في تاريخهما، وأبطلهما الواقع: أُذن بالتنفيذ ونُفِّذ في e640f1a ودُمج في f9df9df عبر PR #17 ونجحت Gate A على الرأس وعلى main. ولم يكن لبلوك 583 فقرة إبطال قبل خَلَفه بخلاف سابقتَي 560 و579، فأُضيفت هنا. ولا يُحذف نص تاريخي | Superseded |
| 2026-09-03 | 7.1-Closeout | f9df9df | clean | §10 بلوك التنفيذ | 600 و 602 | `sed -n '595,611p'` و `grep -c "7.1-Impl"` | البلوك النشط كان قالبًا نصف مُعبَّأ لا سجلًا مكتملًا: حقل HEAD بقي `<sha>` غير مُملأ، وحقل الأدلة يحيل إلى «صفوف §8 بوسم 7.1-Impl المؤرَّخة `<التاريخ>`»، والورود الوحيد للوسم 7.1-Impl في الملف كله هو هذا السطر نفسه — فلا صف واحد بهذا الوسم في §8. وصفر ورود لـe640f1a وf9df9df وأرقام الـruns في الدفتر قبل هذه المصالحة. فأدلة التنفيذ تُقيَّد هنا بوسم 7.1-Closeout | Confirmed |
| 2026-09-03 | 7.1-Closeout | f9df9df | clean | §7 جدول حالة المراحل | 247 | `grep -n "^\| 7.1 "` | صف المرحلة 7.1 كان `In Progress` وشرطه المكتوب هو إغلاق تسليم القرار وحده، ونصّه يشترط «إغلاق المرحلة كلها تنفيذًا لاحقًا بإذن مالك مستقل بعد دمج القرار». وقد استُوفي الشرطان: تسليم القرار دُمج في fe9f9cf عبر PR #16، والتنفيذ دُمج في f9df9df عبر PR #17. ونص الشرط الأصلي يبقى مقروءًا ولا يُحذف | Superseded |
| 2026-09-03 | 7.1-Closeout | f9df9df | clean | ADR-0012 | 146–158 | `sed -n '146,160p'` | انحراف مثبت بالنص لا بالنقل: §11 يقول حرفيًا «أشكال القلم ثلاثة: رصاص وهو الافتراضي، وحبر، وتحديد»، والمنفَّذ قلم واحد من سبعة أجزاء محلية بزر إظهار وإخفاء. ويتبع §11 فقرات مرتبطة بالأشكال الثلاثة — «التمييز بين الأشكال بالشكل مع اللون» و«إعادة التحميل تعيد الرصاص» — فأي تسوية رسمية تمسّها. والاختبارات الـ124 تمرّ كلها، أي أن العقد الاختباري النافذ يقنّن القلم الواحد بينما نص القرار يقنّن ثلاثة. لا تسوية في هذه المصالحة: لا Amendment ولا قرار مُبطِل ولا حجز رقم، وحسمها إذن مالك مستقل | Confirmed |
| 2026-09-03 | 7.1-Closeout | f9df9df | clean | ADR-0012 | 100–120 و 122–130 و 160–202 | `sed -n '100,122p'` و `sed -n '122,132p'` و `sed -n '160,203p'` | تصحيح توصيف سابق: لا مقطع في ADR-0012 مما قُرئ يعدّ «ثلاثة مسارات طيّ» عدًّا صريحًا. §7 موضوعه سقف اللوحة الواحدة ومسار الفتح الواحد واشتقاق aria-expanded وhidden من مصدر واحد. و§8 يعدّ أربعة مصادر لإعادة ضبط المؤقت هي click وتنشيط زر أو keydown فعّال وchange وfocusin، لا مسارات طيّ. و§9 يحمل مسار Escape. و§12 جدول انتقالات وضع لا انتقالات لوحة. فدعوى «§7 و§8 يعدّان ثلاثة مسارات» ساقطة الإسناد كما صيغت، ولا يُبنى تعديل رسمي على مقطع لا يحمل النص المدَّعى | Confirmed |
| 2026-09-03 | 7.1-Closeout | f9df9df | clean | ADR-0012 §7 و§8 مقابل التنفيذ | — | لم يُقرأ الكود ولا §13 ولا §16 ولا V1 | هل النقر خارج الطبقة انحراف عن ADR-0012 أصلًا: غير محسوم. §8 يحصر إعادة الضبط بالتفاعل «داخل أدوات التحكم» والنقر الخارجي خارجها، فامتناعه عن إعادة الضبط موافق للنص لا مخالف له. والقيد المرشَّح للاصطدام وحده هو «ولا تُفتح لوحة ولا تُغلق بمسار موازٍ» في §7، وهو يحرّم مسارًا موازيًا للإغلاق لا مُطلِقًا إضافيًا يستدعي المسار الواحد. فإن مرّ النقر الخارجي عبر دالة الإغلاق نفسها فهو امتثال، واحتمال أن يكون الانحراف المعلن في §10 مُبالغًا في إعلانه قائم. لا يُحسم في مصالحة إغلاق، ويلزمه قراءة الكود و§13 و§16 وV1 | Unknown |
| 2026-09-03 | 7.1-Closeout | f9df9df | clean | نطاق مصالحة الإغلاق | — | لم يُنفَّذ | حدود معلنة: الملف المتغيّر واحد هو دفتر الأدلة، وصفر تعديل runtime، وصفر مساس بـindex.html وassets/** وtools/** وtests/** و.github/** وADR-0011 و@media print و@page وأي ADR. ولا Amendment على ADR-0012، ولا حجز رقم قرار، ولا فتح للمرحلة 8، ولا تنفيذ لأي بند من بنود Unknown، ولا حذف فرع من الأحد عشر فرعًا القائمة | Reported |
| 2026-09-03 | 7.1-Closeout | f9df9df | clean | Deferred Observations | — | `git status --porcelain` بعد تشغيل الاختبارات | ملاحظة مؤجلة قائمة كما سُجِّلت في 2026-09-02: تشغيل Gate A محليًا يولّد tests/__pycache__ وtools/__pycache__ غير متعقَّبين ولا .gitignore يغطيهما، ويُتَّقى بـPYTHONDONTWRITEBYTECODE=1. وتضاف إليها ملاحظة نظافة الفروع: أحد عشر فرعًا محليًا وبعيدًا عشرة منها مدموجة ومنتهية، وحذفها يحتاج إذن مالك صريح لأنها مراجع تاريخية في الدفتر | Reported |
| 2026-09-03 | 7.2-ADR | 34e6571 | clean | مستودع parmaga | — | `git rev-parse HEAD` و `git rev-parse origin/main` و `git status --porcelain=v1 --untracked-files=all \| wc -l` | baseline المرحلة 7.2: HEAD = origin/main = 34e65716fb4ad9ba0a063efc480e8539895196cf، وحالة الشجرة صفر سطر بعد تحديث stat cache | Confirmed |
| 2026-09-03 | 7.2-ADR | 34e6571 | clean | مستودع parmaga | — | `git branch -a` | المرجعان الوحيدان هما main وremotes/origin/main؛ الفروع المنتهية حُذفت قبل هذه المرحلة | Confirmed |
| 2026-09-03 | 7.2-ADR | 34e6571 | clean | assets/css/parmaga.css | 880 إلى النهاية | `tail -n +880 assets/css/parmaga.css \| sha1sum` | بصمة عقد الطباعة f8bf32aa9b06dd8d72704d6abab9a37a987a14c3، ولم تتغير عن إغلاق 7.1 | Confirmed |
| 2026-09-03 | 7.2-ADR | 34e6571 | clean | docs/decisions | — | `grep -rn "Amendment\|Amends\|Supersede" docs/decisions/` و `git ls-files 'docs/decisions/ADR-*.md' \| sort -V \| tail -3` | لا ملف Amendment مستقل؛ السابقة هي ADR مستقل يحمل Amends في ADR-0011، وأعلى رقم مستخدم ADR-0012، فالرقم ADR-0013 شاغر | Confirmed |
| 2026-09-03 | 7.2-ADR | 34e6571 | clean | ADR-0012 | 100–202 | قراءة §7 و§8 و§11 و§12 بنطاقات موجّهة | §7 يفرض مسار لوحة واحدًا، و§8 يفرض 8000ms ومصادر إعادة الضبط الأربعة، و§11 يفرض ثلاثة أشكال قلم، و§12 يمنع انتهاء مسار الدخول إلى التشغيل بلا تشغيل مستقل | Confirmed |
| 2026-09-03 | 7.2-ADR | 34e6571 | clean | assets/js/lesson-viewer.js | 935–1017 | قراءة `armPanelTimer` و`setOpenPanel` و`onDocumentClick` | مؤقت اللوحة يحرس بـstate.openPanel وحده بلا phase؛ والنقر الخارجي يستدعي setOpenPanel(null) نفسه ولا يكتب حالة اللوحة مباشرة ولا يعيد ضبط المهلة | Confirmed |
| 2026-09-03 | 7.2-ADR | 34e6571 | clean | assets/js/lesson-viewer.js | 1042–1310 | قراءة `updateButtons` ونجاح `loadPage` و`startAnimation` و`onToggleMode` | اسم الدخول القائم «العرض التفاعلي لهذه الصفحة»، ونجاح التحميل ينتهي إلى INTERACTIVE_IDLE، وبدء الحركة فعل ثانٍ، وزر الوضع أثناء التشغيل يعود إلى FULL ولا يعيد الحركة | Confirmed |
| 2026-09-03 | 7.2-ADR | 34e6571 | clean | tests/test_lesson_ui_contract.py | 145–365 | قراءة اختبارات المهلة والنقر الخارجي والقلم | الاختبار يفرض 8000 حرفيًا ووروده مرة واحدة؛ ويقنّن النقر الخارجي؛ ويقنّن قلمًا واحدًا واقعيًا بزر إظهار وإخفاء مع بقاء تسميتي الانحراف D3 وD4 في الوصف | Confirmed |
| 2026-09-03 | 7.2-ADR | 34e6571 | clean | خمسة ملفات ظهرت معدلة ثم استعيدت | — | مقارنة blob و`git hash-object` و`cmp` ثم `git update-index --refresh` | الملفات الخمسة مطابقة بايتيًا لـHEAD؛ ظهورها المعدل كان stat cache بائتًا على /mnt/i بعد تحويل EOL غير مقصود. انتهت المعالجة بشجرة نظيفة، وصفر staged وصفر untracked | Confirmed |
| 2026-09-03 | 7.2-ADR | 34e6571 | clean | عرف نهايات الأسطر | — | `git ls-files --eol` وعداد CRLF للملفات الثلاثة المستهدفة | المستودع مختلط: الملفات الخمسة المقيسة في معالجة baseline هي LF، بينما README والدفتر وADR-0012 هي CRLF 100%. يُحفظ عرف كل ملف ولا يُطبَّع المستودع | Confirmed |
| 2026-09-03 | 7.2-ADR | 34e6571 | clean | قرار المالك | — | نص المالك في جلسة 2026-09-03 | فُتحت المرحلة 7.2 واعتمد إصدار ADR-0013 مستقل يعدّل ADR-0012 وفق البنود الأربعة، مع اعتماد استعادة تغييرات EOL غير المقصودة | Reported |
| 2026-09-03 | 7.2-ADR | 34e6571 | clean | نطاق PR القرار | — | لم يُنفَّذ بعد | ثلاثة ملفات فقط: ADR-0013 وREADME والدفتر؛ صفر HTML وCSS وJavaScript واختبارات وworkflow وSVG وmanifest، والتنفيذ غير مأذون | Reported |
| 2026-09-04 | 7.2-Impl | 01f3d6a | clean | assets/js/lesson-viewer.js وtests/test_lesson_ui_contract.py | كامل الملفين | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_*.py'` | Ran 139 tests OK — 124 قائمة و15 جديدًا لعقد ADR-0013 | Confirmed |
| 2026-09-04 | 7.2-Impl | 01f3d6a | clean | tools/verify_lesson.py | — | `python3 tools/verify_lesson.py .` | RESULT: PASS (0 errors) لمرشح نشر واحد | Confirmed |
| 2026-09-04 | 7.2-Impl | 01f3d6a | clean | assets/css/parmaga.css | 880 إلى النهاية | `tail -n +880 assets/css/parmaga.css \| sha1sum` و `tail -n +880 assets/css/parmaga.css \| wc -l` | f8bf32aa9b06dd8d72704d6abab9a37a987a14c3 و98 سطرًا، مطابقتان لثابتَي الاختبار؛ وعقد الطباعة لم يُمَس | Confirmed |
| 2026-09-04 | 7.2-Impl | 01f3d6a | clean | assets/js/lesson-viewer.js وtests/test_lesson_ui_contract.py | 74 و1018 و187 و298 | `grep -rc -e "D3" -e "D4" -e "الانحراف" assets/js/lesson-viewer.js tests/test_lesson_ui_contract.py` | صفر مطابقة بعد ترقية المرجع إلى ADR-0013 §2 و§3؛ البندان 14 و15 من V1 مستوفيان، ولا assert كان معلقًا على التسميتين | Confirmed |
| 2026-09-04 | 7.2-Impl | 01f3d6a | clean | نطاق الفرق عن origin/main | — | `git diff --name-only 4f7e8c3..HEAD` و `git ls-files --eol` | ملفان اثنان فقط وw/crlf محفوظ فيهما — صفر CSS وHTML وSVG وmanifest وADR وtools و.github | Confirmed |
| 2026-09-04 | 7.2-Impl | 01f3d6a | clean | حدود التنفيذ في ADR-0013 | 398–436 | `git status -sb` و `git log --oneline origin/main -1` | الفرع feat/phase-7.2-adr-0013-implementation محلي بلا upstream، وorigin/main عند 4f7e8c3 وهو والد 01f3d6a؛ ولم تُشغَّل Gate A على هذا الالتزام | Confirmed |
| 2026-09-04 | 7.2-Closeout | 0f6cb3c | clean | مستودع parmaga | — | `git rev-parse HEAD` و `git show --stat HEAD` و `git status -sb` | merge commit حقيقي بأبوين 4f7e8c3 و70f3453، وثلاثة ملفات بإحصاء 228 إضافة و19 حذفًا، وmain = origin/main بشجرة نظيفة | Confirmed |
| 2026-09-04 | 7.2-Closeout | 0f6cb3c | clean | GitHub Actions | — | `curl -s .../actions/runs?per_page=12` | Gate A «Verify lessons» ناجحة على رأس الـPR 70f3453 في run 33897875834، وعلى main 0f6cb3c في run 33897910289؛ وpages build and deployment ناجح في 33897909049 | Confirmed |
| 2026-09-04 | 7.2-Closeout | 0f6cb3c | clean | GitHub REST — PR #20 | — | `curl -s .../pulls/20` و `curl -s .../pulls/20/files` | merged: True في 2026-09-04T16:56:40Z، وmerge_commit_sha = 0f6cb3c، وchanged_files = 3: lesson-viewer.js (68/14) والدفتر (25/0) وtest_lesson_ui_contract.py (135/5) | Confirmed |
| 2026-09-04 | 7.2-Closeout | 0f6cb3c | clean | حراس ما بعد الدمج على main | — | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_*.py'` و `python3 tools/verify_lesson.py .` | Ran 139 tests OK، وRESULT: PASS (0 errors) | Confirmed |
| 2026-09-04 | 7.2-Closeout | 0f6cb3c | clean | assets/css/parmaga.css | 880 إلى النهاية | `tail -n +880 assets/css/parmaga.css \| sha1sum` و `tail -n +880 assets/css/parmaga.css \| wc -l` | f8bf32aa9b06dd8d72704d6abab9a37a987a14c3 و98 سطرًا على baseline الدمج — عقد الطباعة لم يُمَس | Confirmed |
| 2026-09-04 | 7.2-Closeout | 0f6cb3c | clean | قرار المالك | — | نص المالك في جلسة 2026-09-04 | صدر إذن مستقل بتنفيذ ADR-0013 وbaseline عند 4f7e8c3 قبل الدفع؛ ونصّه الحرفي مقيَّد في §3، وتفسيره بوصفه إذنًا هو إعادة صياغة المنفِّذ لا نص المالك | Reported |
| 2026-09-04 | 7.2-Closeout | 0f6cb3c | clean | تسلسل الإذن الزمني | — | مراجعة تسلسل الجلسة مقابل ADR-0013 السطور 398–436 | التنفيذ المحلي سبق صدور الإذن، والإذن صدر قبل أي دفع أو PR؛ فالانحراف إجرائي في التوقيت لا في النطاق، ولم يصل أثر غير مأذون إلى origin | Confirmed |
| 2026-09-04 | 7.2-Closeout | 0f6cb3c | clean | §10 — بلوك تسليم 7.2-Impl | — | مقارنة حقل HEAD ببلوكات 6.2 و7 و7.1 | حقل HEAD في بلوك التنفيذ حمل 01f3d6a أي التزام الكود، بينما عرف البلوكات السابقة أن يحمل baseline العمل 4f7e8c3؛ والتصحيح مقيَّد هنا ولا يُحذف النص | Confirmed |
| 2026-09-04 | 7.2-Closeout | 0f6cb3c | clean | V2 — التحقق المتصفحي | ADR-0013 §V2 | لم يُشغَّل | بنوده كلها تبقى Unknown: بدء الحركة بإيماءة واحدة، ونقل التركيز إلى «إيقاف مؤقت»، وبقاء لوحة «كتابة»، وسلوك مهلة 5000ms بعد الإيقاف أو الاكتمال، وEscape، وreduced motion، والفشل الشبكي | Needs Verification |
| 2026-09-06 | 7.4-Closeout | 39875ec | clean | GitHub REST — commit bed266a| — | `curl -s .../commits/bed266ac81cac17685670bc8ab283aad44d5500f` | merge commit موقَّع verified=true بأبوين 5607bb1 و0103aa8، وشجرة 281db1d4، وstats صفر إضافة وصفر حذف، وملفاه بحالة renamed مع previous_filename في الجذر هما AI_ARCHITECT_PROTOCOL.md وAI_EXECUTOR_PROTOCOL.md — فالنقل حفظ هوية الـblob | Confirmed |
| 2026-09-06 | 7.4-Closeout | 39875ec | clean | GitHub REST — commit 39875ec| — | `curl -s .../commits/39875ec0f36670c4a88a8a3439af79cb3d22cd3e` | merge commit موقَّع verified=true بأبوين bed266a و2163af5، وشجرة ebeabb1e، وchanged_files = 4 هي README.md والبروتوكولان والدفتر، وقيد الدفتر وحده 21 إضافة و0 حذف | Confirmed |
| 2026-09-06 | 7.4-Closeout | 39875ec | clean | GitHub REST — Actions runs| — | `curl -s ".../actions/runs?branch=main&per_page=2"` و `curl -s .../actions/runs/34012133424` | Gate A أربع مرات بنتيجة success: 34012116341 run 51 event pull_request عند 0103aa8، و34012133424 run 52 event push عند bed266a، و34012639707 run 53 event pull_request عند 2163af5، و34012658726 run 54 event push عند 39875ec — كلها workflow «Verify lessons» | Confirmed |
| 2026-09-06 | 7.4-Closeout | 39875ec | clean | GitHub REST — branches| — | `curl -s ".../branches?per_page=20"` | بعد الحذف بقي فرع واحد هو main بحالة protected=true عند 39875ec، وزالت الفروع الثلاثة المدموجة من origin | Confirmed |
| 2026-09-06 | 7.4-Closeout | 39875ec | clean | حراس ما بعد الدمج محليًا على 39875ec| — | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_*.py'` و `python3 tools/verify_lesson.py .` | Ran 146 tests OK في 1.825s، وRESULT: PASS (0 errors) بمرشح نشر واحد هو programming-ai-baccalaureate-2/term-1/chapter-01/lesson-01 | Confirmed |
| 2026-09-06 | 7.4-Closeout | 39875ec | clean | نهايات الأسطر وسلامة الـstaging| — | `awk '!/\r$/ {print FILENAME " LF-only line: " NR}' ...` و `git -c core.whitespace=cr-at-eol diff --cached --check` | صفر سطر LF-only في الملفات الأربعة، وصفر إنذار whitespace بالإعداد المعتمد | Confirmed |
| 2026-09-06 | 7.4-Closeout | 39875ec | clean | زوال مراجع المسار القديم| README:56 | `grep -rn --exclude-dir=.git -e '^/AI_' -e '│   ├── AI_ARCHITECT' .` | مطابقة واحدة هي سطر شجرة README المتداخل تحت docs/ai، وصفر مرجع إلى الجذر — فشرط «صفر مرجع باقٍ» مستوفى | Confirmed |
| 2026-09-06 | 7.4-Closeout | 39875ec | clean | §8 — فجوة تغطية المرحلة 7.3| 588 | `grep -n '^\| 20' ... \| tail -6` | آخر صف أدلة قبل هذه المصالحة كان 7.2-Closeout بتاريخ 2026-09-04؛ فلا صف لـ7.3 ولا لمصالحة إغلاقها في §8، والفجوة تُقيَّد هنا ولا تُسَد بأثر رجعي في هذه المصالحة لخروجها عن نطاق 7.4 | Confirmed |
| 2026-09-06 | 7.4-Closeout | 39875ec | clean | انحرافات إجرائية | — | مراجعة تسلسل الجلسة | مرحلة واحدة نُفِّذت على PR-ين لا PR واحد، وبقاء PROJECT_VISION.md في الجذر بقرار مالك صريح، ورفض git branch -d مرتين بعلة not fully merged لمقارنته الفرع بمُتتبَّعه لا بـmain رغم إقرار رسالته merged to HEAD، وحُلّ بحذف الفرع البعيد ثم prune ثم -d بلا -D | Confirmed |

نُفِّذت أوامر §M من برومبت المرحلة وطابقت مخرجاتها معايير القبول، فحُوِّل صف الحزمة إلى `Confirmed` وأُضيف صف القياس المقابل له.

### مصالحة إغلاق المرحلة 3 — 2026-08-29

سبقت هذه المصالحةَ فجوةٌ بين الواقع والتوثيق: نُفِّذت المرحلتان 2 و3 ودُمجتا، بينما بقي الدفتر يصف المرحلة 2 بأنها لم تبدأ والمرحلة 3 بأنها محجوبة، وبقي README ينفي وجود أي ملف SVG أو مجلد `assets/lessons/`. صحّحت هذه المرحلة الوصف دون المساس بأي أصل أو manifest أو أداة تحقق أو workflow أو إعداد استضافة، ودون حذف النص التاريخي: ما بطل يُوسم `Superseded` ويبقى مقروءًا.

### مصالحة إغلاق المرحلة 5 — 2026-08-30

سبقت هذه المصالحةَ فجوةٌ بين الواقع والتوثيق: نُفِّذت المرحلة 5 ودُمجت في cf41d264 ونجحت Gate A مرتين وصار الرابط الدائم حيًّا، بينما بقي الدفتر يصف المرحلة 5 بأنها `In Progress`، ويثبّت عقد التسليم عند 8324aa0، ويقرر في §9 أنه «لم يُدمج شيء ولم يتغير HEAD وما زال الرابط يعيد 404». صحّحت هذه المصالحة الوصف وحده: لم يُمَس HTML ولا JavaScript ولا CSS ولا SVG ولا manifest ولا أداة التحقق ولا الاختبارات ولا workflow ولا CNAME ولا .gitattributes ولا إعدادات Pages ولا Ruleset، ولم يُنشأ ADR ولم يُعدَّل ADR-0007. ولم يُحذف نص تاريخي: ما بطل يُوسم `Superseded` ويبقى مقروءًا.

### مصالحة إغلاق المرحلة 7 — 2026-09-02

سبقت هذه المصالحةَ فجوةٌ بين الواقع والتوثيق: نُفِّذت المرحلة 7 في b845bae ودُمجت في 1ca43c1 عبر PR #14، ونجحت Gate A على رأس الـPR وعلى main، بينما بقي §7 يصف المرحلة 7 بأنها `In Progress`، وبقي §2 خاليًا من commit التنفيذ وbaseline الدمج وأرقام الـruns، وبقي §10 عالقًا على المرحلة 6.2 يقرر أن PR #13 مفتوح غير مدموج. صحّحت هذه المصالحة الوصف وحده: لم يُمَس HTML ولا CSS ولا JavaScript ولا SVG ولا manifest ولا أداة التحقق ولا الاختبارات ولا workflow ولا ADR-0011، والملف المتغير واحد هو دفتر الأدلة. ولم يُحذف نص تاريخي: ما بطل يُوسم `Superseded` ويبقى مقروءًا، وشرط الإغلاق الأصلي في §7 يبقى منصوصًا كما كُتب.

وحدّ هذا الإغلاق معلن: يشهد لعقد الطباعة البنيوي كما نصّ عليه ADR-0011، ولا يشهد لقياس محفوظ لأعداد الأوراق. شرط «22 ورقة بالضبط على A5 وA4 وLetter مقيسة بعدّ PDF» لم يُستوفَ، وتنازل المالك عنه صريحًا وقبل الإغلاق على أساس مشاهدة بصرية بلا إنشاء PDF. فالأعداد الثلاثة مقيَّدة `Reported / owner-accepted — not Confirmed by retained PDF measurement`، والمخاطرة المقبولة أنه لا يوجد artifact PDF ولا قياس محفوظ قابل لإعادة التشغيل عبر محركات الطباعة. وعقد الطباعة مجمد بعد هذا الإغلاق، فلا يُعاد فتحه إلا بطلب مستقل من المالك. ولا يفتح هذا الإغلاق أي مرحلة تالية، ولا يحجز رقم قرار، ولا يُنفَّذ منه أي بند من بنود `Unknown` القائمة.

### مصالحة إغلاق المرحلة 7.1 — 2026-09-03

سبقت هذه المصالحةَ فجوةٌ بين الواقع والتوثيق: صدر ADR-0012 ودُمج في fe9f9cf عبر PR #16، ثم نُفِّذت المرحلة 7.1 في e640f1a ودُمجت في f9df9df عبر PR #17، ونجحت Gate A على رأس الـPR وعلى main. بينما بقي §7 يصف المرحلة 7.1 بأنها `In Progress` بشرط إغلاق تسليم القرار وحده، وبقي §2 خاليًا من commit التنفيذ وbaseline الدمج وأرقام الـruns وسطرَي PR #16 وPR #17، وبقي §10 يحمل بلوكين بحالة `In Progress` أحدهما بلا فقرة إبطال قبل خَلَفه، وأحدثهما قالب نصف مُعبَّأ بحقل HEAD غير مُملأ وإحالة إلى صفوف §8 بوسم `7.1-Impl` لا وجود لها. صحّحت هذه المصالحة الوصف وحده: لم يُمَس HTML ولا CSS ولا JavaScript ولا الاختبارات ولا SVG ولا manifest ولا أداة التحقق ولا workflow ولا ADR-0011 ولا ADR-0012، والملف المتغير واحد هو دفتر الأدلة. ولم يُحذف نص تاريخي: ما بطل يُوسم `Superseded` ويبقى مقروءًا، وشرط الإغلاق الأصلي في §7 يبقى منصوصًا كما كُتب.

وحدّ هذا الإغلاق معلن: يشهد لما قِيس بأمر مُشغَّل — الحراسات السبع وGate A بمصدرين مستقلين — ولا يشهد لسلوك متصفحي. فبنود الفحص اليدوي تبقى `Unknown` كما هي، ولا يفتحها هذا الإغلاق. ويشهد لوجود انحرافين عن ADR-0012 لا لتسويتهما: نص §11 على ثلاثة أشكال قلم مقابل قلم واحد منفَّذ، وامتثال مسار الطيّ بالنقر خارج الطبقة غير المحسوم. ولم يُصَغ لهما Amendment ولا قرار مُبطِل، ولم يُحجز رقم قرار. وصُحِّح في هذه المصالحة توصيفٌ سابق كان يُنسب إلى §7 و§8 عدَّ ثلاثة مسارات طيّ، ولا يحمله نصّهما. ولا يفتح هذا الإغلاق أي مرحلة تالية، ولا يحذف فرعًا من الأحد عشر فرعًا القائمة.

### مصالحة إغلاق المرحلة 7.2 — 2026-09-04

أُغلقت المرحلة 7.2 على مرحلتين متمايزتين: تسليم قرار ADR-0013 دُمج في 4f7e8c3 عبر PR #19 بثلاثة ملفات هي القرار وREADME والدفتر، ثم صدر إذن مالك مستقل بالتنفيذ وbaseline عند 4f7e8c3، فنُفِّذ التنفيذ في التزامين على فرع feat/phase-7.2-adr-0013-implementation: 01f3d6a للكود والاختبارات، و70f3453 لقيد الأدلة، ودُمجا في 0f6cb3c عبر PR #20 بmerge commit حقيقي بأبوين. وانحصر الفرق في المسارات الثلاثة المنصوص عليها في حدود التنفيذ: lesson-viewer.js وtest_lesson_ui_contract.py والدفتر — صفر HTML وصفر CSS وصفر SVG وصفر manifest وصفر tools وصفر .github وصفر ADR.

وأُغلق بهذا التنفيذ انحرافا ADR-0012 اللذان بقيا معلقين منذ إغلاق 7.1: نصّ §11 على ثلاثة أشكال قلم مقابل قلم واحد منفَّذ، وامتثال مسار الطيّ بالنقر خارج الطبقة. أُغلقا نصًّا بترقية المرجع في التعليقات وdocstrings من تسميتي D3 وD4 إلى ADR-0013 §2 و§3، تنفيذًا للبندين 14 و15 من V1، ودون تغيير سلوكي — فلا assert كان معلقًا على التسميتين، وعدد الاختبارات ارتفع من 124 إلى 139 بخمسة عشر اختبارًا جديدًا لعقد الإيماءة الواحدة ومهلة 5000ms المعلَّقة أثناء التشغيل.

وحدّ هذا الإغلاق معلن: يشهد لما قِيس بأمر مُشغَّل — 139 اختبارًا وverify_lesson.py وبصمة الطباعة ونطاق الفرق وأرقام Gate A الثلاثة — ولا يشهد لسلوك متصفحي. فبنود V2 كلها تبقى Unknown كما نصّ عليها القرار، ولا يفتحها هذا الإغلاق ولا يُنفَّذ منها شيء.

ويقيَّد في هذه المصالحة انحراف إجرائي صريح: بدأ التنفيذ محليًا قبل استيفاء شرطَي «إعطاء baseline جديد» و«إذن مالك مستقل» المنصوص عليهما في قسم PR التنفيذ اللاحق من ADR-0013. وصدر الإذن والـbaseline من المالك قبل الدفع، فلم يصل أثر غير مأذون إلى origin، والانحراف في التوقيت لا في النطاق. ويقيَّد كذلك تصحيح اصطلاحي: حقل HEAD في بلوك تسليم 7.2-Impl حمل التزام الكود 01f3d6a بدل baseline العمل 4f7e8c3 الذي جرى عليه عرف البلوكات السابقة. لا يُحذف النص التاريخي في الحالين، ويُقرأ التصحيح هنا وفي §8.

ولا يفتح هذا الإغلاق أي مرحلة تالية: لا المرحلة 8 تبدأ، ولا رقم ADR يُحجز، ولا favicon ولا Open Graph ولا SEO ولا sitemap ولا فهارس الدروس، ولا يُعاد فتح قرار og:image، ولا يُحذف فرع من الفروع القائمة. وعقد الطباعة يبقى مجمدًا: ADR-0011 و@media print و@page لا تُفتح إلا بطلب مالك مستقل.


### Known Limitations للمرحلة 5 — مسجَّلة لا منفَّذة

هذه ديون معلنة، أُقرَّت مع الإغلاق ولم تُعالَج فيه. لا يجوز اشتقاق تعديل واجهة من وجودها هنا، ولا يفتح أي منها مرحلة.

- **دين 1 — Bug عالي: ازدواج مرئي.** ظهور المنصة التفاعلية والقائمة الساكنة معًا بعد نجاح التهيئة. الازدواج نفسه `Reported` من المالك ولم يُقَس هنا. والادعاء بأن المعالجة الحالية تضيف outline فقط `Needs Verification`: القاعدة عند parmaga.css:603–604 تضبط outline وoutline-offset، لكن محدِّدها لم يُقرأ ولم يُفحص وجود قاعدة إخفاء.
- **دين 2 — Bug عالي: كتابة الـhash.** goTo تكتب window.location.hash عند lesson-viewer.js:856 — `Confirmed` من المصدر. وارتباط ذلك بقفزة تمرير نحو المرساة الساكنة `Reported` من المالك، إذ لم تُقَس القفزة في هذه المصالحة.
- **دين 3 — Debt عالي: لا Pause/Resume.** المتاح إعادة وتخطٍّ لا إيقاف مؤقت واستئناف — `Confirmed` من HTML وJavaScript معًا.
- **دين 4 — Debt متوسط/عالي في تجربة الاستخدام والوصولية: Reduced Motion.** اكتشاف التفضيل `Confirmed` عند parmaga.css:607 وlesson-viewer.js:972. أما كونه يعطّل الإعادة والتخطي والقلم بدل تقديم واجهة ثابتة مبسطة بلا عناصر تحكم ميتة، فـ`Needs Verification` لأن السلوك لم يُقرأ.
- **دين 5 — Debt متوسط: لا وصول سريع لصفحة.** لا توجد وسيلة انتقال مباشر إلى صفحة بعينها، فالوصول الخطي إلى صفحة بعيدة يتطلب ضغطات متعددة — `Reported`.
- **دين 6 — Debt متوسط: حمل معرفي على الهاتف.** تعدد الأزرار في طبقة تحكم واحدة — `Reported`. وعدد الأزرار تحديدًا غير مقيَّد: القياس المتاح تسعة ورودات لسمات data-viewer- وهي ليست عدد أزرار.

حالات `Unknown` صراحةً — لم تُقَس ولا يجوز وصفها بنجاح ولا بإخفاق: السلوك على هاتف حقيقي، وإعداد تقليل الحركة على Windows، وإزاحة التخطيط التراكمية CLS، وتجربة قارئ الشاشة، والتكبير، والشبكة البطيئة.

### مجال المراجعة المعمارية المستقلة المقترح

Recommended area for independent architectural review: Mobile Lesson Viewer UX/UI

Status: Awaiting Independent Owner Approval — Not Opened

لا رقم مرحلة مخصَّص لهذا المجال، ولا ADR له. ولا وجود لـADR-0008 ولا اعتماد له. ولا يبدأ تنفيذ أي بند من الديون الستة من هذا الإغلاق.

### Deferred Observations

هذه ملاحظات مسجَّلة لا تُنفَّذ في هذه المرحلة، ولا تُحوَّل إلى تعديلات إلا بقرار مستقل:

- **Node.js 20 deprecation:** تصدر GitHub Actions تحذير إهمال لبيئة تشغيل Node.js 20 المستخدمة في الإجراءات المثبَّتة داخل workflow التحقق. التحذير لا يُفشل Gate A ولم يؤثر في أي run. الحالة `Reported`، والمعالجة مؤجلة إلى مرحلة صيانة مستقلة تراجع تثبيت إصدارات الإجراءات.
- **الفرع المحلي `phase-2-verification-gate-a`:** ما زال موجودًا محليًا عند 0de5f31 وupstream له محذوف. تنظيفه خارج نطاق هذه المرحلة ولم يُمَس.
- **صفحة عرض الدرس:** كانت غير موجودة عمدًا، وهذه الملاحظة الآن `Superseded` — 2026-08-30: أنشأتها المرحلة 5 ودُمجت في cf41d264، والرابط الدائم يعيد HTTP 200.
- **ترتيب المراحل في §6:** نص القاعدة يذكر `0 → 1 → 2 → 3 → 4` ولم يُحدَّث بعد تنفيذ المرحلة 5. تصحيح الصياغة خارج نطاق هذه المصالحة ولم يُمَس، وهو مسجَّل هنا لقرار مستقل.

قاعدة إنهاء التسلسل: SHA إغلاق أي مرحلة يُقيَّد في commit تدوين لاحق، ولا يُقيَّد SHA لـcommit التدوين نفسه، منعًا لتسلسل لا نهائي. commit التدوين ليس مرحلة ولا يفتح واحدة.

تعديل مسار التدوين بعد تفعيل Gate B — 2026-08-29: طُبِّقت هذه القاعدة قبل اليوم بدفعة مباشرة إلى main، وهو مسار صارت Gate B تمنعه. تبقى القاعدة نفسها بلا تغيير في مضمونها، ويتغير مسارها وحده: commit التدوين يمر عبر فرع وPR وGate A ناجحة مثل أي تغيير آخر. ولا يجوز لتنفيذه bypass ولا direct push ولا commit فارغ. ويبقى merge SHA لـPR التدوين نفسه غير مقيَّد نصًا، وهو موضع توقف التسلسل، ويُثبت خارجيًا عند الحاجة من تاريخ المستودع.

مدخل `ADR-0004 و ADR-0005` المؤرَّخ 2026-08-26 مصدره لصق نصي من مالك المشروع لا أمر `git show`، فيبقى `Needs Verification` حتى يُقرأ من الشجرة بأمر موجّه عند الحاجة إليه.

---

## 9. الأسئلة المفتوحة

وعاء تسوية ADR-0012 — `Resolved by owner decision` في 2026-09-03:

> اختار المالك ADR-0013 مستقلًا يعدّل ADR-0012 وفق البنود الأربعة في عقد التسليم، وفتح المرحلة 7.2 صراحةً. فلا يُنشأ ملف Amendment بلا رقم، ولا يُستخدم الرقم 0013 للمرحلة 8.

وتبقى المرحلة 8 — الهوية والمشاركة والسيو — غير مفتوحة. ويظل التعارض بين بطاقة مشاركة خاصة بكل درس وقرار §3 الحرفي «(ج): og:image صورة موقع واحدة ثابتة» محتاجًا قرار مالك مستقل قبل أي تنفيذ. والـfavicon يستخدم أصول الهوية القائمة وحدها إن فُتحت المرحلة، ولا يُقترح أصل بديل.

سؤال المرحلة 3 — `Resolved by execution` في 2026-08-29:

> هل اكتمال المرحلة 3 يعني نشر ملفات SVG فقط، مع بقاء permalink الدرس على 404، أم يجب أن يصبح permalink الدرس نفسه تجربة قابلة للزيارة؟

نُفِّذت المرحلة 3 بالنطاق الأضيق فعليًا: نُشرت الأصول وتُحقق منها، ولم تُنشأ صفحة درس. فكان الشق الأول هو الواقع المقيَّد آنذاك، وبقي الرابط الدائم على 404 بوصفه `expected-404` طوال المرحلتين 3 و4.

قيد نطاق زمني — 2026-08-30: وصف `expected-404` الآن `Superseded` بوصفه حالة راهنة. أنشأت المرحلة 5 صفحة الدرس ودُمجت، والرابط الدائم يعيد HTTP 200 بدليل مقيَّد في §8. ويبقى `expected-404` صحيحًا لمستويات الفهارس وحدها.

السؤال الذي كان مفتوحًا:

> متى تُنشأ صفحة عرض الدرس على المسار الدائم، وبأي شكل، ومن يعتمد ذلك؟

**حالته الآن: `Resolved by execution` في 2026-08-30 — القرار معتمد وتنفيذه مدموج ومتحقَّق منه.** يبقى التمييز بين المستويين مسجَّلًا لأنه كان جوهر الفجوة التي عالجتها مصالحة الإغلاق:

> **قرار معتمد:** صدر اعتماد المالك ببدء المرحلة 5، وصدر `ADR-0007` بحالة `Accepted` فحسم الشكل: صفحة ثابتة على مستوى الدرس وحده، تعرض الصفحات الـ22 عبر `<img>` بأبعاد صريحة وتحميل مؤجل، بمراسي `#page-1 … #page-22` وفق `ADR-0004 §14` بلا تصفير، ولكل صفحة نص كامل ثابت متاح دون JavaScript. وفوق ذلك عارض تفاعلي اختياري بملف JavaScript خارجي واحد، يجلب نسخة inline واحدة كحد أقصى للصفحة النشطة، ويعيد المحتوى الساكن كاملًا عند أي فشل. و`ADR-0007` هو القرار المستقل الذي تشترطه قائمة تحقق `ADR-0004` لأي تضمين inline، وهو يستجيب لنقاط `ADR-0004 §24` التسع، ويعدّل من `ADR-0003` بنود تأجيل JavaScript والحركة وسياسة التحميل وحدها دون بقيته ودون `ADR-0001`.

> **ما لم يكن قد تحقق عند تدوين القرار — `Superseded` في 2026-08-30:** نصّت هذه الفقرة على أنه «لا يوجد تحقق حي، ولم يُدمج شيء، ولم يتغير HEAD، وما زال الرابط الدائم يعيد 404». كانت صحيحة في تاريخها عند 8324aa0، وأبطلها التنفيذ: دُمجت المرحلة 5 في cf41d264 عبر PR #6 من implementation f7e1f467، ونجحت Gate A على الـPR وبعد الدمج، وأعاد الرابط الدائم HTTP 200 عند إعادة الجلب. والأدلة مقيَّدة في `§8` بعد الدمج والقياس الفعلي لا قبلهما، فالقاعدة نفسها لم تُخرق. ويبقى قيدها الأصلي ساريًا لكل تنفيذ لاحق.

الجزء الذي يبقى مفتوحًا ولا يحسمه `ADR-0007`:

> متى تُنشأ فهارس Course وTerm وChapter وفهرس `/courses/`، وما شكل التنقل بين الدروس؟ يبقى سلوك 404 على هذه المستويات صحيحًا ومقصودًا حتى قرار مالك مستقل ومرحلة مستقلة.

---

## 10. عقد التسليم النشط

يُملأ هذا القالب في نهاية كل رد عملي، ولا يتجاوز 25 سطرًا عند تعبئته.

```text
دفتر التسليم
المرحلة الحالية: <رقم واسم>
الحالة: <In Progress | Closed | Blocked | Awaiting Approval>
HEAD: <sha> | الفرع: <name> | الشجرة: <clean | dirty + الوصف>
الملفات المعدلة/المضافة: <قائمة قصيرة>
الأدلة الجديدة: <إشارة إلى صفوف §8 المضافة>
القرارات المعتمدة حرفيًا: <إشارة إلى §3 دون إعادة صياغة>
الأسئلة المفتوحة: <إشارة إلى §9>
الانحرافات: <لا يوجد | الوصف>
المرحلة التالية الوحيدة: <رقم واسم>
شرط بدء المرحلة التالية: <الاعتماد المطلوب>
الخطوة التالية الوحيدة: <أمر أو إجراء واحد>
```

دفتر التسليم
المرحلة الحالية: 6.2 — تنفيذ ADR-0009 (V1) وفق عقد ADR-0010، ومعالجة 6.2R لعقد الطباعة
الحالة: In Progress — الدمج موقوف على مراجعة أدلة 6.2R وبنود Unknown، وPR #13 مفتوح غير مدموج
HEAD: cd44530 (إصلاح CSS) ثم التزام استكمال الأدلة على الفرع نفسه | الفرع: feat/adr-0009-0010-lesson-viewer | الشجرة: clean
الملفات المعدلة في 6.2: index.html وparmaga.css وlesson-viewer.js وREADME.md والدفتر — خمسة لا سادس لها؛ و6.2R حصر تعديله في parmaga.css والدفتر
الأدلة الجديدة: صفوف §8 بوسم 6.2R — رصد All = 45 صفحة، والسبب المقاس، وBaseline Finding، ونتيجة 22 ورقة بعد الإصلاح
القرارات المعتمدة حرفيًا: ADR-0009 §1–§5 وADR-0010 §2–§10 و§13–§15، وقرار نطاق 6.2R في §3، وV2 لم يُنفَّذ
الأسئلة المفتوحة: §9 كما هي، بلا طيّ ولا إضافة
الانحرافات: الثلاثة المعلنة سابقًا كما هي، ويضاف رابع طباعي: استبعاد lesson-head وlesson-foot من الطباعة وحدها لأن 45 = 1 + 44 تُثبت أنهما يستهلكان ورقة، والعنوان محفوظ داخل page-001.svg
حالة التحقق: 61/61 OK وRESULT: PASS (0 errors) وdiff --check نظيف بـcr-at-eol، وصفر SVG وmanifest وADR وtools وtests و.github في الفرق، وGate A success على cd44530 — Gate A - Lesson verification
بنود Unknown الباقية: كما هي، وقد أُغلق منها بند معاينة الطباعة للمسار المصور على Chromium وحده
المرحلة التالية الوحيدة: مراجعة أدلة 6.2R واتخاذ قرار الدمج
شرط بدء المرحلة التالية: إذن مالك صريح، وV2 لا يبدأ قبله
الخطوة التالية الوحيدة: تسليم تقرير 6.2R إلى المالك
ورق الطباعة المعتمد: A5 — المعاينة 22 صفحة، والفسحة الرأسية 61px بعد قياس h2 = 40px؛ وLetter قيست 22 أيضًا بفضل max-height: 8.4in؛ وانحراف طباعي معلن: إعداد L المرجعي Letter والمالك اعتمد A5

قيد إبطال — 2026-09-02: بلوك «دفتر التسليم» أعلاه يصف المرحلة 6.2 بحالة `In Progress` وPR #13 مفتوحًا غير مدموج. كان صحيحًا في تاريخه، وهو الآن `Superseded`: دُمج PR #13 في efade0c، ثم نُفِّذت المرحلة 7 ودُمجت في 1ca43c1 عبر PR #14. لا يُحذف النص التاريخي، ويُقرأ البلوك التالي وحده بوصفه عقد التسليم النشط.

دفتر التسليم
المرحلة الحالية: 7 — عقد الطباعة (ADR-0011)
الحالة: Closed — 2026-09-02، مدموجة في 1ca43c1 عبر PR #14، والإغلاق توثيقي بلا أي تعديل runtime
HEAD: 1ca43c1348341deb67c0a9c78e587a35038d2508 | الفرع: main | الشجرة: clean
الملفات المعدلة/المضافة: docs/ai/ARCHITECT_EVIDENCE_LEDGER.md وحده في مصالحة الإغلاق — لا HTML ولا CSS ولا JavaScript ولا SVG ولا manifest ولا ADR
الأدلة الجديدة: صفوف §8 بوسم 7-Closeout المؤرَّخة 2026-09-02، وسرد مصالحة إغلاق المرحلة 7
القرارات المعتمدة حرفيًا: §3 بلا إضافة — قرار المالك في هذه المصالحة مقيَّد في §8 بإعادة صياغة المنفِّذ لا كنص حرفي
الأسئلة المفتوحة: §9 كما هي بلا طيّ ولا إضافة
الانحرافات: شرط «22 ورقة مقيسة بعدّ PDF» غير مستوفى وتنازل المالك عنه صريحًا؛ والأعداد Reported / owner-accepted — not Confirmed by retained PDF measurement؛ ولا PDF ولا مخرج عدّ صفحات
حالة التحقق: 61/61 OK وRESULT: PASS (0 errors) وdiff --check صفر بـcr-at-eol، وGate A success في 33467915910 و33467942178
المخاطرة المقبولة: لا artifact PDF ولا قياس محفوظ قابل لإعادة التشغيل عبر محركات الطباعة
عقد الطباعة: مجمد — ADR-0011 و@media print و@page لا يُعاد فتحها إلا بطلب مالك مستقل
بنود Unknown الباقية: كما هي، ولا يفتحها هذا الإغلاق ولا يُنفَّذ منها شيء
المرحلة التالية الوحيدة: لا شيء مفتوح — لا 7.1 ولا 8 يبدأ قبل اعتماد مالك مستقل، ولا رقم ADR محجوز
شرط بدء المرحلة التالية: دمج مصالحة الإغلاق، ونجاح Gate A على main، وإعطاء baseline جديد من المالك
الخطوة التالية الوحيدة: فتح PR مصالحة الإغلاق وانتظار Gate A

قيد إبطال — 2026-09-02: بلوك المرحلة 7 أعلاه اكتمل تنفيذه: دُمجت المصالحة في f1ca028 عبر PR #15 ونجحت Gate A على main في run 33590087701. فخطوته التالية مستوفاة، وهو الآن سجل تاريخي، ويُقرأ البلوك التالي وحده بوصفه عقد التسليم النشط.

دفتر التسليم
المرحلة الحالية: 7.1 — العرض الكامل الافتراضي والجلسة التفاعلية الصريحة وأدوات التحكم العائمة الموحدة
الحالة: In Progress — صدر ADR-0012 بحالة Accepted، ولم يُؤذن بالتنفيذ ولم يبدأ
HEAD: f1ca028e141b57684cce45c326a810f529072ac6 | الفرع: main | الشجرة: clean
الملفات المعدلة/المضافة: ADR-0012-full-view-default-and-unified-floating-controls.md وREADME.md والدفتر — ثلاثة لا رابع لها، وصفر Production Code وصفر ملف اختبار
الأدلة الجديدة: صفوف §8 بوسم 7.1-ADR المؤرَّخة 2026-09-02
القرارات المعتمدة حرفيًا: §3 يضم قرار المالك في الترقيم؛ وما سواه من قراراته في هذا التسليم مقيَّد في §8 بإعادة صياغة المنفِّذ
الأسئلة المفتوحة: §9 كما هي بلا طيّ ولا إضافة
الانحرافات: ثلاثة معلنة — الاستبدال الجزئي مصوغ على نص ADR-0010 §8 المقروء وعلى التنفيذ المقيس لا على نص «لوحتان مفتوحتان دائمًا» غير الموجود؛ وتوسعة نطاق ADR-0009 من الشاشات الصغيرة إلى كل المقاسات مقيَّدة لعلم المالك؛ وADR-0010 §5 و§4 لم يُقرأ نصهما فصيغت قاعدة أسبقية محصورة بالمجال بدل استشهاد مسمّى
حالة التحقق: تُقيَّد نتائج Gate A المحلي وGate A على PR بعد التشغيل الفعلي لا قبله
عقد الطباعة: مجمد — ADR-0011 و@media print و@page خارج النطاق بنص ADR-0012 §1
بنود Unknown الباقية: كما هي، ويضاف إليها نص ADR-0010 §4 و§5 غير المقروء
المرحلة التالية الوحيدة: تنفيذ المرحلة 7.1 وفق ADR-0012 — ولا يبدأ قبل إذن مالك مستقل، ولا تُفتح المرحلة 8، ولا يُحجز رقم ADR
شرط بدء المرحلة التالية: دمج ADR-0012، ونجاح Gate A على main، وإعطاء baseline جديد من المالك، وتأكيد رقم القرار الفعلي
الخطوة التالية الوحيدة: فتح PR القرار وانتظار Gate A

قيد إبطال — 2026-09-03: بلوك تسليم القرار أعلاه يصف المرحلة 7.1 بحالة `In Progress` وأنه «لم يُؤذن بالتنفيذ ولم يبدأ». كان صحيحًا في تاريخه، وهو الآن `Superseded`: دُمج ADR-0012 في fe9f9cf عبر PR #16، ثم أُذن بالتنفيذ ونُفِّذ في e640f1a. لا يُحذف النص التاريخي، ويُقرأ البلوك التالي بوصفه خَلَفه. ولم تكن له فقرة إبطال قبل هذه المصالحة، بخلاف سابقتَي 6.2 و7، وهذه الفقرة تسدّ ذلك.

دفتر التسليم
المرحلة الحالية: 7.1 — تنفيذ ADR-0012
الحالة: In Progress — التنفيذ مكتمل محليًا، والدمج موقوف على PR وGate A
HEAD: <sha> | الفرع: <name> | الشجرة: dirty — الملفات الخمسة أدناه، وpycache غير متعقَّب
الملفات المعدلة/المضافة: index.html وparmaga.css وlesson-viewer.js وtests/test_lesson_ui_contract.py والدفتر — خمسة لا سادس لها
الأدلة الجديدة: صفوف §8 بوسم 7.1-Impl المؤرَّخة <التاريخ>
القرارات المعتمدة حرفيًا: §3 بلا إضافة — إذن التنفيذ مقيَّد في §8 بإعادة صياغة المنفِّذ
الأسئلة المفتوحة: §9 كما هي بلا طيّ ولا إضافة
الانحرافات: اثنان جديدان عن ADR-0012 — §11 ينص على ثلاثة أشكال قلم والمنفَّذ قلم واحد من سبعة أجزاء محلية مع زر إظهار وإخفاء، لأن الأشكال الثلاثة قُرئت علامات موضع لا أقلامًا فأخلّت الوسيلةُ بغاية الوضوح؛ و§7 و§8 يعدّان مسارات الطيّ الثلاثة والمنفَّذ يضيف رابعًا هو النقر خارج الطبقة، يطوي ولا يفتح ولا يعيد ضبط المهلة فتبقى مصادر §8 الأربعة كما هي. وانحرافات تسليم القرار الثلاثة قائمة كما سُجِّلت
حالة التحقق: 124/124 OK وRESULT: PASS (0 errors) وdiff --check صفر بـcr-at-eol، وكتلة الطباعة ثابتة على f8bf32aa بـ98 سطرًا
عقد الطباعة: مجمد — لم تُمَس @media print ولا @page ولا ADR-0011
بنود Unknown الباقية: كما هي، ويضاف إليها الفحص اليدوي في المتصفح وسلوك النقر الخارجي على iOS
المرحلة التالية الوحيدة: لا شيء مفتوح — لا 8 تبدأ ولا رقم ADR يُحجز
شرط بدء المرحلة التالية: دمج التنفيذ، ونجاح Gate A على main، وإعطاء baseline جديد من المالك
الخطوة التالية الوحيدة: فتح فرع وPR وانتظار Gate A

قيد إبطال — 2026-09-03: بلوك المرحلة 7.1 أعلاه اكتمل تنفيذه: دُمج التنفيذ في f9df9df عبر PR #17 ونجحت Gate A على رأس الـPR في run 33613351199 وعلى main في run 33613399178. فخطوته التالية مستوفاة، وحقلا HEAD والأدلة فيه بقيا غير مُملأين، وهو الآن سجل تاريخي. ويُقرأ البلوك التالي وحده بوصفه عقد التسليم النشط.

دفتر التسليم
المرحلة الحالية: 7.1 — تنفيذ ADR-0012
الحالة: Closed — 2026-09-03، مدموجة في f9df9df عبر PR #17، والإغلاق توثيقي بلا أي تعديل runtime
HEAD: f9df9df4697bf407f1c3028c792cdf9e9d7994b8 | الفرع: main | الشجرة: clean
الملفات المعدلة/المضافة: docs/ai/ARCHITECT_EVIDENCE_LEDGER.md وحده في مصالحة الإغلاق — لا HTML ولا CSS ولا JavaScript ولا اختبارات ولا SVG ولا manifest ولا ADR
الأدلة الجديدة: صفوف §8 بوسم 7.1-Closeout المؤرَّخة 2026-09-03، وسرد مصالحة إغلاق المرحلة 7.1
القرارات المعتمدة حرفيًا: §3 بلا إضافة — ولا تعديل على ADR-0012 في هذه المصالحة
الأسئلة المفتوحة: §9 كما هي بلا طيّ ولا إضافة
الانحرافات: انحرافان عن ADR-0012 قائمان بلا تسوية — §11 ينص على ثلاثة أشكال قلم والمنفَّذ قلم واحد بزر إظهار وإخفاء، وهو مثبت بنص §11؛ ومسار الطيّ بالنقر خارج الطبقة غير محسوم امتثاله لأن §8 يحصر إعادة ضبط المؤقت بالتفاعل داخل أدوات التحكم. وتوصيف «§7 و§8 يعدّان ثلاثة مسارات طيّ» صُحِّح في §8: لا مقطع مقروء يعدّها عدًّا صريحًا
حالة التحقق: G1 صفر أثر، وG4 بصمة f8bf32aa بـ98 سطرًا، وG5 CRLF 100% في الخمسة، وG6 صفر بـcr-at-eol، وG7a 124/124 OK، وG7b RESULT: PASS (0 errors)، وGate A success في 33613351199 و33613399178
عقد الطباعة: مجمد — لم تُمَس @media print ولا @page ولا ADR-0011، وبصمة ADR-0011 e1e901cd ثابتة. وقيد نافذ مقيَّد في §8: كتلة الطباعة مفتوحة من الأسفل بحكم حارس G4، فأي CSS جديد يسبق السطر 880
بنود Unknown الباقية: الفحص اليدوي في المتصفح — امتداد القلم أسفل السطر عربيًا وإنجليزيًا، وتبدّل نص الزر، والنقر الخارجي على iOS واحتمال لزوم pointerdown بدل click، وEscape، ومهلة 8000ms؛ ونص ADR-0010 §4 و§5 غير المقروء؛ وامتثال النقر الخارجي لـ§7. لا يفتحها هذا الإغلاق ولا يُنفَّذ منها شيء
المرحلة التالية الوحيدة: لا شيء مفتوح — لا المرحلة 8 تبدأ، ولا رقم ADR يُحجز، ولا تسوية لانحرافَي ADR-0012 تُصاغ، ولا فرع يُحذف
شرط بدء المرحلة التالية: دمج مصالحة الإغلاق، ونجاح Gate A على main، وإعطاء baseline جديد من المالك، وتحديد نطاق صريح بين تسوية الانحرافات ونشر دروس جديدة
الخطوة التالية الوحيدة: فتح PR مصالحة الإغلاق وانتظار Gate A


قيد إبطال — 2026-09-03: بلوك إغلاق المرحلة 7.1 أعلاه كان العقد النشط عند baseline f9df9df، وأُبطلت خطوته التالية بدمج مصالحة الإغلاق في 34e6571 عبر PR #18، ثم باعتماد المالك فتح المرحلة 7.2 وإصدار ADR-0013. لا يُحذف البلوك التاريخي، ويُقرأ البلوك التالي وحده بوصفه عقد التسليم النشط.

دفتر التسليم
المرحلة الحالية: 7.2 — امتثال عقد العارض وبدء الحركة بإيماءة واحدة وتعليق مهلة الخمول
الحالة: In Progress — ADR-0013 Accepted، وتسليم القرار وحده مأذون؛ لا إذن تنفيذ
HEAD: 34e65716fb4ad9ba0a063efc480e8539895196cf | الفرع: main | الشجرة: clean
الملفات المعدلة/المضافة المأذونة: docs/decisions/ADR-0013-viewer-conformance-and-single-gesture-motion.md وREADME.md وdocs/ai/ARCHITECT_EVIDENCE_LEDGER.md — ثلاثة لا رابع لها
الأدلة الجديدة: صفوف §8 بوسم 7.2-ADR المؤرَّخة 2026-09-03
القرارات المعتمدة حرفيًا: أضيفت إلى §3 نصوص المالك الأربعة من جلسة المعاينة ونص اعتماد استعادة EOL وفتح 7.2 وإصدار ADR-0013
الأسئلة المفتوحة: وعاء التسوية حُسم بـADR-0013؛ والمرحلة 8 وتعارض og:image باقيان خارج النطاق
الانحرافات: انحراف القلم يُغلق بقرار القلم الواحد؛ والنقر الخارجي يُغلق امتثالًا لمسار setOpenPanel الواحد؛ ويُفتح التزامان مقترنان هما الدخول والتشغيل بإيماءة واحدة وتعليق مهلة اللوحة أثناء التشغيل مع خفضها إلى 5000ms
حالة التحقق قبل تعديل القرار: baseline نظيف عند 34e6571، وHEAD = origin/main، وبصمة الطباعة f8bf32aa بـ98 سطرًا؛ لم تُشغَّل الاختبارات أو verify_lesson.py بعد إنشاء حزمة القرار
عقد الطباعة: مجمد — صفر CSS، وصفر مساس بـ@media print أو @page أو ADR-0011
بنود Unknown الباقية: الفحص المتصفحي لبدء الحركة بإيماءة واحدة، ونقل التركيز، وبقاء لوحة كتابة أثناء التشغيل، ومهلة 5000ms بعد الإيقاف أو الاكتمال، وEscape وreduced motion والفشل الشبكي. ويسقط بند pointerdown على iOS بتأكيد المالك. ونص ADR-0010 §4 و§5 صار مقروءًا ومؤكدًا
المرحلة التالية الوحيدة: تسليم قرار المرحلة 7.2 عبر PR مستقل؛ لا يبدأ التنفيذ ولا المرحلة 8
شرط إغلاق تسليم القرار: diff محصور في الملفات الثلاثة، وCRLF محفوظ، وdiff --check صفر بـcr-at-eol، و124 اختبارًا OK، وverify_lesson.py PASS، وبصمة الطباعة ثابتة، وGate A ناجحة على PR وعلى main
شرط بدء التنفيذ اللاحق: دمج ADR-0013 ونجاح Gate A على main وإعطاء baseline جديد وإذن مالك مستقل
الخطوة التالية الوحيدة: تطبيق حزمة القرار على فرع جديد ثم تشغيل حراس القرار قبل أي commit

قيد إبطال — 2026-09-04: بلوك تسليم قرار المرحلة 7.2 أعلاه كان العقد النشط عند baseline 34e6571، وخطوته التالية استُوفيت: طُبِّقت حزمة القرار ودُمجت في 4f7e8c3 عبر PR #19. لا يُحذف النص التاريخي، ويُقرأ البلوك التالي وحده بوصفه عقد التسليم النشط.

دفتر التسليم
المرحلة الحالية: 7.2 — تنفيذ ADR-0013
الحالة: In Progress — التنفيذ مكتمل محليًا على فرع غير مدفوع، ولا دفع ولا PR قبل استيفاء شرطَي baseline والإذن المستقل
HEAD: 01f3d6ad39dcb6cadcad8caff353dac7b8ca4f1c | الفرع: feat/phase-7.2-adr-0013-implementation | الشجرة: clean
الملفات المعدلة/المضافة: assets/js/lesson-viewer.js وtests/test_lesson_ui_contract.py وdocs/ai/ARCHITECT_EVIDENCE_LEDGER.md — ثلاثة لا رابع لها، وهي عين المسارات الثلاثة المنصوص عليها في حدود ADR-0013
الأدلة الجديدة: صفوف §8 بوسم 7.2-Impl المؤرَّخة 2026-09-04
القرارات المعتمدة حرفيًا: §3 بلا إضافة — لا نص مالك جديد في هذا التسليم
الأسئلة المفتوحة: §9 كما هي بلا طيّ ولا إضافة
الانحرافات: انحراف إجرائي واحد معلن — بدأ التنفيذ قبل استيفاء شرطَي «baseline جديد من المالك» و«إذن مالك مستقل» في قسم PR التنفيذ اللاحق؛ والالتزام محلي غير مدفوع فالأثر قابل للتصحيح كليًا. وانحرافا ADR-0012 D3 وD4 أُغلقا نصًّا بترقية المرجع إلى ADR-0013 §2 و§3 تنفيذًا للبندين 14 و15 من V1
حالة التحقق: 139/139 OK وRESULT: PASS (0 errors) وdiff --check صفر بـcr-at-eol وw/crlf محفوظ، وبصمة الطباعة f8bf32aa بـ98 سطرًا؛ ولم تُشغَّل Gate A على هذا الالتزام لأنه غير مدفوع
تغطية V1: البنود 1–18 مستوفاة محليًا بأوامر مُشغَّلة؛ وV2 المتصفحي كله غير منفَّذ
عقد الطباعة: مجمد — صفر CSS، ولم تُمَس @media print ولا @page ولا ADR-0011
بنود Unknown الباقية: بنود V2 المتصفحية كما نصّ عليها ADR-0013 — بدء الحركة بإيماءة واحدة، ونقل التركيز إلى «إيقاف مؤقت»، وبقاء لوحة «كتابة»، وسلوك مهلة 5000ms بعد الإيقاف أو الاكتمال، وEscape، وreduced motion، والفشل الشبكي
المرحلة التالية الوحيدة: لا شيء مفتوح — لا المرحلة 8 تبدأ، ولا رقم ADR يُحجز، ولا favicon ولا Open Graph ولا sitemap
شرط بدء المرحلة التالية: إعطاء baseline جديد من المالك عند 4f7e8c3، وإذن مالك مستقل بتنفيذ ADR-0013
الخطوة التالية الوحيدة: عرض هذا الدفتر على المالك وانتظار الإذن — لا دفع ولا PR

قيد إبطال — 2026-09-04: بلوك تنفيذ المرحلة 7.2 أعلاه كان العقد النشط عند الالتزام المحلي 01f3d6a، وخطوته التالية استُوفيت: عُرض الدفتر على المالك فصدر الإذن المستقل وbaseline عند 4f7e8c3، ثم دُفع الفرع ودُمج في 0f6cb3c عبر PR #20 بعد نجاح Gate A على رأس الـPR. لا يُحذف النص التاريخي، ويُقرأ البلوك التالي وحده بوصفه عقد التسليم النشط.

دفتر التسليم
المرحلة الحالية: 7.2 — تنفيذ ADR-0013
الحالة: Closed — 2026-09-04، مدموجة في 0f6cb3c عبر PR #20، والإغلاق توثيقي بلا أي تعديل runtime
HEAD: 0f6cb3cde89e5ddbec5673d6016932460ae081f1 | الفرع: main | الشجرة: clean
الملفات المعدلة/المضافة: docs/ai/ARCHITECT_EVIDENCE_LEDGER.md وحده في مصالحة الإغلاق — لا HTML ولا CSS ولا JavaScript ولا اختبارات ولا SVG ولا manifest ولا ADR
الأدلة الجديدة: صفوف §8 بوسم 7.2-Closeout المؤرَّخة 2026-09-04، وسرد مصالحة إغلاق المرحلة 7.2
القرارات المعتمدة حرفيًا: أضيف إلى §3 نصّ إذن المالك بالتنفيذ الصادر في 2026-09-04
الأسئلة المفتوحة: §9 كما هي بلا طيّ ولا إضافة
الانحرافات: انحراف إجرائي واحد مقيَّد — سبق التنفيذُ المحلي صدورَ الإذن، وصدر الإذن قبل الدفع فلم يصل أثر غير مأذون إلى origin؛ وتصحيح اصطلاحي لحقل HEAD في بلوك 7.2-Impl. وانحرافا ADR-0012 D3 وD4 أُغلقا نصًّا بترقية المرجع إلى ADR-0013 §2 و§3
حالة التحقق: 139/139 OK وRESULT: PASS (0 errors) على baseline الدمج، وبصمة الطباعة f8bf32aa بـ98 سطرًا، وw/crlf محفوظ، وdiff --check صفر بـcr-at-eol، وGate A success في 33897875834 و33897910289
تغطية V1: البنود 1–18 مستوفاة بأوامر مُشغَّلة؛ وV2 المتصفحي كله غير منفَّذ ويبقى Unknown
عقد الطباعة: مجمد — لم تُمَس @media print ولا @page ولا ADR-0011، والبصمة ثابتة عبر 7.1-Closeout و7.2-ADR و7.2-Impl و7.2-Closeout
بنود Unknown الباقية: بنود V2 المتصفحية السبعة كما نصّ عليها ADR-0013؛ ولا يفتحها هذا الإغلاق
المرحلة التالية الوحيدة: لا شيء مفتوح — لا المرحلة 8 تبدأ، ولا رقم ADR يُحجز، ولا فرع يُحذف
شرط بدء المرحلة التالية: دمج مصالحة الإغلاق، ونجاح Gate A على main، وإعطاء baseline جديد من المالك، وتحديد نطاق صريح بين تنفيذ V2 المتصفحي ونشر دروس جديدة
الخطوة التالية الوحيدة: فتح PR مصالحة الإغلاق وانتظار Gate A

قيد انتقال — 2026-09-05: بلوك إغلاق المرحلة 7.2 أعلاه يبقى سجلًا تاريخيًا صحيحًا. بعد دمج مصالحة الإغلاق في db3866b صدر تكليف المالك الصريح بتنفيذ المرحلة 7.3 وADR-0014 ضمن خمسة ملفات محددة. لا يُحذف البلوك السابق، ويُقرأ البلوك التالي بوصفه عقد التسليم المحلي النشط.

دفتر التسليم
المرحلة الحالية: 7.3 — تنفيذ ADR-0014 لدلالة عناصر تحكم العارض
الحالة: In Progress — التنفيذ والتحقق الآلي مكتملان محليًا على main ذي شجرة عمل معدلة؛ لا commit ولا push ولا PR
HEAD baseline: db3866b8cdc9a0458056e2d105f979db5df50967 | الفرع: main | حالة الشجرة قبل التنفيذ: clean
الملفات المعدلة: assets/css/parmaga.css وtests/test_lesson_ui_contract.py وREADME.md وdocs/ai/ARCHITECT_EVIDENCE_LEDGER.md
الملف المنشأ: docs/decisions/ADR-0014-viewer-control-affordance.md
نطاق الأثر: خمسة ملفات مأذونة لا سادس لها؛ صفر تعديل في JavaScript وHTML وSVG وDependencies وأدوات البناء وworkflows والقرارات السابقة
التنفيذ: ظل سكون لـ.viewer-fab باستخدام var(--pg-shadow-panel)، وتحويم .viewer-fab و.viewer-btn داخل @media (hover: hover) and (pointer: fine)، وحالة :active داخلية باستخدام inset للعنصرين، بلا transform أو transition أو animation أو @keyframes جديد
الاختبارات قبل التنفيذ: 139/139 OK بأمر discovery المثبت؛ وأمر python3 -m unittest المجرد شغّل صفر اختبار، لذلك لا يُستخدم بوصفه المجموعة المعتمدة
الاختبارات بعد التنفيذ: 145/145 OK — ستة اختبارات عقد جديدة لـADR-0014؛ وحرس TestPrintContractFrozen منفردًا 2/2 OK
أداة التحقق: python3 tools/verify_lesson.py . أعطت RESULT: PASS (0 errors) لمرشح نشر واحد
حالة الفرق: git diff --check بلا خرج؛ والملفات القائمة الأربعة المستهدفة بقيت i/crlf وw/crlf، وADR-0014 الجديد CRLF
عقد الطباعة: مجمد — تبدأ @media print بعد الإضافات عند السطر 899، لكن محتواها البايتي بقي 98 سطرًا وبـSHA1 f8bf32aa9b06dd8d72704d6abab9a37a987a14c3؛ لم يُعدّل أي سطر داخلها ولا @page ولا ADR-0011
الملفات المحمية قبل/بعد: assets/js/lesson-viewer.js = 01422204dcd5876e5e37c5082b75a8da7efa752820fd2107a2a009a483b0003a، وindex.html = 38c46784253615fa89c6a8c775a948e31d62882c93444dfe44e4d2fbba0e9ef0؛ البصمتان متطابقتان قبل التنفيذ وبعده
عقود ADR-0013: PANEL_IDLE_MS = 5000 وPEN_PARTS وsetOpenPanel وarmPanelTimer باقية في JavaScript المحمي دون تعديل
الانحرافات: فشل أول تشغيل لاختبار جديد واحد لأن مساعد استخراج قاعدة CSS افترض بدء المحدد عند العمود الأول، بينما .page-lesson .viewer-fab متداخلة داخل @media screen؛ أُصلح أصغر جزء في المساعد الجديد لقبول المسافات الأفقية البادئة فقط، ثم نجحت الاختبارات الستة والمجموعة الكاملة. ولم يُعدّل أي اختبار سابق
تغطية V1: Confirmed — الاختبارات والمدقق وبصمة الطباعة والبصمات المحمية ونطاق الفرق وCRLF وفحص غياب مؤثرات الحركة من كتلة ADR-0014
تغطية V2: Unknown — لم يُنفذ فحص متصفحي فعلي للحاسب أو الهاتف أو الطباعة أو التركيز المرئي أو Reduced Motion، ولا يُدّعى نجاح بصري
بنود Unknown الباقية: وضوح ظل السكون والتحويم والضغط والتركيز في متصفح فعلي، وعدم تعلق التحويم على الهاتف، والطباعة المرئية، والفحص المرئي مع Reduced Motion
الخطوة التالية الوحيدة: مراجعة الحزمة المحلية؛ لا commit ولا push ولا PR دون تفويض صريح

قيد مراجعة بصرية — 2026-09-05: أرسل المالك ثلاث لقطات متصفح فعلية من localhost:8000 على Desktop للحالات المغلقة ولوحة «صفحات» ولوحة «كتابة»، ورفض النتيجة البصرية صراحة. أثبتت اللقطات أن التنفيذ الأول موجود لكنه غير كافٍ: الزران ثابتان عند 44×44px، والنص 0.75rem داخل دائرة 50%، فلا يوحيان بوضوح كافٍ بالتفاعل في السكون. التصنيف Confirmed — visual failure للتنفيذ الأول؛ ولا يغيّر نجاح 145 اختبارًا هذا الحكم البصري.
حالة التسليم بعد الرفض: In Progress — FAILED VISUAL ACCEPTANCE، ولا commit ولا push ولا PR
قرار المراجعة: تحويل FAB إلى زر نصي Pill بعرض تلقائي، وحد أدنى لهدف اللمس، وحشو واستدارة وحجم خط من الرموز القائمة، مع تركيب focus ring والظل وinset للحالات المتزامنة؛ بلا HTML أو JavaScript أو Animation أو Transform
التحقق المطلوب: اختبارات آلية كاملة ثم لقطة متصفحية جديدة للحالات المغلقة والمفتوحة وfocus؛ V2 للنسخة المراجعة يبقى Unknown حتى ظهور الدليل الجديد

مصالحة إغلاق المرحلة 7.3 — 2026-09-05: البلوكان أعلاه يبقيان سجلًا تاريخيًا صحيحًا ولا يُحذفان؛ الأول قيّد الحالة المحلية قبل الـcommit، والثاني قيّد الرفض البصري للتنفيذ الأول. وهذا البلوك هو الحالة النشطة، ويُقرأ ناسخًا لكل حكم حالة سابق في المرحلة 7.3.
الحالة: Closed — 2026-09-05، مدموجة في 76a9f03 عبر PR #22
تصحيح أرقام متقادمة في بلوك التسليم أعلاه: المجموعة النهائية 146/146 OK لا 145/145، واختبارات عقد ADR-0014 سبعة لا ستة؛ فرق الواحد ناتج عن اختبار عقد إضافي أُضيف في المراجعة بعد الرفض البصري. ولا يُعدَّل نص البلوك السابق ويبقى مقروءًا كما كُتب.
نقض الرفض البصري: سطر «حالة التسليم بعد الرفض: In Progress — FAILED VISUAL ACCEPTANCE» يخص التنفيذ الأول وحده ولم يعد الحالة النشطة. قدّم المالك لقطات متصفح فعلية للنسخة المراجعة تغطي زر «صفحات» مغلقًا، ولوحة الصفحات مفتوحة، ولوحة الكتابة مفتوحة، وظهور «كتابة» و«صفحات» معًا، واعتمد الشكل صراحة. التصنيف Confirmed — VISUAL ACCEPTANCE: PASS، والملاحظات المعتمدة: الزر ظاهر قابلًا للنقر قبل التحويم، والنص واضح بلا التفاف، وحالتا السكون والتفعيل واضحتان، وأزرار الكتابة والصفحات متميزة، ولا مشكلة بصرية تستدعي تعديلًا إضافيًا في نطاق ADR-0014.
HEAD: 76a9f03e15458d00c614ef97c82cb3ba73aa64c2 | الفرع: main | الشجرة: clean — main = origin/main، ولا فرع محلي غير main، ولا فرع بعيد غير origin/main
سلسلة الدمج: التنفيذ b360a8f2 أبوه المباشر db3866b، ودُمج في 76a9f03 بأبوين db3866b وb360a8f2، وشجرة الدمج ba70dc14 مطابقة لشجرة التنفيذ
نطاق الأثر النهائي: خمسة ملفات لا سادس لها، 407 إضافة و12 حذفًا
حالة التحقق: 146/146 OK وسبعة اختبارات عقد لـADR-0014 وحرس الطباعة 2/2 OK، وRESULT: PASS (0 errors)، وبصمة الطباعة f8bf32aa بـ98 سطرًا، وw/crlf محفوظ، وdiff --check بلا خرج، وGate A success في 33970771778 و33970813066
عقد الطباعة: مجمد — لم تُمَس @media print ولا @page ولا ADR-0011، والبصمة ثابتة عبر 7.1-Closeout و7.2-ADR و7.2-Impl و7.2-Closeout و7.3-Impl
الملفات المحمية: assets/js/lesson-viewer.js وindex.html ببصمتيهما دون تغيير، وعقود ADR-0013 داخل JavaScript دون مساس
تغطية V1: Confirmed — كما قُيِّد في بلوك التسليم وصف المرحلة 7.3 في §7
تغطية V2: مستوفاة جزئيًا — القبول البصري على Desktop Confirmed بلقطات فعلية محتفظ بها لدى المالك
بنود Unknown الباقية: الفحص المتصفحي على هاتف فعلي وعدم تعلق التحويم عليه، والطباعة المرئية، والفحص المرئي مع Reduced Motion، وبنود V2 المتصفحية السبعة الموروثة من ADR-0013؛ ولا يفتحها هذا الإغلاق ولا تمنعه
الانحرافات المقيَّدة: صدور القرار وتنفيذه في PR واحد، وحزمهما في commit واحد، والرفض البصري الأول قبل المراجعة، ودمج تعديل الدفتر داخل PR التنفيذ بحيث احتاجت §2 و§7 مصالحة لاحقة
سبب هذه المصالحة: تعديل الدفتر في PR #22 اقتصر على hunk واحد في آخر الملف عند @@ -823,3 +823,31 @@، فلم تُحدَّث §2 ولا §7، وبقي آخر نص في الدفتر حكمًا بالرفض البصري وعدم وجود commit؛ وهو ما يخالف §1 الذي يجعل الدفتر المرجع الأول لحالة المشروع
المرحلة التالية الوحيدة: لا شيء مفتوح — لا المرحلة 8 تبدأ، ولا رقم ADR يُحجز
شرط بدء المرحلة التالية: دمج هذه المصالحة، ونجاح Gate A على main، وإعطاء baseline جديد من المالك، وتحديد نطاق صريح
الخطوة التالية الوحيدة: فتح PR مصالحة الإغلاق وانتظار Gate A

دفتر التسليم
المرحلة الحالية: 7.4 — نقل البروتوكولين إلى docs/ai/ وضبط المراجع
الحالة: In Progress — منفَّذة على دفعتين؛ دفعة النقل مدموجة ودفعة المراجع في PR تال
دفعة النقل: مدموجة في bed266ac81cac17685670bc8ab283aad44d5500f عبر PR #24 بأبوين 5607bb1 و0103aa8، بإحصاء صفر إضافة وصفر حذف وrename بنسبة 100% للملفين، وGate A على main في run 34012133424 — event push، conclusion success
سبب التقسيم إلى دفعتين: أمر git add المُعطى للمالك ضمّ المسارين القديمين في الجذر بعد أن نقلهما git mv، فرفض git الأمر كله بـfatal: pathspec did not match any files ولم يُدرِج شيئًا، فاقتصر commit 0103aa8 على النقل وبقيت تعديلات المراجع في شجرة العمل غير مُدرَجة. الخطأ في صياغة الأمر لا في التعديلات، ودليله أن الفحص السابق للإدراج أظهر M على الملفات الأربعة ولم يجد grep أي مسار /AI_ بائت
أثر التقسيم على main عند bed266a: الملفان منقولان فعلًا، لكن مراجع المسارات في البروتوكولين وREADME لا تزال تشير إلى الجذر؛ حالة عدم اتساق توثيقي معلومة ومحصورة تصلحها دفعة المراجع، ولا تمس سلوك منتج ولا رابطًا منشورًا ولا عقدًا معماريًا
إذن المالك: تفويض صريح صادر في 2026-09-06 بتنفيذ نقل البروتوكولين إلى docs/ai/ مع إبقاء PROJECT_VISION.md في الجذر
HEAD baseline: 5607bb1948a7dc05c8b4896588a65fcfa3b927e5 | الفرع: main | حالة الشجرة قبل التنفيذ: clean
لا ADR: هذه مرحلة ترتيب مستودع لا تغيّر سلوك منتج ولا عقدًا معماريًا، فلا يُصدر لها ADR ولا يُحجز رقم
الملفات المنقولة: AI_ARCHITECT_PROTOCOL.md وAI_EXECUTOR_PROTOCOL.md من الجذر إلى docs/ai/ بأمر git mv مع حفظ الـblob واكتشاف rename
الملفات المعدلة: البروتوكولان المنقولان وREADME.md وهذا الدفتر
نطاق الأثر: أربعة ملفات لا خامس لها؛ صفر تعديل في CSS وJavaScript وHTML وSVG وmanifest وtools وtests و.github وdocs/decisions وPROJECT_VISION.md
قرار إبقاء PROJECT_VISION.md في الجذر: الملف يعرّف نفسه في §سلسلة القراءة بوصفه أعلى من البروتوكولين، وأربعة ADRs تستشهد به مصدر حقيقة أعلى، والدفتر نفسه ينص في §1 على أنه لا يحل محله؛ فوضعه داخل docs/ai/ ينزله إلى مرتبة artifact خاص بالنماذج ويخالف هرم المصادر
قاعدة تحديث المراجع المطبقة: يُحدَّث المرجع الذي يأمر القارئ بفتح الملف، ويُترك المرجع الذي يسمّي الوثيقة في نص عادي أو يستشهد بها مصدر سلطة
المراجع المحدَّثة ثمانية مواضع: §4 و§10 و§14 في البروتوكول المعماري، و§2 و§5 في البروتوكول التنفيذي، وشجرة الجذر وفرع docs/ai وقسم الملفات الحاكمة في README
المراجع المتروكة عمدًا: الإشارات بالاسم المجرد في صدر البروتوكولين و§20 المعماري، وADR-0005 وADR-0007 وADR-0014، وdocs/content/context/.../lesson-01.md؛ ولا يجوز تعديل قرار معتمد أو ملف محتوى تحت عهدة ADR-0005 لأجل مسار
صفوف الأدلة التاريخية: الصفوف 347–356 و471 و486 و510 في §5 تسجل أوامر نُفِّذت فعلًا عند fb5e090 وما بعده بمسارات ما قبل النقل، وهي صحيحة تاريخيًا فلا تُعدَّل ولا تُحذف؛ وتُقرأ على أنها تخص الجذر قبل نقل 2026-09-06
ثبات عدد الأسطر: كل استبدال متساوي الأسطر، وREADME يخسر سطرين من شجرة الجذر ويكسب سطرين في فرع docs/ai، فيبقى عدد أسطر الملفات الثلاثة كما هو ولا يزيد إلا هذا الدفتر
الملفات المحمية: assets/js/lesson-viewer.js وindex.html وassets/css/parmaga.css خارج النطاق كليًا، وعقد الطباعة f8bf32aa مجمد بحكم النطاق لا بفحص جديد
الخطوة التالية الوحيدة: فتح PR دفعة المراجع وانتظار Gate A، ثم مصالحة إغلاق واحدة تقيّد الدفعتين وmerge commit كل منهما وأرقام Gate A في §2 و§7

قيد إبطال — 2026-09-06: سطر «الحالة: In Progress — منفَّذة على دفعتين؛ دفعة النقل مدموجة ودفعة المراجع في PR تال» في بلوك دفتر التسليم أعلاه كان صحيحًا في تاريخه، وهو الآن Superseded: دُمجت دفعة المراجع في 39875ec عبر PR #25 ونجحت Gate A على main، فلم تبق دفعة معلقة. لا يُحذف النص التاريخي، ويُقرأ البلوك التالي وحده بوصفه عقد التسليم النشط.

دفتر التسليم
المرحلة الحالية: 7.4 — نقل البروتوكولين إلى docs/ai/ وضبط المراجع (مصالحة الإغلاق)
الحالة: Completed — الدفعتان مدموجتان في main، وGate A ناجحة على main بعد كل دفعة، والمستودع نظيف بفرع واحد
HEAD baseline: 39875ec0f36670c4a88a8a3439af79cb3d22cd3e | الفرع: main | حالة الشجرة قبل هذه المصالحة: clean
دفعة النقل: merge commit bed266ac81cac17685670bc8ab283aad44d5500f عبر PR #24 بأبوين 5607bb1948a7dc05c8b4896588a65fcfa3b927e5 و0103aa85cf2f01712b7d8d635cdcf8ab120e53d6، بإحصاء صفر إضافة وصفر حذف وحالة الملفين renamed بنسبة 100% في الـmerge نفسه، وGate A على main في run 34012133424 — event push، conclusion success
دفعة المراجع: merge commit 39875ec0f36670c4a88a8a3439af79cb3d22cd3e عبر PR #25 بأبوين bed266ac81cac17685670bc8ab283aad44d5500f و2163af58a3387c8d5f494ae7bbf02cae5dd46193، بشجرة ebeabb1e1ee41fc84efe22c28f256f7b6d6102f5، وإحصاء أربعة ملفات و65 إضافة و44 حذفًا؛ ونسبتا التشابه 96% و95% في المدى المركّب 5607bb1..39875ec تخصان المحتوى بعد ضبط المراجع لا النقل وحده
Gate A بعد الإغلاق: run 34012658726 على main عند 39875ec — workflow «Verify lessons»، run_number 54، event push، conclusion success
التحقق المحلي قبل الدفع: 146 اختبارًا بنتيجة OK، وtools/verify_lesson.py بنتيجة PASS بصفر أخطاء ومرشح نشر واحد هو programming-ai-baccalaureate-2/term-1/chapter-01/lesson-01، وفحص awk لم يُظهر سطرًا LF-only، وgit diff --cached --check بـcore.whitespace=cr-at-eol نظيف
زوال عدم الاتساق المقيَّد: الحالة الموصوفة عند bed266a — ملفان منقولان ومراجع تشير إلى الجذر — زالت عند 39875ec؛ ولم يُظهر فحص grep قبل الإدراج أي مرجع في الجذر، والمطابقة الوحيدة كانت سطر الشجرة المتداخل تحت docs/ai في README:56
تنظيف الفروع: حُذفت من origin ثلاثة فروع مدموجة هي docs/phase-7-3-closeout-reconciliation وdocs/phase-7-4-protocol-relocation وdocs/phase-7-4-protocol-references، وبقي main وحده محليًا وبعيدًا متزامنًا عند 39875ec بشجرة عمل نظيفة
ملاحظة أداة مقيَّدة: رفض git branch -d حذف docs/phase-7-4-protocol-relocation مرتين برسالة not fully merged لأنه يقارن الفرع بمُتتبَّعه origin/... لا بـmain، ورسالته نفسها تقر even though it is merged to HEAD؛ وأثبت git log --oneline main..docs/phase-7-4-protocol-relocation خلوّ الفرع من أي commit خارج main، فحُلّ الأمر بحذف الفرع البعيد ثم git fetch --prune ثم -d، ولم يُستخدم -D
لا ADR: يُثبَّت ما نُصّ عليه في بلوك التسليم — مرحلة ترتيب مستودع لا تغيّر سلوك منتج ولا عقدًا معماريًا، فلا ADR يُصدر ولا رقم يُحجز
بنود Unknown الباقية: الفحص المتصفحي على هاتف فعلي، والطباعة المرئية، والفحص المرئي مع Reduced Motion، وبنود V2 المتصفحية السبعة الموروثة من ADR-0013؛ لم يفتحها هذا الإغلاق ولم تمنعه
نطاق هذه المصالحة: الوصف وحده؛ الملف المتغير واحد هو دفتر الأدلة، وصفر تعديل في HTML وCSS وJavaScript وSVG وmanifest وtools وtests و.github وdocs/decisions وPROJECT_VISION.md والبروتوكولين وREADME. ولم يُحذف نص تاريخي: ما بطل يُوسم Superseded ويبقى مقروءًا
المرحلة التالية الوحيدة: لا شيء مفتوح — لا المرحلة 8 تبدأ ولا رقم ADR يُحجز
شرط بدء المرحلة التالية: دمج هذه المصالحة، ونجاح Gate A على main، وإعطاء baseline جديد من المالك، وتحديد نطاق صريح
الخطوة التالية الوحيدة: فتح PR مصالحة إغلاق 7.4 وانتظار Gate A

### مصالحة حقيقة الـbaseline التوثيقية — PR 1 — 2026-09-07

الموجب: ملف سياق الدرس كان يعلن «لا توجد صفحة HTML للدرس بعد» وأن المسار «غير قابل للزيارة»، وهو وصف صار متقادمًا بعد نشر صفحة الدرس؛ فخالف الوصف التوثيقي الملف التنفيذي القائم، وتصحيحه مقدَّم على أي عمل بنائي

HEAD baseline قبل التنفيذ: 5aa64e37c25db2c168fa1e09dd5823efc1e49b65 | Tree: 599139d501c24be9da34a67063a72370c49b42bb | الفرع المنشأ منه: main | حالة الشجرة قبل التعديل: clean

تطابق الرأس: git ls-remote origin refs/heads/main أعاد 5aa64e37c25db2c168fa1e09dd5823efc1e49b65 مساويًا git rev-parse HEAD، وgit rev-list --left-right --count HEAD...origin/main أعاد 0 0

فرع العمل: docs/baseline-truth-reconciliation. الملفات المعدلة ملفان لا ثالث لهما: docs/content/context/programming-ai-baccalaureate-2/term-1/chapter-01/lesson-01.md وهذا الدفتر

نطاق التعديل في ملف السياق: خمسة استبدالات بإحصاء 17 إضافة و5 حذف؛ وبصمة الأسطر 20 و71 و75 و79 و81 من نسخة HEAD هي c24fd008b983ba9e854000ef43b86cfd5872e37e042071fe5e29a2fd9e4f5ef1 وتساوي بصمة كل الأسطر المحذوفة في الـdiff، فالحذف محصور فيها وحدها

مضمون التصحيح: صفحة HTML موجودة ومنشورة وتحتوي الصفحات الـ22 ونصيها العربي والإنجليزي داخل HTML النهائي ومقروءة دون JavaScript؛ والعارض طبقة تحسين تدريجي تُحمَّل بـdefer مع بقاء العرض الكامل عند تعطيله أو فشله؛ وغياب sitemap.xml وفهرس /courses/ وفهارس Course وTerm وChapter وPrevious/Next بين الدروس ووصلة الصفحة الرئيسة مسجَّل صراحةً؛ وdata-viewer-prev وdata-viewer-next موصوفان تنقلًا بين صفحات الدرس داخل العارض لا بين الدروس؛ والمصدر الثنائي المنظم والمولّد الساكن باقيان خطة غير منفَّذة

بندان خرجا من «محسوم» إلى سياق تاريخي موسوم لا يُقرأ عن الحالة الحالية: «صفر JavaScript وDependencies وBuild Step» و«العرض عبر <img> دون inline»، ومرجع تعديلهما ADR-0007 §15. وثلاثة بنود خرجت من «غير محسوم» لأنها نُفِّذت: تصميم صفحة الدرس، ونصوص طبقة HTML والنص البديل للصفحات الـ22، ومحاكاة الكتابة داخل العارض

ADR-0003 لم يُعدَّل: قسم Status فيه كلمة Accepted وحدها بلا قسم amendments، لكن ADR-0007 §15 يحصر البنود المعدَّلة وينص في ختامه على أنه لا يُعدَّل ملف ADR-0003 نفسه ولا أي ADR قائم؛ فامتنع هذا التنفيذ عن إضافة ملاحظة حالة إليه، وكُتبت الإشارة إلى ADR-0007 §15 في ملف السياق بدلًا منه

ADR-0005 لم يُمس: الـManifest يبقى مصدر حقيقة الجرد والعهدة وسلامة الأصول، وليس transcript ولا API وقت تشغيل. وتُسجَّل حاجة مستقبلية غير منفَّذة إلى ADR أحدث يفصل عهدة الـManifest عن مصدر النص المؤلَّف الثنائي وبيانات النشر؛ ولا يُعتمد هذا الفصل هنا ولا يُحجز له رقم

الاختبارات المنفَّذة قبل التعديل وبعده: python3 -m unittest discover -s tests -p 'test_*.py' -v بنتيجة Ran 146 tests وOK وحالة خروج 0؛ وpython3 tools/verify_lesson.py . بنتيجة RESULT: PASS (0 errors) بمرشح نشر واحد هو programming-ai-baccalaureate-2/term-1/chapter-01/lesson-01 وحالة خروج 0؛ وgit diff --check وgit -c core.whitespace=cr-at-eol diff --check كلاهما بحالة خروج 0

الاختبارات غير المنفَّذة: لا فحص متصفحي، ولا فحص على هاتف أندرويد فعلي، ولا فحص طباعة مرئي، ولا فحص Reduced Motion؛ ولم يفتح هذا PR بنود V2 المتصفحية الموروثة من ADR-0013 وتبقى Unknown

بصمات الحراسة بعد التعديل مساوية لما قبله: assets/css/parmaga.css عند 181ee8f72a65a973272267bf0f645c46b1e1a0b8a9a1fc8919c96244a0d6b2f3، وassets/js/lesson-viewer.js عند 01422204dcd5876e5e37c5082b75a8da7efa752820fd2107a2a009a483b0003a، وصفحة الدرس عند f97d159f794d110efe5ac514f631273b93b0318ae42af66bd50d5f3fa5baf0f3 بحجم 50193 بايت؛ ومراجع SVG في الصفحة 22 والأصول 22 بمجموع 245304 بايت

صفر تعديل في HTML وCSS وJavaScript وSVG وmanifests وtools وtests و.github وdocs/decisions وPROJECT_VISION.md والبروتوكولين وREADME.md؛ وREADME.md بقي خارج النطاق لعدم ثبوت مخالفة محددة فيه، فلا يُعدَّل باحتمال

لا ADR: تصحيح وصف حالة في ملف سياق مشتق، لا يغيّر قرارًا معماريًا ولا سلوك منتج ولا رابطًا منشورًا، فلا ADR يُصدر ولا رقم يُحجز

HEAD النهائي لا يتغير حتى تنفيذ commit؛ ويُقيَّد رقم الـcommit وmerge commit وأرقام Gate A في §2 و§7 بسجل لاحق بعد الدمج، على عُرف الدفتر

المرحلة التالية الوحيدة: قرار مالك في فتح PR 2 — حزمة فحص متصفحي مستقلة تقيس السلوك القائم دون تعديل العارض أو CSS أو SVG؛ لا تبدأ هنا ولا تُخطَّط هنا

الخطوة التالية الوحيدة: فتح PR 1 وانتظار Gate A

سجل مصالحة إغلاق PR 1 وتسجيل ADR-0015 — قرار معماري واحد، وثائق حصرًا، صفر تغيير تنفيذي

إغلاق PR 1: رقم الـPR 27، ودُمج في 2026-09-07T05:47:43Z، وmerge_commit_sha هو a18c7f55f27d84382b5dfb8dc92eed8140263141، وhead هو b344d58e9b674c54446f79fcc7e36699b66f8c44، وGate A عند run 34088173357 باسم Verify lessons وrun_number 58 وevent push وhead_sha a18c7f55 وconclusion success. هذه الأرقام منقولة عن تقرير إغلاق PR 1 ولم تُقس في هذه الجلسة، فهي Reported وتُؤكَّد بقراءة واحدة قبل الدمج. ويُقيَّد هذا السجل مستقلًا ولا يُعدَّل موضع §2 ولا §7، على عرف PRs 21 و23 و26

الأساس المقيس عند القرار: HEAD عند a18c7f55f27d84382b5dfb8dc92eed8140263141، وشجرة عند d28605d802f2daac053337f7a99c2b503759c5da، والرأس البعيد refs/heads/main مطابق للـHEAD، وفارق 0 و0، وشجرة عمل نظيفة بمخرج porcelain فارغ، وفرعان لا ثالث هما main وremotes/origin/main. والاختبارات python3 -m unittest discover -s tests -p 'test_*.py' بنتيجة Ran 146 tests in 1.502s وOK وحالة خروج 0 مقيسة بلا أنبوب، وverifier python3 tools/verify_lesson.py . بنتيجة RESULT: PASS (0 errors) ومرشح نشر واحد وحالة خروج 0 مقيسة بلا أنبوب. وبصمات الحراسة: assets/css/parmaga.css عند 181ee8f72a65a973272267bf0f645c46b1e1a0b8a9a1fc8919c96244a0d6b2f3، وassets/js/lesson-viewer.js عند 01422204dcd5876e5e37c5082b75a8da7efa752820fd2107a2a009a483b0003a، وصفحة الدرس عند f97d159f794d110efe5ac514f631273b93b0318ae42af66bd50d5f3fa5baf0f3. ورقم ADR الحر 0015 مثبَّت بـls -1 docs/decisions/ بأربعة عشر ملفًا من 0001 إلى 0014 بلا فراغ. والدفتر قبل هذا الإلحاق 992 سطرًا و992 سطر CR

الاصطدام المقيس: حزمة الفحص المتصفحي بالأدوات الشائعة تستلزم package manager، وADR-0007 سطر 75 يمنع package manager بالاسم في نصّه «بلا dependencies وبلا build step وبلا CDN وبلا package manager». وgrep على Superseded وsuperseded ويعلو ويُرفع ويبقى منع عبر docs/decisions/ كله أعاد سبعة أسطر بلا اقتطاع، ولم يُظهر أي إعلان Supersede في تاريخ المستودع ولا أي رفع لمنع Dependencies. فالاصطدام قائم ولم يُرفع

القرار: ADR-0015 تعريفي لا رافع. يعرّف Dependency بأنها حزمة تُعلَن في manifest داخل الشجرة أو تُحلَّل من registry إلى شجرة مثبَّتة أو تُودَع vendored، ويبقي المنع عليها بلا تغيير. ويصنّف أداة CI — ملف تنفيذي أو Action بلا manifest في الشجرة ومثبَّت بـdigest أو image label وبصفر أثر على البايتات المنشورة — خارج نطاق المنع، بسابقة مقيسة في .github/workflows/verify-lessons.yml عند runs-on: ubuntu-24.04 سطر 27 وactions/checkout بـSHA سطر 31 وactions/setup-python بـSHA سطر 37 وpython-version 3.12 سطر 39، وقد أقرّها Gate A حتى run_number 58. ويأذن باستدعاء متصفح موجود في صورة الـrunner ضمن ثمانية حدود. ويمنع كتابة عميل WebSocket أو DevTools Protocol يدويًا تحايلًا على منع dependency

البنود المعدَّلة حصرًا وعددها سبعة: ADR-0007 سطر 75، وADR-0007 سطر 161، وADR-0003 سطر 49، وADR-0003 سطر 159، وADR-0003 سطر 210، وADR-0003 سطر 222، وADR-0005 سطر 289 — في شقّ Dependencies وحده من كل بند. ولا يُمس شقّ package manager ولا CDN ولا Router ولا Build Step في أي منها. وستة بنود مقيسة لا يمسّها القرار: ADR-0001 سطر 31، وADR-0002 سطر 13 و50 و57، وADR-0003 سطر 9، وADR-0004 سطر 695. ولا يُعدَّل أي ADR قائم، على منهج ADR-0007 سطر 169، ولا يُعلن أي منها Superseded

المسار المرفوض ومرجعه: إدخال Playwright أو Selenium عبر package manager. سبب الرفض نصّ ADR-0007 سطر 75 الذي يمنع package manager بالاسم، وعدم وجود حاجة مقيسة ترفع المنع، وانعدام أي سابقة إبطال قرار في تاريخ المستودع. ويُحفظ المسار خلف مُشغِّل مقيس على عرف ADR-0011 سطر 108: يُعاد فتحه عند تقرير يسمّي بندًا محدَّدًا من بنود V2 السبعة تعذّر قياسه بأعلام سطر الأوامر وحدها

قراءتان حسمتا التعداد: sed على docs/decisions/ADR-0003-lessons-architecture.md من 200 إلى 215 أظهر أن السطر 210 بندٌ في قائمة تأجيل نُفِّذت بنود أخرى منها فعلًا، منها أول محتوى تعليمي وLesson Viewer متقدم وأي JavaScript والاختبارات وCI؛ وعنوان القسم الحاوي لم يُقرأ ويبقى Unknown. وsed على docs/decisions/ADR-0005-content-intake-and-asset-custody.md من 285 إلى 292 أظهر نصّ السطر 289 حرفيًا «يبقى المستودع صفر Dependencies وصفر Build Step وصفر CI وصفر JavaScript»، فأُضيف إلى البنود المعدَّلة ورُفع العدد من ستة إلى سبعة

تصحيح خطأ قياس في جلسة سابقة: grep -rn -B2 -A2 على Dependenc مُرَّر إلى head -60 فأعاد ستين سطرًا بالتمام، فانقطع المخرج عند ADR-0004 سطر 697 وسقطت مطابقات ADR-0005 وADR-0006 وADR-0007 من القياس. القاعدة المستخلصة: إن ساوى عدد أسطر المخرج حدَّ head فالقطع واقع، فتُعاد القراءة بحدٍّ أعلى أو بنطاق مُسمّى

ما يبقى Unknown ولا يُفترض: توفّر متصفح في صورة الـrunner، وعمل أعلام سطر الأوامر عليها، وسلامة تسلسل النص العربي في مخرج DOM، وعنوان القسم الحاوي لـADR-0003 سطر 210، والفحص المتصفحي والهاتف الأندرويد الفعلي والطباعة المرئية وReduced Motion المرئي وبنود V2 المتصفحية السبعة الموروثة من ADR-0013. وحيوية الرابط على الشبكة تبقى Reported على دليل c7fb02e بتاريخ 2026-08-30

نطاق هذا الـPR: ملفان فقط وكلاهما تحت docs/ — إنشاء docs/decisions/ADR-0015-dependency-scope-and-ci-tooling.md بنهايات LF، وإلحاق هذا السجل بنهايات CRLF وبحذف صفر. وصفر تعديل في HTML وCSS وJavaScript وSVG وmanifests وtools وtests و.github وأي ADR قائم وindex.html و404.html وCNAME و.gitattributes وPROJECT_VISION.md وREADME.md وملف السياق والبروتوكولين

أرقام دمج هذا الـPR وGate A تُقيَّد بسجل لاحق بعد الدمج لا قبله، على عرف الدفتر

الخطوة التالية الوحيدة: فتح PR القرار وانتظار Gate A، ثم قرار مالك في نطاق PR 2

PR 2 — Browser baseline (CLI harness) — سجل واحد بشقّين: أرقام الدمج ثم القياس المحلي السابق للتشغيل

الشقّ الأول. أرقام دمج PR #28 وGate A، مقيَّدة بعد الدمج لا قبله. merge_commit_sha هو a029d8f0f7ac0aa727fe44f36fdac366a24fcc87 وهو رأس main بعد الدمج، وشجرته 2ba375716d578eee7afac3014e25d0d9dd0d4115، ومصدره git log --merges -1 على origin/main محليًا لا واجهة بعيدة. وGate A على فرع القرار run 34159372704 وrun_number 59 وevent pull_request وconclusion success. وGate A على main بعد الدمج run 34159394747 وrun_number 60 وevent push وstatus completed وconclusion success وhead_sha a029d8f0f7ac0aa727fe44f36fdac366a24fcc87، ومصدره واجهة Actions runs لا واجهة Statuses القديمة. ورقم run_number 60 كان Reported في الـhandoff وصار Confirmed بهذا القياس.

وبوابة STOP & VERIFY مقيسة على a029d8f: ff exit=0، وHEAD مطابق لمخرج git ls-remote، وporcelain فارغ، وrev-list --left-right --count يعطي 0 0، و146 اختبارًا بحالة خروج صفر مقيسة بلا أنبوب، وverifier بحالة خروج صفر مقيسة بلا أنبوب، والبصمات الثلاث 181ee8f7…b2f3 و01422204…003a وf97d159f…0f3f مطابقة للـbaseline بايتًا ببايت، والدفتر 1018 سطرًا و1018 CR قبل هذا الإلحاق.

والقراءة الحاسمة لقاعدة العزل نُفِّذت ونتيجتها نافية للخطر: لا اختبار ولا verifier يجرد .github/workflows/ ولا محتويات tools/. مواضع الجرد أربعة فقط: tests/test_lesson_ui_contract.py:483 يجرد مجلد أصول درس بـos.listdir على .svg، وtests/test_verify_lesson.py:653 يمشي على self.root وهو tempfile.mkdtemp بالسطر 139 لا على المستودع، وtools/verify_lesson.py:318 يمشي على MANIFEST_ROOT_PARTS داخل discover_manifests، و:348 يمشي على ASSET_ROOT_PARTS داخل discover_assets. والتطابق الوحيد على كلمة tools في الاختبارات هو TOOL_PATH بالسطر 22 وsys.path.insert بالسطر 24، أي استيراد الأداة لا جرد المجلد. فإضافة ملف تحت tools/ وملف تحت .github/workflows/ لا تدخل Gate A ولا تكسر الحدّ الخامس من ADR-0015.

وverify-lessons.yml بلا paths في مُشغِّليه — pull_request على main وpush على main — فGate A يعمل على أي PR إلى main حتى إن لم يمسّ الدروس.

الشقّ الثاني. القياس المحلي السابق للتشغيل. صفحة الدرس تحمل 22 مطابقة لـ.svg و22 وسم img بنمط page-NNN.svg بمسار مطلق يبدأ بـ/assets/lessons/، فخدمة جِذر المستودع على 127.0.0.1 إلزامية ولا تكفي خدمة مجلد الدرس. والمرساة العربية المقيسة حرفيًا في بايتات الصفحة هي نصّ h1 وهو تطور تكنولوجيا المعلومات والتحول الاجتماعي، والمرساة اللاتينية المقيسة حرفيًا هي Augmented Reality and Virtual Reality. والعارض 1598 سطرًا، ويحذف عُقدًا من el.stage وحده بالسطر 859، ويُخفي بـhidden، ولا يحذف وسوم img المرجعية — فعدد المراجع في DOM المُسلسل يُتوقَّع 22، وهذا توقّع لا قياس، وقياسه هو غرض هذا الـPR.

ونتائج القياس الأربعة في CI — حضور النصّ العربي والإنجليزي، وعدد مراجع SVG، ولقطة 412x892، ومستند الطباعة بـno-pdf-header-footer — Unknown حتى تشغيل الـjob، وتُقيَّد بسجل لاحق بعد التشغيل لا قبله على عرف الدفتر. والفشل إن وقع يُقيَّد ولا يُخفى، وهو نفسه مُشغِّل إعادة فتح مسألة package manager على عرف ADR-0011:108.

ودين مقيس مؤجَّل ونطاقه قرار آخر: actions/checkout@11bd7190 وactions/setup-python@0b93645e يستهدفان Node.js 20 المُهمَل ويُجبَران على Node.js 24، وهو تحذير مقيس في مخرج run 59. وactions/upload-artifact@ea165f8d وهو v4.6.2 مقروءًا من واجهة git refs مُضاف في هذا الـPR ومن جنس الدين نفسه، وإضافته ليست ترقية: لم يُرقَّ أي SHA قائم في هذا الـPR. وسببها أن الحدّ السابع من ADR-0015 يصف اللقطة والطباعة artifacts للفحص البشري، والفحص البشري لا يقوم بلا رفعها.

ونطاق هذا الـPR ثلاثة ملفات لا أكثر: إنشاء tools/browser_baseline.py وإنشاء .github/workflows/browser-baseline.yml بنهايات LF، وإلحاق هذا السجل بنهايات CRLF وبحذف صفر. وصفر تعديل في العارض والـCSS والأصول والـmanifests وverify_lesson.py وtests وverify-lessons.yml وindex.html و404.html وCNAME و.gitattributes وPROJECT_VISION.md وREADME.md والبروتوكول وأي ADR قائم. ولا ADR في هذا الـPR. ولا إدراج الـjob الجديد في required checks — وذلك إجراء مالك في إعدادات المستودع لا تغيير ملف، ولا يُطلب حتى يمرّ الـjob ثلاث مرات متتالية على الشجرة نفسها.

الخطوة التالية الوحيدة: فتح PR 2 وانتظار Gate A على الفرع، وقراءة مخرج الـjob الجديد وتقييده، ثم قرار مالك. ولا PR 3 ولا اكتشاف ولا أي مرحلة من الخارطة.

PR 3 — نقطة دخول الدرس المنشور وsitemap.xml — سجل قياس واحد وقرار ADR-0016، وثلاثة ملفات تنفيذية وملف قرار
بوابة STOP & VERIFY مقيسة على main: ff exit=0، وHEAD عند 7910aa2d451d2b19007086205d1c9c2713052d95 مطابقًا لمخرج git ls-remote refs/heads/main، وشجرة عند c30bf70b6c1874c4ff8699bd4fd6fc2875c92e3c، وporcelain فارغ، وrev-list --left-right --count يعطي 0 0، و146 اختبارًا بحالة خروج صفر وverifier بحالة خروج صفر مقيسين بلا أنبوب، والبصمات الثلاث 181ee8f7 وb2f3 و01422204 و003a وf97d159f و0f3f مطابقة، والدفتر 1038 سطرًا و1038 CR قبل هذا الإلحاق، وindex.html 303 سطرًا و303 CR، وخمسة مانيفستات غائبة
أرقام دمج سابقة مقيَّدة الآن: merge #29 عند c626a09b459a4198ec90773ff143151f4915dbd2 بشجرة afe55d13 و117f، وmerge #30 عند 7910aa2d451d2b19007086205d1c9c2713052d95 بوالدين c626a09b وdbd2 و64dc28a3 وfa8c. وmerge #30 صار Confirmed محليًا بمخرج git log --merges -1 --format على origin/main لا بقراءة واجهة. وGate A على main run 34248425688 وrun_number 64 وevent push وconclusion success وhead 7910aa2d، وGate A سابقًا run 60 على a029d8f وrun 61 على PR #29 وrun 62 على c626a09 — هذه الثلاثة منقولة عن handoff ولم تُقس في هذه الجلسة فتبقى Reported. وفجوة run_number 63 تبقى بلا سبب مقيس
بصمة index.html بعد PR #30 مقيسة لأول مرة: 60a5e55e64e5261e94a9c1e58f124600cd30e6b6a9484fdacd96e196610697e9 عند 303 سطرًا و303 CR. والـhandoff سجّل بصمة ما قبل #30 فقط عند 38c46784 و9ef0 بـ282 سطرًا. وأثر PR #30 مقيس من مخرج fast-forward على المدى c626a09..7910aa2: index.html بـ21 إضافة وصفر حذف، وملف واحد متغيّر، و282 زائد 21 يساوي 303 حسابًا لا نظرًا
تصحيح سطر baseline خاطئ في handoff PR #30: عبارة «main وحده محليًا وبعيدًا، لا فرع معلَّق» منفية بالقياس. مخرج git ls-remote يعطي refs/heads/feat/centers-smart-center عند 64dc28a3f65e17c6516c2cc116ac2c23b0fcfa8c، أي الفرع حيّ على الخادم بعد دمج #30 ونجا من --prune. والفرع المحلي بالاسم نفسه عند 7910aa2d، وسببه مقيس: نُفِّذ git merge --ff-only قبل git switch main فنزل الـfast-forward على فرع الميزة. لا فقد بيانات لأن 64dc28a3 يبقى مبلوغًا كوالد ثانٍ لـ7910aa2. ولم يُحذف الفرع محليًا ولا بعيدًا في هذه الجلسة
قراءة ADR-0004 القسم 17 كاملًا من 416 إلى 450 من أصل 863 سطرًا حسمت أربع مسائل: حذف lastmod مأذون نصًّا بدل كتابة تاريخ غير دقيق، ولا ذكر لـchangefreq ولا priority فلا يُكتبان، وURLs التي تحتوي index.html ممنوعة صراحةً، ومسارات المحتوى الذي لم يُنشر ممنوعة فيخرج /courses/ من sitemap لأن فهرسه غير منشور. وcanonical الدرس مقيس حرفيًا عند courses/programming-ai-baccalaureate-2/term-1/chapter-01/lesson-01/index.html سطر 8 بصيغة مجلد وشرطة نهائية وبلا index.html، فبند تطابق loc مع canonical حرفيًا نُفِّذ بالنسخ لا بالاختراع
التعارض المقيس بين ADR-0003 سطر 153 «لا يُضاف sitemap» وADR-0004 سطر 418 الموجب لإنشائه حُسم بأسبقية ADR-0004 الزمنية، ولم يُعلن أي ADR Superseded، وشقّ Structured Data وOpen Graph من ADR-0003 سطر 153 بقي ساريًا
قياس CSS حسم صيغة الوسم: .action-link عند 152 و171 و185 و195 و204، والقراءة من 145 إلى 175 أثبتت أنه عضو في قائمة محدِّدات رأسية مع .button و.phone-link و.links a وليس موصوفًا بأب، و.page-section عند 304 بمحدِّد غير مقيَّد. فأُعيد استخدام الـclassين بلا قاعدة CSS جديدة وبلا لمس parmaga.css. وgrep على href="#" في index.html أعاد صفر أسطر، أي لا شريط تنقّل بمراسٍ داخلية يلزم تحديثه عند إضافة قسم
ADR-0001 سطر 43 يسجّل نيّة تصميم بأن نمط مجلد لكل درس يحتوي index.html «يمكن لهذا النمط توفير روابط نظيفة بحالة HTTP 200 دون Router ودون JavaScript»، وهذه نيّة موثَّقة لا قياس حيّ. فسلوك directory-index على المضيف يبقى Unknown ويُفحص بشريًا بعد النشر، ولا يُصحَّح فشلٌ محتمل بإضافة index.html إلى الرابط لأن ذلك يخالف ADR-0004 سطر 209
انحراف تاريخي مقيس بالغياب: الدرس الأول نُشر بلا sitemap.xml، خلافًا لـADR-0004 سطر 422 الموجب تحديثه في commit النشر نفسه. يُسجَّل ولا يُعاد كتابة ماضيه، وهذا الـPR تنفيذ متأخر للالتزام لا استحداث له
حادث تسليم مقيس وتصحيحه: قُدِّم محتوى sitemap.xml نصًّا في رسالة معماري بلا آلية كتابة، فلُصق في bash وأخرج تسعة أسطر syntax error بلا أثر في الشجرة، ثم أنشأه المالك بمحرِّر خارجي. والملف الناتج مطابق للمحتوى المعتمد حرفًا بحرف وبلا مسافة ذيلية، لكنه CRLF تام بتسعة CR وتسعة أسطر و292 بايت وبصمة 9a73c76ad924b6a2c59bac6bb4560da747cd83c2f383d4da0e1e6a1172f595f4، وGit لا يُطبّعه لأن .gitattributes سطره الفعّال الوحيد *.svg -text بلا * text=auto. فطُبِّق sed -i s/\r$// قبل الـstaging على حدّ القاعدة الثامنة، والبصمة قبل التصحيح مقيَّدة أعلاه فلا يُمحى دليل
الدرس الخامس: محتوى ملف لا يُسلَّم لصقًا في طرفية. كل ملف جديد يُكتب بـheredoc بمحدِّد مقتبس، وكل سكربت مؤقت يُكتب تحت /tmp لا داخل الشجرة كي لا يظهر في git status ولا يُقيَّد سهوًا. ويُنفى تسرّب المحدِّد بـgrep -c على اسم المحدِّد وعلى << بنتيجة صفر
الدرس السادس: git status --porcelain=v1 بلا -uall لا يكشف بالضرورة ما يكشفه معه. صيغة بوابة STOP & VERIFY الحالية بلا -uall، ولولا القراءة بـ-uall لبقي ملف غير متعقَّب في الجذر بلا قياس. يُوصى بترقية صيغة البوابة إلى -uall في handoff قادم، وهي توصية لا رفعًا لعقد
نطاق هذا الـPR أربعة ملفات لا خامس: إنشاء sitemap.xml بنهايات LF في الجذر بعنصرَي loc فقط، وتعديل index.html بإدراج CRLF واحد قبل مرساة section id="centers" المُثبت وحدتها بـgrep -c بنتيجة 1، وإنشاء docs/decisions/ADR-0016-lesson-entry-and-sitemap.md بنهايات LF، وإلحاق هذا السجل بنهايات CRLF وبحذف صفر. ونصّ وصلة الدرس مقروء برمجيًا من h1 صفحة الدرس لا مكتوبًا من الذاكرة. وصفر تعديل في parmaga.css وlesson-viewer.js وصفحة الدرس والأصول وtools وtests و.github و404.html وCNAME و.gitattributes وPROJECT_VISION.md وREADME.md وأي ADR قائم
ما يبقى Unknown ولا يُفترض: سلوك directory-index على المضيف الحيّ لمسار الدرس، وأربعون مطابقة انقطعت من grep الفهرسة عند حدّ head -60 من أصل 106 فلم تُقرأ مطابقات ما بعد ADR-0004 سطر 857، واسم سياق Gate A الدقيق ووجود ruleset يفرض checks، ونتيجة الفحص البشري لقسم centers بعد PR #30، وعنوان القسم الحاوي لـADR-0003 سطر 210، وسبب فجوة run_number 63، وانتهاء artifact الفحص المتصفحي في 2026-09-22
أرقام دمج هذا الـPR وGate A تُقيَّد بسجل لاحق بعد الدمج لا قبله، على عرف الدفتر
الخطوة التالية الوحيدة: فتح PR من الواجهة بدمج merge commit لا squash، وانتظار Gate A، ثم الفحص البشري لرابط الدرس من الرئيسة على الهاتف، ثم قرار مالك. وبالتوازي وبلا انتظار: تفعيل required check بسياق Gate A وحده دون Browser baseline لأن المقيس نجاح واحد والعرف يشترط ثلاثة متتالية على الشجرة نفسها عبر workflow_dispatch

PR 4 — استيعاب بنية منهج البكالوريا 2 وعرضها في الرئيسة — قرار ADR-0017 — سجل قياس واحد، وثلاثة ملفات، وتنسيق فروع بصفر ملفات

بوابة STOP & VERIFY مقيسة على main بصيغة -uall: ff exit=0، وHEAD عند a3821e82a95cb43f192c882946c4f3c28544ac04 مطابقًا لمخرج git ls-remote origin refs/heads/main، وشجرة عند 9386140f2ef9338e5766446ac332e70566ea3fb6، وgit log --merges -1 على origin/main يعطي Merge pull request #31، وporcelain -uall فارغ تمامًا، وrev-list --left-right --count يعطي 0 0، و146 اختبارًا بحالة خروج صفر وverifier بحالة خروج صفر مقيسين بلا أنبوب، والبصمات الخمس 181ee8f7 وb2f3 و01422204 و003a وf97d159f و0f3f وfca6d42d و7105 و1fcb500d و9191 مطابقة للـbaseline، والدفتر 1056 سطرًا و1056 CR قبل هذا الإلحاق، وindex.html 308 سطرًا و308 CR، وستة عشر ملف ADR بلا فراغ في الترقيم فرقم 0017 حرّ.

أرقام دمج PR #31 وGate A: merge_commit_sha هو a3821e82a95cb43f192c882946c4f3c28544ac04 وهو رأس main، وشجرته 9386140f2ef9338e5766446ac332e70566ea3fb6، وهذان Confirmed محليًا في هذه الجلسة بمخرج git rev-parse وgit log --merges لا بقراءة واجهة. وGate A على فرع #31 run 34317973265 وrun_number 65، وعلى main run 34318001758 وrun_number 66، وBrowser baseline run 34317973308 وrun_number 3، وPages deployment 6343715230 — هذه الأربعة منقولة عن handoff PR #31 ولم تُقس في هذه الجلسة فتبقى Reported.

تنسيق الفروع المحلية بصفر ملفات وصفر commit وصفر push. الفرعان feat/discoverability-entry-and-sitemap وfeat/centers-smart-center حُذفا من الخادم بعد الدمج، وذلك Confirmed من مصدرين: مخرج git fetch --prune الذي أعلن deleted للمرجعين، وغياب أي refs/heads/feat في مخرج git ls-remote origin. وقبل الحذف المحلي قيست خمسة أدلة متقاربة: git branch --no-merged main خرج فارغًا، وgit merge-base --is-ancestor أعطى exit=0 للفرعين معًا، وgit log --oneline --all --not main أعطى صفر commit أي لا عمل محليًا خارج main، وgit stash list صفر، وreflog الفرعين كامل بلا ثغرة إذ centers أُنشئ من c626a09 ثم commit واحد 64dc28a3 ثم fast-forward إلى 7910aa2، وdiscoverability أُنشئ من 7910aa2 ثم commit واحد fce7d415. ثم نُفِّذ git branch -d بالصغيرة لا -D فبقي حارس Git قائمًا، والمخرج Deleted was fce7d41 وDeleted was 7910aa2. وبعده branch -a يعطي main وremotes/origin/main فقط، وporcelain -uall صفر مسار، وHEAD بلا تغيير. ولم يُشغَّل git gc ولا git prune.

وUnknown أُغلق بقياس غير متوقَّع: مخرج git ls-remote origin يحتفظ بـrefs/pull/NN/head لكل PR من 1 إلى 31، وrefs/pull/30/head يساوي 64dc28a3f65e17c6516c2cc116ac2c23b0fcfa8c بالضبط، فلا commit دُفع إلى الفرع بعد رأسه المدموج من جهاز آخر. واحتمال دفعٍ خارجي كان موسومًا Unknown فصار منفيًّا. و64dc28a3 نفسه مبلوغ من main بـis-ancestor exit=0 ورسالته feat(home): add Smart Center first in centers list بتاريخ Tue Sep 8 18:47:23 2026. ووسم واحد في المستودع هو pre-phase-01 عند 8908fde4405ed02767441217d406ed5e34ebecab ونوعه commit أي وسم خفيف، قيس ولم يُلمس.

بنية المنهج مقيَّدة Reported من مستند المالك لا Confirmed. المستند خارج المستودع، مصدره المالك، واسمه البرمجة والذكاء الاصطناعي - الصف الثاني الثانوي، وهو فهرس محتوى بلغتين بلا طبعة ولا سنة مذكورتين، وأُرفق في صورة أربع صفحات فهرس. والمنشور على المنصة مذكرة المالك لا كتاب الوزارة، والالتزام مقصور على أسماء الوحدات والدروس وتقسيم الترمين، وأرقام صفحات المستند مستبعدة بطلب المالك صراحةً فلا تدخل المستودع. والعدّ من المستند: سبع وحدات وثلاثة وعشرون درسًا، الترم الأول أربع وحدات بأربعة عشر درسًا بتوزيع 4 و3 و3 و4، والترم الثاني ثلاث وحدات بتسعة دروس بتوزيع 3 و3 و3، وترقيم الوحدات متصل من 1 إلى 7 عبر الترمين كما يعنونه المستند بالفصول 1 إلى 4 والفصول 5 إلى 7. والعدّان العربي والإنجليزي تطابقا. ويذكر الفهرس الإنجليزي للترم الثاني مدخلي Answers وGlossary and Index بلا مقابل عربي، ولا يُعدّان وحدة.

مرساة الربط بين ترقيم المنهج وترقيم المسارات مُثبتة عند نقطة واحدة لا سلسلة. عنوان أول درس في المستند تطور تكنولوجيا المعلومات والتحول الاجتماعي، ومقابله الإنجليزي Development of Information Technology and Social Transformation، وكلاهما مطابق حرفيًا لصفحة الدرس المنشور: h1 عند السطر 16 وeyebrow عند السطر 15 بنصّ الدرس 1-1 — البرمجة والذكاء الاصطناعي — البكالوريا 2، وقُرئا من الصفحة الحية بحالة 200 وtext/html ثم أُثبتا محليًا بـgrep -c بنتيجة 1. فالمطابَق واحد من ثلاثة وعشرين، والاستقراء إلى بقية الوحدات فرضية عمل تُقاس عند النشر ولا تُفترض.

قياس index.html: قبل التعديل 308 سطرًا و308 CR وبصمة fca6d42d98b5ceae2f4480aa1676e28abd6ea965c7780b14b062b778d1e37105 و10187 بايت. وبعد التعديل 345 سطرًا و345 CR وبصمة edf8fe9db3d89731b3d5c0efa235209e98a3c3a2494f4649a49bf5183f498174 و12944 بايت. والتعديل استبدال واحد لكتلة أربعة أسطر بكتلة واحد وأربعين سطرًا، نُفِّذ بسكربت Python تحت /tmp يقرأ بايتات ويكتب بايتات، وأُقفل بستة asserts سابقة للكتابة: بصمة المدخل، وعدد CR يساوي 308، ووحدة المرساة بنتيجة 1، وعدد أسطر الكتلة يساوي 41، وفرق الطول، وتساوي CR وLF عند 345، ووحدة رابط الدرس بنتيجة 1. وخريطة القسم بعد التعديل مقيسة بـgrep -n: section id=lessons عند 116، وh3 الوحدات السبع عند 120 و126 و131 و136 و142 و147 و152، وa.action-link الوحيد للدرس عند 121. والبصمات الأربع الأخرى مطابقة بايتًا ببايت بعد التعديل، ومنها sitemap.xml عند 1fcb500d و9191 دون تغيير لأن لا مسار لمحتوى غير منشور يدخله.

فشل مقيس يُسجَّل ولا يُخفى: في هذه الجلسة بحث المعماري عن مرساة السطر 118 بنمط action-link href بلا علامة تنصيص فأعاد grep صفر إصابة، فاستنتج خطأً أن صيغة السطر في handoff PR #31 غير مطابقة للملف. ثم أثبت مخرج sed -n 112,126p أن الملف مطابق للـhandoff حرفًا بحرف وأن النمط هو المكسور. هذا تكرار للدرس الثالث: المخرج صحيح والتوقّع يُصلح لا العكس. ولم يُبنَ على الاستنتاج الخاطئ أي كتابة، لأن الكتابة كانت مؤخَّرة إلى ما بعد قياس بايتات المرساة.

دين مقيس في README: مخرج grep -n على ADR-001[3-6] يعطي أربعة أسطر لـ0013 و0014 وحدهما، عند 84 و85 في شجرة الملفات وعند 187 و188 في الوصف، ولا ذكر لـADR-0015 ولا ADR-0016. فالفهرس متأخر بقرارَين. وADR-0012 سطر 352 وADR-0014 سطر 93 يوجبان أقل تعديل فهرسي لازم في README، لكن كلًّا منهما بند في نطاق قراره لنفسه لا قاعدة عامة، وجلستا 0015 و0016 لم تنفّذاه — مقيس بالغياب. فهو عرف انقطع لا عقد ساري، وسدّه قرار مالك.

نطاق هذا الـPR ثلاثة ملفات لا رابع: إنشاء docs/decisions/ADR-0017-curriculum-structure-and-lesson-index.md بنهايات LF و121 سطرًا وصفر CR وبلا تسرّب محدِّد heredoc مُثبتًا بـgrep بنتيجة صفر، وتعديل index.html باستبدال واحد، وإلحاق هذا السجل بنهايات CRLF وبحذف صفر. وصفر تعديل في parmaga.css وlesson-viewer.js وصفحة الدرس والأصول وsitemap.xml وtools وtests و.github و404.html وCNAME و.gitattributes وPROJECT_VISION.md والبروتوكول وأي ADR قائم. ولا package manifest: نُفي package.json وpackage-lock.json وrequirements.txt وpyproject.toml وnode_modules بالغياب. وgit diff --check بصفر، وgit status --short -uall بمسارين بعد تنظيف __pycache__.

الفحص البشري بعد التعديل نفّذه المالك وأعلن نتيجته: فُتحت الرئيسة على الهاتف، والوحدات السبع تُقرأ بوضوح، والرابط الوحيد يعمل. وهذا الضمان الوحيد لقسم #lessons إذ لا اختبار يقرأ index.html الجذري، والعزل مقيس في مواضع الجرد الأربعة المسجَّلة سابقًا.

ما يبقى Unknown ولا يُفترض: اسم سياق Gate A الدقيق ووجود ruleset يفرض checks، وحالة الحماية الكلاسيكية على main وهي Reported بـenabled false وcontexts فارغة منقولة عن handoff ولم تُقس، وrun_number 2 للـharness فشرط الثلاث نجاحات المتتالية على الشجرة نفسها لم يتحقق، وسبب فجوة run_number 63، وانتهاء artifact الفحص المتصفحي في 2026-09-22، وهل في مذكرة المالك تقسيم داخلي للدروس يخالف تقسيم المنهج فلم يُذكر ولا يُفترض، وهل تطابق عناوين الوحدات في متن الكتاب عناوينها في الفهرس حرفيًا.

وأرقام دمج هذا الـPR وGate A تُقيَّد بسجل لاحق بعد الدمج لا قبله، على عرف الدفتر. والخطوة التالية الوحيدة: فتح PR من الواجهة بدمج merge commit لا squash، وانتظار Gate A، ثم قرار مالك. وخارج النطاق بقرار لاحق مستقل: فهرس /courses/ وفهارس Course وTerm وChapter، وروابط Previous وNext، وأي حارس آلي لاتساق الفهرس أو sitemap، وترقية SHA الـactions المثبَّتة على Node.js 20 المُهمَل، وclass center-schedule الدلالي، وبنود V2 المتصفحية من ADR-0013 الممنوعة نصًّا في ADR-0015 القسم 4.

تصحيح نطاق بالإلحاق لا بالتعديل: العبارة أعلاه «نطاق هذا الـPR ثلاثة ملفات لا رابع» صدرت قبل قرار المالك في مسألة فهرس README، ثم اختار المالك الخيار أ. فصار النطاق أربعة ملفات ورابعها README.md، وتبقى العبارة السابقة قائمة في السجل كما كُتبت ولا تُعدَّل.

قياس README قبل التعديل: 194 سطرًا و194 CR أي CRLF تام، وثلاث وثلاثون مطابقة لـADR فيه، وفهرسه متوقف عند ADR-0014 في موضعين — شجرة الملفات عند 84 و85، والأوصاف عند 187 و188 — فلا ذكر لـADR-0015 ولا ADR-0016. والتعديل موضعان بلا حذف محتوى: تحويل سطر الشجرة الأخير من الزاوية إلى التفريعة وإضافة ثلاثة أسطر لـ0015 و0016 و0017 مع نقل الزاوية إلى آخرها، وإدراج ثلاثة أسطر وصف بعد سطر وصف ADR-0014. ونُفِّذ بسكربت Python تحت tmp يقرأ بايتات ويكتب بايتات، وأُقفل بـasserts سابقة للكتابة: عدد CR يساوي 194، ووحدة مرساة الشجرة بنتيجة 1، ووحدة مرساة الوصف بنتيجة 1، وخلوّ بادئة الشجرة من أي حرف أو رقم، والناتج 200 سطرًا و200 CR بتساوي CR وLF. وسطر وصف ADR-0015 مُصاغ من عنوان الملف ومن قسم الحالة فيه ومن حدود الأدوات المقتبسة في handoff PR 31، لا من قراءة كاملة لمتنه، فيُوسم Reported حتى يُقرأ متنه.

وnumstat المقيس قبل هذا الإلحاق: index.html بتسع وثلاثين إضافة وحذفين لا بإحدى وأربعين وأربعة، لأن سطر فتح القسم وسطر إغلاقه لم يتغيّرا فحسبهما Git غير معدَّلين، والحساب متسق إذ 41 ناقص 2 يساوي 39 و4 ناقص 2 يساوي 2. والدفتر بثمانٍ وعشرين إضافة وصفر حذف. ونفي تسرّب محدِّد heredoc في النطاق المُلحق مقيس بـassert داخل السكربت قبل الكتابة، على الأسطر 1057 إلى 1084، بلا مطابقة لعلامة heredoc المزدوجة ولا لاسم المحدِّد. والمطابقة الوحيدة في الملف كله سابقة لهذا الإلحاق ورقم سطرها مطبوع في مخرج السكربت، وهي محتوى مقصود لا تسرّب، وهو تكرار لحالة PR 31 حيث خرج العدّاد واحدًا وكان محتوى مشروعًا. وأرقام numstat النهائية بعد إضافة README تُقرأ في مخرج الجلسة، وأرقام الدمج وGate A تُقيَّد في سجل لاحق بعد الدمج على عرف الدفتر.

PR 5 — هوية الأيقونات وملف التثبيت وكتلة الهوية المشتركة في رأس كل صفحة — قرار ADR-0018 — سجل قياس واحد، وتسعة عشر مسارًا

بوابة STOP & VERIFY مقيسة على main بصيغة -uall قبل أي كتابة: ff exit=0، وHEAD عند ee86e1a201b63fe30fc1eb6f0124f3ab161878e4 مطابقًا لمخرج git ls-remote origin refs/heads/main، وشجرة عند dcf6f8439f874c2a618d3292a83a995e28f458cd، وgit log --merges -1 على origin/main يعطي Merge pull request #32، وporcelain -uall فارغ تمامًا، وrev-list --left-right --count يعطي 0 0، و146 اختبارًا بحالة خروج صفر وverifier بحالة خروج صفر مقيسين بلا أنبوب، والبصمات الستة مطابقة للbaseline، والدفتر 1090 سطرًا و1090 CR، وindex.html 345/345، وREADME.md 200/200، وسبعة عشر ملف ADR بلا فراغ فرقم 0018 حرّ.

أرقام دمج PR #32 وبواباته، Confirmed من REST العام بلا token ومن Git محليًا: merge_commit_sha هو ee86e1a201b63fe30fc1eb6f0124f3ab161878e4 وهو رأس main، وmerged_at وclosed_at 2026-09-09T07:41:19Z، وmerged_by amr-abd-elsalam، وhead sha ea8855c9a930cb0072d139f7492c13e97860ee93 وشجرته dcf6f843 نفسها أي أن الدمج لم يغيّر شجرة، وnumstat الPR إحدى وعشرون ومئتا إضافة وثلاثة حذوف في أربعة ملفات بcommit واحد. وGate A - Lesson verification على الفرع run 34324967999 وrun_number 67 وconclusion success في سبع ثوانٍ وcheck-run 102380014145، وعلى main بعد الدمج run 34325130782 وrun_number 68 بحدث push وsuccess. وBrowser baseline - CLI harness على الفرع run 34324968056 وrun_number 4 وsuccess في إحدى وعشرين ثانية وcheck-run 102380013975، وهذا يصحّح run_number 2 المنقول عن handoff سابق وكان موسومًا Unknown لا مقيسًا. ولم يُشتغَّل الharness على main إذ workflow_runs لsha الدمج يعطي total_count=2، وهو متسق مع browser-baseline.yml بحدثي pull_request وworkflow_dispatch فقط. ونشر Pages run 34325130358 وdeployment 6344959040 في بيئة github-pages ووظائفه الثلاث build وreport-build-status وdeploy كلها success وآخرها 07:41:58Z.

حاشية مقيسة على البوابتين لم تُسجَّل قبلًا بدليلها: كلتاهما success مع annotations_count واحد وannotation_level warning ونصّه أن Node.js 20 مُهمَل وأن actions تستهدفه تُدفَع قسرًا إلى Node.js 24، والactions المسمّاة هي checkout@11bd71901bbe5b1630ceea73d27597364c9af683 وsetup-python@0b93645e9fea7318ecaed2b359559ac225c90a2b في Gate A، وcheckout نفسه وupload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02 في الharness. ليست فشلًا، ولا تمنع فرض required check باسم Gate A - Lesson verification، وترقية الactions مسجَّلة خارج النطاق منذ سجل PR 4 فتبقى كذلك.

عزل الverifier عن الأصول غير الدرسية Confirmed بالاقتباس لا بالمعنى: ASSET_ROOT_PARTS يساوي assets وlessons في tools/verify_lesson.py:41، وdiscover_assets في :345 يبني base من هذين الجزأين فيمشي على assets/lessons وحدها، ويُرشِّح بامتداد svg، ويشترط طول المسار يساوي طول ASSET_ROOT_PARTS زائد خمسة برسالة تسمّي المسار القانوني حرفيًا. فحارسان مستقلان، وassets/images وجذر المستودع خارج الجرد. ولا اختبار يقرأ رأس أي صفحة: البحث عن head و<link و<meta وicon وtheme-color في test_lesson_ui_contract.py أعطى سبع مطابقات سُردت كلها بلا قطع، وهي تعليق عربي عند 137 ودالة _balanced_block عند 512 إلى 523 وسطرا @media hover عند 560 و561، وصفر مطابقة في verify_lesson.py. والبحث عن 404 وfavicon وmanifest وwebmanifest عبر tests وtools أعطى مطابقات manifest بمعنى ملف JSON للدروس وحده، وصفر مطابقة لfavicon أو webmanifest أو 404. وgrep -rc على 404 في tests وtools أعطى مخرجًا فارغًا بعد إسقاط الأصفار.

الحالة قبل هذا الPR مقيسة بالغياب محليًا: 404.html بصفر أيقونة وصفر theme-color ورأسه سبعة عناصر، وصفحة الدرس المنشورة بصفر أيقونة وصفر og وصفر theme-color، ولا favicon.ico ولا manifest.webmanifest ولا site.webmanifest ولا sw.js ولا service-worker.js في الجذر بمخرج No such file لخمستها، وعدّ manifest في الصفحات الثلاث صفر. والأحجام قبل التعديل index.html 12944 بايتًا و404.html 887 بايتًا وصفحة الدرس 50193 بايتًا. وصفحة الدرس CRLF تام 575 سطرًا و575 CR، وهو رقم لم يُقس في أي handoff سابق.

عيوب الأصول السابقة مقيسة ببايتاتها بمكتبة Python القياسية وحدها بلا تثبيت حزمة وبلا شبكة: حبر العلامة كان 658DE2 بثلاثة آلاف وخمس مئة وستة وعشرين بكسلًا معتمًا في fav180 من أصل اثنين وثلاثين ألفًا وأربع مئة، والبحث عنه في كل css وhtml وmd أعطى صفر مطابقة سردًا وعدًّا، فاللون كان بلا توكن ولا تعريف ولا توثيق في المستودع كله. وتباينه على الورق FDFBF2 يساوي 3.17:1 بحساب WCAG، وهو يعبُر عتبة 3:1 لغير النص بهامش ضيق ولا يفشلها، وهذا تصحيح لادعاء سابق في هذه الجلسة وصفه بالفشل. وfav180 كان شفافًا بنسبة 76.8% وcolortype ستة بلا tRNS، وapple-touch-icon الشفاف يُركَّب على أسود في iOS. وfav16.png وfav16D.png متطابقان بايتًا عند 1d39eb0fca54b7605c18d14986550353fda8d39f7e27c15912b5f095ad2b4b43، وfav32.png وfav32D.png متطابقان عند 58581a5ddcd86fdb43edef3c9f30f153e1fae50703fc3adfc6ddde5fee67dbd0، فوسمَا prefers-color-scheme في index.html كانا بلا أثر وظيفي. وإطار العلامة في fav180 القديم 124 في 164 بهوامش ثمانٍ وعشرين يمينًا ويسارًا وثمانٍ أعلى وأسفل، أي 91.1% من الارتفاع بلا هامش يحتمل تدوير زوايا iOS. وfav16 القديم لم يحتوِ الحبر المعتم في أعلى ثماني قيم أصلًا، وهي بصمة تصغير آلي فاشل.

انضباط ADR-0002 مقيس بصفر خرق قبل هذا الPR: مخرج grep على قيم الألوان الست عشرية في assets/css/parmaga.css أعطى سبع عشرة مطابقة كلها في الأسطر 13 إلى 31 داخل كتلة :root بلا استثناء واحد، فبند ADR-0002:23 «تكون كتلة :root هي المكان الوحيد المسموح فيه بكتابة قيم الألوان الخام» منفَّذ حرفيًا. والمواضع خارج CSS اثنان فقط في المستودع كله: ADR-0002:37 وهو توثيق تباين لا تطبيق، وindex.html:16 وهو الاستثناء الموثَّق لtheme-color. وقرار ADR-0018 يُبقي البند ساريًا ويُعلن قائمة استثناء مغلقة بخمسة مواضع لا سادس. وثلاثة أنماط ASCII بسيطة مستقلة هي wood و7A4E28 وtheme أعطت صفر مطابقة على ADR-0002 وهو 62 سطرًا، فادعاء handoff سابق بأن theme-color «يمسّ ADR-0002» غير مسنَد بنصّ حرفي، والمسنَد بنصّه هو ADR-0002:23 و:27 و:48 وسطر الهوية الكريمية والخشبية والكحلية و:37 الذي يوثّق أن الكحلي 1B4C7E على الورق FDFBF2 يحقق تقريبًا 8.5:1 — وحساب مستقل في هذه الجلسة أعطى 8.59:1 فطابق.

اختيار الحبر الجديد وتصحيح حجّته: اعتُمد 1B4C7E أي --pg-navy-700. ومسافات RGB محسوبة لا مقدَّرة: 2E6DA4 يبعد نحو 88.8 وهو الأقرب فعلًا، و1B4C7E يبعد نحو 140.4، و163C63 نحو 170.1. فادعاء المعمارية بأن 1B4C7E هو «أقرب أزرق في اللوحة» كان خاطئًا وصُحّح قبل أن يُكتب حرف. والسند الصحيح للاختيار أن 1B4C7E أحد ثلاثة ألوان تسمّيها هوية ADR-0002 نصًّا، وأن الحبر السابق بلا سند في المستودع، وأن التباين يتضاعف من 3.17:1 إلى 8.59:1 وهو ما يُقرأ في مقاس ستة عشر بكسلًا حيث تحكم بكسلات معدودة.

الأصول الجديدة أُنتجت خارج المستودع بأدوات المالك librsvg وImageMagick من assets/images/parmaga-mark.svg، بلا Inkscape وبلا تكبير بالذكاء الاصطناعي وبلا أي مولّد داخل المستودع أو CI، التزامًا بADR-0007:75 وADR-0015. وكلها depth ثمانية وinterlace صفر. والأبعاد وإطار العلامة مقيسان بسكربت قراءة فقط تحت tmp: fav16 و fav16D ستة عشر في ستة عشر بإطار أحد عشر في أربعة عشر، وfav32 وfav32D اثنان وثلاثون في اثنين وثلاثين بإطار عشرين في ستة وعشرين، وfav180 مئة وثمانون في مئة وثمانين بإطار مئة وتسعة في مئة وأربعة وأربعين ونسبة 0.7569، وfav192 مئة واثنان وتسعون في مئة واثنين وتسعين بإطار مئة وستة عشر في مئة وأربعة وخمسين ونسبة 0.7532 — وهذا يصحّح مئة وسبعة عشر المُبلَّغة أولًا، والفرق بكسل واحد سببه تقريب مئة وأربعة وخمسين مضروبة في 0.7561، وfav512 خمس مئة واثنا عشر في خمس مئة واثني عشر بإطار ثلاث مئة وعشرة في أربع مئة وعشرة ونسبة 0.7561، وfav512-maskable بإطار مئتين وثمانية عشر في مئتين وثمانية وثمانين ونسبة 0.7569، وog-cover ألف ومئتان في ست مئة وثلاثين بإطار مئتين واثنين وأربعين في ثلاث مئة وعشرين ونسبة 0.7562. وتقارب النسب الخمس داخل نطاق 0.0037 حول النسبة المقيسة للعلامة الأصلية 0.7561 برهان مقيس على أن الخمسة صُدِّرت من متجه واحد لا من نقطيات متفرقة.

المعايير القاطعة للأصول عبَرت كلها: clear يساوي صفرًا وpartial-alpha يساوي صفرًا في fav180 وfav192 وfav512 وfav512-maskable وog-cover، فصفر شفافية في كل أصل مثبَّت وعطب التركيب على أسود منتهٍ. واتجاه اللون مطابق للمواصفة: fav180 أغلبه FDFBF2 بنسبة 76.5% وحبره 1B4C7E بنسبة 19.1%، وfav192 وfav512 وfav512-maskable أغلبها 1B4C7E وحبرها FDFBF2 على الاتجاه نفسه حتى لا يُظهر الجهاز أيقونتين مقلوبتين لتطبيق واحد، وog-cover أغلبه FDFBF2 بنسبة 95.3%. وهامش القصّ الدائري للmaskable آمن بحساب لا بتقدير: نصف قطر إطار العلامة يساوي الجذر التربيعي لمجموع مربعي مئة وتسعة ومئة وأربعة وأربعين أي نحو 180.6، ونصف قطر دائرة القصّ 204.8، فالفائض 24.2 بكسل. وfavicon.ico هو MS Windows icon resource بثلاث صور، ووجود المقاس ثمانية وأربعين Confirmed بحساب البايتات: ست ترويسة زائد ثمانية وأربعين لثلاث مُدخلات زائد أربعين ومئة وأربعة وعشرين وألف للمقاس ستة عشر زائد أربعين وأربعة آلاف ومئتين وأربعة وعشرين للمقاس اثنين وثلاثين زائد أربعين وتسعة آلاف وست مئة للمقاس ثمانية وأربعين يساوي خمسة عشر ألفًا وستة وثمانين بايتًا وهو الحجم المقيس بالضبط. والمتجهان بلا text وبلا font-family وبلا image وبلا base64 وبصفر CR، وfavicon.svg يحمل FDFBF2 وprefers-color-scheme. والأصول التسعة النقطية بصماتها متمايزة كلها، وزوجا ستة عشر واثنين وثلاثين مختلفان فصار وسمَا prefers-color-scheme وظيفيين بعد أن كانا ميتين.

بصمات الأصول الجديدة: fav16.png عند 870f8915ee7dbae5ea53376ec82a7f1ccc920c060790d3ea89a40e1a1448de9c بثلاث مئة وثلاثة وعشرين وخمس مئة بايت، وfav16D.png عند ee68518ee8d67f4b50099a5adb213c0b9ef924e6f06e2092b7767ca52a1d0c8e بأربع مئة وستة وخمسين بايتًا، وfav32.png عند 00c601353e336b3d18e666f68a1ad97097d42a621a151bdc6fc2b7bdd81ba7fa بألف ومئة وخمسة وعشرين بايتًا، وfav32D.png عند 5cd1f65c8b408e7be44b7d2113bc021a9d5dcefcd3755f9fa23f2d6caad8900c بتسع مئة وأربعة وسبعين بايتًا، وfav180.png عند 690161e595c07f85f32d2561f9a5e250851d224c4b9a7785e643061a7d004e38 بسبعة آلاف وثماني مئة وتسعة وثمانين بايتًا، وfav192.png عند b6f21abb86d0438b8253e19e738b2d74759bbaebd5f0bfee6c2cceeb2da5fdd7 بثمانية آلاف وسبع مئة وستة وثمانين بايتًا، وfav512.png عند 3e664e83ad7402fe37809660b625ad7cdecf8f5f01cdbb0e02c308b8deb742ff بخمسة وعشرين ألفًا وسبع مئة وواحد وأربعين بايتًا، وfav512-maskable.png عند 4df9941fdddabebbb6d4464ad8af6a35464c470b36925974e054cb8b284915b5 بتسعة عشر ألفًا وخمسة بايتات، وog-cover.png عند 33176cdcecb232b0034ea3bd00848975d900148f96576c8898c1e7d5d9687801 بخمسة وعشرين ألفًا وثماني مئة وسبعين بايتًا، وfavicon.ico عند d4c97da47e49f1a7bf21f10a4404184b1b2d5673bf1c09c38900d32a5d76c9ab بخمسة عشر ألفًا وستة وثمانين بايتًا، وfavicon.svg عند df7afcc5bd86085df3058293deef8c1afe3688f0b99f6a381e3d91966eb662d1 بألف وثمانية وعشرين بايتًا، وassets/images/parmaga-mark.svg عند b5205c06cb678de4ba79c5039ebab972f19cf5be6274bb784d0c7f0beacb6f2c بتسع مئة وتسعة وعشرين بايتًا. والبصمات الخمس المُسقَطة للأصول المُستبدَلة هي 1d39eb0f لfav16 و1d39eb0f لfav16D و58581a5d لfav32 و58581a5d لfav32D وdcfff6eb675f2e21c75fff2f064b38720678bb4878ec1eec7a4e03ce61d109a0 لfav180، وهي تُقيَّد هنا لأنها ثوابت قياس سابقة لا لأنها مجمَّدة، فلا أحد منها في قائمة الملفات المجمَّدة.

أمان بايتات الثنائيات مُثبَت عمليًا لا نظريًا: .gitattributes سطره الفعّال الوحيد svg بلا text ولا يحتوي text=auto، وقياس سبعة ملفات بمقارنة sha256 في الشجرة مع مخرج git cat-file -p على مسار الفهرس أعطى سبع نتائج OK وصفر MISMATCH. فبايتات PNG وICO وSVG تُقيَّد كما هي.

قياس الملفات المُعدَّلة: 404.html من 010a7d20dd4f00baa52891256de559934e7c08a116fb9d6a73ac3b15df3b6767 وستة وعشرين سطرًا وستة وعشرين CR، إلى 3857c3f4cb84ad1886f229e18a14326528809b42d36c7cbce89ec77562452799 وستة وثلاثين سطرًا وستة وثلاثين CR، بإدراج كتلة الهوية تسعة أسطر وسطرًا فارغًا قبل مرساة الstylesheet المُثبت وحدتها بعدّاد واحد. وindex.html من edf8fe9db3d89731b3d5c0efa235209e98a3c3a2494f4649a49bf5183f498174 وثلاث مئة وخمسة وأربعين سطرًا، إلى 891381a3fe885bf771336ebb0ab9ceb81f93a752f3c7d93801c5a5220bfb09a8 وثلاث مئة واثنين وخمسين سطرًا، بثلاثة استبدالات: سطرا favicon.svg وfavicon.ico بعد theme-color، وسطر manifest قبل canonical، وتبديل og:image إلى og-cover.png مع إضافة og:image:width وog:image:height. وصفحة الدرس من f97d159f794d110efe5ac514f631273b93b0318ae42af66bd50d5f3fa5baf0f3 وخمس مئة وخمسة وسبعين سطرًا، إلى ff25acd74aa5d440f02d94af299c980bb0b2594666bc850a9e0cc388b2338044 وخمس مئة وواحد وتسعين سطرًا، بإدراج كتلة الهوية تسعة أسطر وسبعة أسطر og. وكل ذلك بسكربت Python تحت tmp يقرأ بايتات ويكتب بايتات، وasserts سابقة للكتابة على البصمة وعلى تساوي CR وLF وعلى وحدة المرساة بعدّاد واحد وعلى فرق الطول وعلى العدد النهائي للأسطر وعلى نفي تسرّب المحدِّد. ونصوص og في صفحة الدرس مقروءة برمجيًا بregex من الملف نفسه لا مكتوبة من الذاكرة: العنوان من h1 عند السطر 16، والوصف من meta description عند السطر 7، والرابط من canonical.

إذن مكتوب على ملف مجمَّد: صرّح المالك نصًّا في هذه الجلسة بتعديل رأس صفحة الدرس lesson-01 وبإسقاط بصمتها f97d159f وتسجيل بصمة جديدة بدلًا منها. فبصمة القبول الجديدة لصفحة الدرس هي ff25acd74aa5d440f02d94af299c980bb0b2594666bc850a9e0cc388b2338044، وتحلّ محل السابقة في ثوابت القبول المذكورة في ADR-0016 §8 وADR-0017 §6 دون إعلان أي ADR منهما Superseded. واللمسة واحدة لا اثنتان بقرار معماري صريح: ضُمّت كتلة الهوية وog في تعديل واحد حتى لا تُسقَط بصمة الملف المجمَّد مرتين. وassets/css/parmaga.css وassets/js/lesson-viewer.js بقيتا مجمَّدتين بلا لمس عند 181ee8f7 و01422204، وsitemap.xml بلا تغيير عند 1fcb500d لأن manifest.webmanifest وfavicon.ico وfavicon.svg ليست صفحات محتوى بموجب ADR-0004 §17. وصورة الإعلان amr-abdelsalam-ad.png لم تُعدَّل ولم تُستبدَل ولم يُعَد تصديرها التزامًا حرفيًا ببند ADR-0002، وبقي استعمالها في picture عند السطرين للwebp وسطر img بلا لمس، وبُدِّل سطر og:image وحده — مُثبَتًا بعدّ عائلة الاسم ثلاث مطابقات بعد التعديل: PNG واحدة وwebp اثنتان.

انحراف مقيس يُسجَّل ولا يُخفى: المواصفة طلبت رسم مقاس ستة عشر في مقاسه بأنحف خط لا يقل عن بكسلين وبلا تمليس داخلي، والمُنتَج تصغير من المتجه بتمليس. نسبة الحبر المعتم داخل إطار العلامة تساوي 9.1% عند ستة عشر و21.2% عند اثنين وثلاثين، مقابل 39.3% في fav180 و39.2% في fav192 و42.1% في fav512 و41.4% في الmaskable و41.7% في og-cover. فالعلامة في المقاس الأصغر تُقرأ طرية. وهذا أفضل من السابق إذ صار الحبر المعتم في المرتبة الثانية بعد أن كان غائبًا من أعلى ثماني قيم، لكنه ليس ما وُوصف. أثره محدود لأن المتصفحات الحديثة تُقدّم favicon.svg وتتجاهل PNG الصغيرة، فيخدم fav16 المتصفحات القديمة وSafari وحدهما. وتحسينه اختياري بقرار لاحق ولا يوقف هذا القرار.

ثلاثة أخطاء مقيسة للمعمارية تُسجَّل ولا تُخفى. الأول: سكربت tmp/png_mark.py حسب كل بكسل معتم حبرًا، فأعاد إطارًا يساوي اللوحة كاملة وهوامش صفرًا في كل أصل بخلفية معتمة، فمخرجه على الأصول الجديدة لا قيمة له. سببه أنه كُتب حين كانت كل الأصول شفافة ثم أُعيد استعماله بلا تعديل منطقه، والمالك هو من التقط العطب. وبديله tmp/png_bbox.py يميّز الحالتين بنسبة الشفافية ثم يستبعد لون الخلفية ويصنّف كل بكسل بالأقرب بين الخلفية والحبر. الثاني: assert على count لسلسلة amr-abdelsalam-ad.png بقيمة ثلاثة، والصواب أن الامتداد png يظهر مرتين قبل التعديل ومرة بعده وأن الثلاثة إنما تكون على عائلة الاسم إذ اسم الwebp لا يحتوي png، فخلطت المعمارية العائلة بالامتداد، والمالك صحّحه إلى عدّ العائلة. الثالث وهو الأخطر: ادعت المعمارية أن فشل أي assert يترك الملفات كما هي لأن الكتابة آخر خطوة، وهذا باطل إذ الكتابة آخر خطوة في كل ملف على حِدة لا في السكربت، فكُتب 404.html فعلًا ثم فشل السكربت عند index.html وبقيت الشجرة في حالة نصف مكتوبة، ونجّاها نسخ المالك الاحتياطي تحت tmp لا تصميم السكربت. والنمط الصحيح المُعتمد بعده ومطبَّق في هذا الPR: احسب كل المخرجات في الذاكرة، ثم تحقّق من الجميع، ثم اكتب الجميع في نهاية واحدة. وهذا الدرس الثامن ويُضاف إلى السبعة المسجَّلة.

خطأان في المعايير لا في الملفات، يُسجَّلان تطبيقًا للدرس الثالث بأن المخرج صحيح والتوقّع يُصلح: توقّعت المعمارية أربعة عشر مسارًا كلها A في مخرج الفهرس، والمقيس خمسة M للملفات الموجودة المعدَّلة وتسعة A للجديدة، والعدد الكلي أربعة عشر صحيح والتصنيف كان خاطئًا. وطلبت عدّاد كتلة هوية يساوي تسعة على index.html فخرج عشرة، والمطابقة العاشرة هي التعليق الموثَّق عند السطر 14 الذي يحتوي كلمة theme-color نصًّا، وعدّ الوسوم التسعة منفصلًا أعطى واحدًا لكل منها فالإجمالي الفعلي تسعة بلا وسم زائد.

الأثر على وزن المستودع: الجديد ستة وتسعون ألفًا وأربع مئة وخمسة وأربعون بايتًا للأصول الاثني عشر، ونقصت الأصول الخمسة المُستبدَلة أحد عشر ألفًا وثماني مئة وسبعة وثلاثين بايتًا، فالصافي زيادة أربعة وثمانين ألفًا وست مئة وثمانية بايتات أي نحو 82.6 كيلوبايت. وصورة المشاركة نزلت من مليون وثمان مئة وثمانية وخمسين ألفًا وسبع مئة وستة وثلاثين بايتًا إلى خمسة وعشرين ألفًا وثماني مئة وسبعين، أي نحو جزء من اثنين وسبعين.

نطاق هذا الPR تسعة عشر مسارًا بالضبط: إنشاء docs/decisions/ADR-0018-brand-icons-and-web-manifest.md بنهايات LF ومئة وأحد عشر سطرًا وأربعة عشر ألفًا وثلاث مئة وسبعة وتسعين بايتًا وبصمة f9481d49f3a62c48d5ae290d34a2cc103649994234cf506faf0b80a1f2bde233، وإنشاء manifest.webmanifest بنهايات LF وبصمة bc2cb4f45f39e848fc215ef6e7f0d450aede55f9e9b4454c94e96e41d35e915c مُتحقَّقًا منه تحليليًا بjson.load بمخرج display minimal-ui وtheme_color 7A4E28 وbackground_color FDFBF2 وثلاث أيقونات، وإنشاء favicon.ico وfavicon.svg في الجذر، وإنشاء أربعة أصول نقطية وأصل متجه تحت assets/images، واستبدال خمسة أصول نقطية قائمة، وتعديل index.html و404.html وصفحة الدرس، وتعديل README.md بسطرين فهرسيين، وإلحاق هذا السجل. وصفر تعديل في parmaga.css وlesson-viewer.js وsitemap.xml وامتدادات الدروس وtools وtests و.github وCNAME و.gitattributes وPROJECT_VISION.md والبروتوكول وأي ADR قائم وrobots.txt الذي يبقى مُدارًا من Cloudflare بموجب ADR-0016 §7. ولا package manifest: نُفي package.json وpackage-lock.json وrequirements.txt وpyproject.toml وnode_modules بالغياب. وgit diff --check بصفر في الشجرة وفي الفهرس، و146 اختبارًا بصفر وverifier بصفر بلا أنبوب بعد كل مرحلة.

ما يبقى Unknown ولا يُفترض: حالة الحماية الكلاسيكية على main وهي Reported بenabled false وcontexts فارغة منقولة عن handoff ولم تُقس قط، ووجود ruleset يفرض checks، وسبب فجوة run_number 63، واسم الcheck-run الرابع على sha دمج #32 إذ قُطع المخرج عنده، وانتهاء artifact الفحص المتصفحي في 2026-09-22، ودعم Safari لfavicon.svg على أجهزة المالك، وسلوك زاحف معاينة واتساب مع og-cover، ونتيجة التثبيت على أندرويد وiOS. والأربعة الأخيرة لا تُقاس إلا بفحص بشري.

الفحص البشري الواجب ولا حارس آليًا بديلًا عنه، إذ manifest.webmanifest والأيقونات وكتلة الهوية كلها خارج جرد verify_lesson.py وخارج الاختبارات: تثبيت الموقع على أندرويد ورؤية الاسم والأيقونة وشاشة الإقلاع الورقية، وإضافته إلى الشاشة الرئيسية على iOS ورؤية أيقونة كحلية على ورق بلا مربع أسود، وفتح رابط الدرس ورؤية الأيقونة في التبويب في الوضعين الفاتح والداكن، ومشاركة رابط الدرس على واتساب ورؤية المعاينة بعنوان الدرس ووصفه وصورته. وقد نفّذ المالك في هذه الجلسة فحصًا بصريًا واحدًا وأعلن نتيجته Passed: العلامة الكريمية على الخلفية الكحلية مقروءة والانقلاب اللوني معتمد.

وأرقام دمج هذا الPR وبواباته تُقيَّد بسجل لاحق بعد الدمج لا قبله، على عرف الدفتر. والخطوة التالية الوحيدة: فتح PR من الواجهة بدمج merge commit لا squash، وانتظار Gate A، ثم الفحوص البشرية الأربعة، ثم قرار مالك. وبالتوازي وبلا انتظار: تفعيل required check بسياق Gate A - Lesson verification وحده وهو الاسم الحرفي المقيس، دون Browser baseline - CLI harness لأن العرف يشترط ثلاث نجاحات متتالية على الشجرة نفسها عبر workflow_dispatch والمقيس نجاحات على أشجار مختلفة. وخارج النطاق بقرار لاحق مستقل: Service Worker وتخزين الدروس مؤقتًا وهما مؤجَّلان بنصّ ADR-0018 البند الحادي عشر بلا إذن تنفيذ، وترقية SHA الactions المثبَّتة على Node.js 20 المُهمَل، ورسم صيغة مبسَّطة للمقاسات الصغيرة، وفهرس courses وفهارس Course وTerm وChapter وروابط Previous وNext، وأي حارس آلي لكتلة الهوية أو للmanifest.

مرحلة قرار ADR-0019 — Install Promotion UI — سجل baseline توثيقي، وثلاثة مسارات

القرار توثيقي بحت بلا كود منتج: نطاقه إنشاء docs/decisions/ADR-0019-install-promotion-ui.md، وفهرسته في README.md بموضعَي شجرة الملفات وقائمة الأوصاف، وإلحاق هذا السجل. وصفر تعديل في HTML أو CSS أو JavaScript أو manifest أو الأيقونات أو Service Worker أو Cache API أو tools أو tests أو .github. تنفيذ الواجهة يحتاج baseline جديدًا وإذن مالك مستقلًا وPR منفصلًا.

الـbaseline المقيس قبل تعديل README والدفتر: الفرع docs/adr-0019-install-promotion-ui، وHEAD عند d011f68e0d3d74360d5fc2d1e2f25f1993cad044 مطابق لـorigin/main، وrev-list --left-right --count يساوي 0 0. كانت الشجرة تحتوي ملف ADR-0019 غير متتبع وحده. اجتاز python3 -m unittest discover -s tests -v عدد 146 اختبارًا بحالة خروج صفر، واجتاز python3 tools/verify_lesson.py . بالنتيجة RESULT: PASS (0 errors)، وكان git diff --check بحالة خروج صفر. ملفات __pycache__ الناتجة عن الاختبارات حُذفت ولم تدخل النطاق.

أدلة DOM المقيسة والمنقولة من المالك مصنفة Confirmed: MATCHES=1، وMATCH_1_LINE=36، وMATCH_1_ANCESTORS=html > body > main، وMATCH_1_DATA_PANEL_OPEN=<absent>، وMATCH_1_DIRECT_BODY_CHILD=false. كما أن script العارض عند السطر 26، وbody.page-lesson عند 28، وmain عند 29، وlesson-viewer-controls عند 36، وإغلاق main عند 589 وإغلاق body عند 590. السمة data-panel-open تُكتب في assets/js/lesson-viewer.js بالسطر 990 وتُزال بالسطر 992، وإدراج stage وnotice كأشقاء تحت الأب نفسه مقيس عند السطرين 1504 و1511.

أدلة الفصل الهندسي مصنفة Confirmed من القراءة المحلية المسلّمة: lesson-viewer-controls عنصر fixed بطبقة z-index: 30، واللوحة تبلغ 50vh/50dvh على الهاتف و60vh/60dvh عند 800px فما فوق، وmain يحجز 120px أسفل الهاتف و140px على الشاشات الأوسع، وكتلة الطباعة القائمة تخفي أدوات الدرس. واعتماد محدد الشقيق العام قرار صريح مع انحراف معلن: شرط الابن المباشر لـbody غير مستوفى حرفيًا، لكن عقد التنفيذ يشترط أبًا مشتركًا وترتيب جذر المكوّن بعد أدوات التحكم داخل main. لا يُدّعى استيفاء الصياغة الحرفية، وF1 ملزم عند سقوط شروط الإدراج أو فحص الكتلة الحاوية.

البصمات المحمية قبل القرار بقيت مطابقة للسجل: assets/css/parmaga.css عند 181ee8f72a65a973272267bf0f645c46b1e1a0b8a9a1fc8919c96244a0d6b2f3، وassets/js/lesson-viewer.js عند 01422204dcd5876e5e37c5082b75a8da7efa752820fd2107a2a009a483b0003a، وindex.html عند 891381a3fe885bf771336ebb0ab9ceb81f93a752f3c7d93801c5a5220bfb09a8، و404.html عند 3857c3f4cb84ad1886f229e18a14326528809b42d36c7cbce89ec77562452799، وصفحة الدرس عند ff25acd74aa5d440f02d94af299c980bb0b2594666bc850a9e0cc388b2338044. لم تُعدَّل هذه الملفات.

قياس ملفات القرار بعد توفيق قالب ADR-0019 وتجهيز README وقبل هذا الإلحاق: ADR-0019 مئتان وثلاثة وثلاثون سطرًا بنهايات LF وصفر CR وبصمة 8bbb616d95771b5a2f082007545dde9e0222004a17af524856554307d433a464. وREADME.md مئتان وأربعة أسطر بنهايات CRLF تامة وبصمة a5123ab2e4adc4bac1bd3a15dee3e10e84c93c376ef3b433488e46e16876f11a، وفرق فهرسته ثلاث إضافات وحذف واحد: تغيير زاوية ADR-0018 إلى تفريعة، وإضافة ADR-0019 في الشجرة، وإضافة وصف واحد بعد ADR-0018.

تاريخ القبول المسجّل لهذه الحزمة هو 2026-09-10. حُذف التاريخ من سطر Status لتوفيق متن القرار مع صيغة الجار المباشر ADR-0018، وبقي التاريخ محفوظًا في هذا الدفتر بدلًا من حقل غير متسق داخل القرار.

عرف مفردة الحالة مختلط في المستودع: التاريخ مستخدم في ADR-0009 وADR-0010 وADR-0012 وADR-0013 وADR-0014، وAccepted بنقطة مستخدمة في ADR-0015، وAccepted مجردة مستخدمة في ADR-0001 حتى ADR-0008 وفي ADR-0018. رُجّحت صيغة الجار المباشر والأحدث، وأُعيد حساب بصمة ADR-0019 بعد حذف التاريخ وحقلي Related وSupersedes ونقل مضمونهما إلى Context.

المصادر الخارجية في القرار Reported لا Confirmed: Chrome Developers بشأن تغيّر معايير قابلية التثبيت، وWebKit بشأن سلوك الإضافة إلى الشاشة الرئيسية. وتبقى Unknown بلا ترقية: نتيجة G1 دون Service Worker، وسلوك minimal-ui بعد التثبيت على iOS، ودقة heuristic كشف Safari، ودعم dialog/showModal في baseline المستهدف، وتأثير containing block على fixed داخل main، والتداخل الفعلي على الأجهزة. ولم تُنفَّذ G1 ولم يُبنَ أي مكوّن تثبيت.

دفتر التسليم
المرحلة الحالية: قرار ADR-0019 — نطاق Install Promotion UI وحدودها
الحالة: Awaiting Approval
HEAD: d011f68e0d3d74360d5fc2d1e2f25f1993cad044 | الفرع: docs/adr-0019-install-promotion-ui | الشجرة: dirty — ثلاثة ملفات توثيقية
الملفات المعدلة/المضافة: ADR-0019 وREADME.md وARCHITECT_EVIDENCE_LEDGER.md
الأدلة الجديدة: سجل مرحلة قرار ADR-0019 المُلحق في نهاية §10
القرارات المعتمدة حرفيًا: ADR-0019 كما كُتب، بلا تنفيذ منتج
الأسئلة المفتوحة: G1 وبنود Unknown المسجلة في ADR-0019
الانحرافات: شرط direct body child غير مستوفى؛ قاعدة الشقيق معتمدة بعقد أب مشترك وF1 ملزم
المرحلة التالية الوحيدة: مراجعة حزمة القرار وفتح PR توثيقي
شرط بدء المرحلة التالية: نجاح التحقق البعدي وموافقة المالك
الخطوة التالية الوحيدة: مراجعة الفرق الكامل ثم staging للتحقق

قيد إبطال — 2026-09-13: بلوك «دفتر التسليم» أعلاه يصف مرحلة قرار ADR-0019 بحالة `Awaiting Approval` عند HEAD d011f68e0d3d74360d5fc2d1e2f25f1993cad044 على الفرع docs/adr-0019-install-promotion-ui بشجرة dirty. كان صحيحًا في تاريخه، وهو الآن `Superseded`: نُفذت حزمة القرار في 3e00ec67dcc01731c24447f69274195519d87abf ودُمجت في 60a37480515235ad4dac8693466ef4a70be1b4a6 عبر PR #34 بmerge commit حقيقي بأبوين d011f68e0d3d74360d5fc2d1e2f25f1993cad044 و3e00ec67dcc01731c24447f69274195519d87abf، وشجرة الدمج مطابقة لشجرة التنفيذ. لا يُحذف النص التاريخي، ويُقرأ البلوك التالي وحده بوصفه عقد التسليم النشط.

دفتر التسليم
المرحلة الحالية: مصالحة إغلاق قرار ADR-0019 بعد دمج PR #34
الحالة: Closed — مصالحة توثيقية فقط؛ لم يبدأ تنفيذ واجهة المنتج
HEAD: 60a37480515235ad4dac8693466ef4a70be1b4a6 | الفرع: main | الشجرة قبل المصالحة: clean بما فيها غير المتتبّع والمتجاهَل
الملفات المعدلة/المضافة: docs/ai/ARCHITECT_EVIDENCE_LEDGER.md وحده
الأدلة الجديدة: لا صفوف §8 مضافة؛ أدلة Git المحلية مقيدة في §2 وفي قيد الإبطال أعلاه
القرارات المعتمدة حرفيًا: لا جديد في §3؛ ADR-0019 كما دُمج بلا تعديل
الأسئلة المفتوحة: G1 تبقى Unknown؛ وبنود التحقق المتصفحي والأجهزة في ADR-0019 لم تُغلق بهذه المصالحة
الانحرافات: شرط direct body child غير مستوفى كما هو موثق في ADR-0019؛ وعقد التسليم السابق بقي بائدًا بعد الدمج حتى هذه المصالحة
المرحلة التالية الوحيدة: قياس G1 في Chrome على بيئة النشر الحالية دون Service Worker
شرط بدء المرحلة التالية: إذن مالك صريح وإجراء قراءة فقط يسجل وصول beforeinstallprompt أو عدمه بمخرج ملصق
الخطوة التالية الوحيدة: انتظار قرار المالك بشأن الإذن بقياس G1

نتيجة G1 مقيسة Confirmed بمخرج ملصق: Chrome يطلق beforeinstallprompt فعلًا على بيئة النشر الحية دون Service Worker. ثلاث جولات مستقلة كلها positive، وG1_OBSERVED_RUNS=3 وG1_POSITIVE_RUNS=3 وG1_NEGATIVE_RUNS=0 وG1_INCONCLUSIVE_RUNS=0 وG1_RESULT=POSITIVE. البيئة Chrome/153.0.8010.37 على Windows، headful، وprofile مؤقت بكر لكل جولة، والقيادة عبر CDP من Windows Node بلا dependency جديدة وبلا كتابة أي ملف. والهدف https://parmaga.com/ وهو Confirmed من CNAME ومن canonical في index.html:60 ومن og:url في :68، ويتسق مع manifest.webmanifest بـid وstart_url وscope تساوي الجذر. وشرط دون Service Worker قيس ولم يفترض: SERVICE_WORKER_REGISTRATIONS=0 وSERVICE_WORKER_CONTROLLER=no في الجولات الثلاث. والمستمع ثُبّت عند document-start قبل التنقل عبر Page.addScriptToEvaluateOnNewDocument وأُثبت بـINJECTION_CONFIRMED=yes، وDOC_READY_STATE=complete وMANIFEST_LINK_PRESENT=yes وFINAL_URL=https://parmaga.com/ في الجولات الثلاث. وزمن الوصول من loadEventFired 719 و947 و478 مللي ثانية ضمن نافذة رصد 15000 وسقف صلب 45000. ولم يُستدعَ preventDefault ولا prompt، ولم يُعدَّل DOM، ولم يُسجَّل Service Worker ولم يُلغَ تسجيله، ولم تُستخدم Cache API، ولم يُثبَّت تطبيق ولم يُزَل، ولم يُعدَّل أي ملف في المستودع أثناء القياس، ولم يُستشهد بـtools/browser_baseline.py. وأثر تشغيلي معلن: ثلاثة profiles مؤقتة تحت TEMP على Windows أُنشئت وحُذفت، وثلاث نوافذ Chrome فُتحت وأُغلقت آليًا، ومنفذ تنقيح على loopback اختير تلقائيًا بصفر فلم يمسّ جلسة المالك القائمة. ومعيار Chromium في ADR-0019 D5 عبر، والفرع السلبي في §12 لم يُفعَّل، فلا مبرر لأي عمل على Service Worker، وحدود ADR-0018 §11 تبقى كاملة. ومتن ADR-0019 لا يُمسّ بهذا السجل، وأي تعديل للسطرين 183 و217 قرار مستقل بPR منفصل. وما يبقى Unknown ولا يُفترض: سلوك Chrome على أندرويد، ووصول الحدث على مسارات الدروس، وسائر متصفحات Chromium، وصحة مسار preventDefault ثم الخزن ثم prompt، وثبات النتيجة عبر إصدارات Chrome اللاحقة؛ والنتيجة مقيَّدة بـChrome 153.0.8010.37 وبتاريخ قياسها.

قيد إبطال — 2026-09-13: بلوك «دفتر التسليم» الأخير أعلاه يصف مرحلة مصالحة إغلاق ADR-0019 بعد دمج PR #34 عند HEAD 60a37480515235ad4dac8693466ef4a70be1b4a6، ويحدد المرحلة التالية الوحيدة بقياس G1 والخطوة التالية الوحيدة بانتظار قرار المالك بشأن الإذن به. كان صحيحًا في تاريخه، وهو الآن Superseded من وجهين مقيسين: دُمج PR #35 بmerge commit 70813c7e304e7f4346166a9491ee47d72ca65253 بأبوين 60a37480515235ad4dac8693466ef4a70be1b4a6 وeaec63fc044ce75da01971dce685ad8f5105afe7 فصار HEAD غيره؛ ونُفِّذ قياس G1 بإذن مالك صريح وأُثبتت نتيجته POSITIVE بمخرج ملصق مقيَّد في السجل أعلاه. لا يُحذف النص التاريخي، ويُقرأ البلوك التالي وحده بوصفه عقد التسليم النشط.

دفتر التسليم
المرحلة الحالية: تسجيل نتيجة G1 المقيسة — وصول beforeinstallprompt دون Service Worker
الحالة: Closed — G1 عبرت بنتيجة POSITIVE؛ ولم يبدأ تنفيذ واجهة ترويج التثبيت
HEAD: 70813c7e304e7f4346166a9491ee47d72ca65253 | الفرع: main | الشجرة قبل التسجيل: clean بما فيها غير المتتبّع والمتجاهَل
الملفات المعدلة/المضافة: docs/ai/ARCHITECT_EVIDENCE_LEDGER.md وحده
الأدلة الجديدة: سجل نتيجة G1 بمخرج ملصق، وقيد إبطال عقد التسليم السابق؛ ولا صفوف §8 مضافة
القرارات المعتمدة حرفيًا: لا جديد؛ ADR-0019 كما دُمج بلا تعديل، وD5 عبر بالقياس لا بتعديل متنه
الأسئلة المفتوحة: سلوك Chrome على أندرويد، ووصول الحدث على مسارات الدروس، وسائر متصفحات Chromium، وصحة مسار preventDefault ثم الخزن ثم prompt، وثبات النتيجة عبر الإصدارات؛ وبنود التحقق المتصفحي والأجهزة في ADR-0019 لم تُغلق بهذا السجل ولم يفتحها
الانحرافات: شرط direct body child غير مستوفى كما هو موثق في ADR-0019؛ وADR-0019:183 و:217 يسجلان G1 كـUnknown وقد تجاوزهما القياس، ويبقى تصحيح المتن قرارًا مستقلًا
المرحلة التالية الوحيدة: قرار مالك بشأن تنفيذ Install Promotion UI بـbaseline وPR مستقلين
شرط بدء المرحلة التالية: إذن مالك صريح وbaseline جديد وPR منفصل وفق حدود ADR-0019 وADR-0018 §11
الخطوة التالية الوحيدة: انتظار قرار المالك بشأن فتح PR توثيقي لهذا السجل ثم بشأن مرحلة التنفيذ

### سجل تنفيذ Install Promotion UI — 2026-09-14

نُفِّذت مرحلة Install Promotion UI وفق ADR-0019 على baseline 60746e2d067931c340b792259c73128e99c31cb5، بقرار المالك الحرفي: «أعتمد بدء تنفيذ Install Promotion UI وفق ADR‑0019 على baseline 60746e2d067931c340b792259c73128e99c31cb5، في فرع وPR مستقلين، وضمن النطاق والقيود المذكورة، مع تحديث دفتر الأدلة في الحزمة نفسها.» الفرع feat/install-promotion-ui، والشجرة قبل التنفيذ clean بما فيها غير المتتبع بمخرج git status --porcelain=v1 --untracked-files=all فارغ، وHEAD قبل الكتابة وبعدها هو الـbaseline نفسه إذ لم يُنشأ commit ولم يُنفَّذ staging ولا push ولا PR. الملفات الجديدة اثنان: assets/js/pwa-install.js وtests/test_install_promotion_contract.py، ونمط نهاية أسطرهما CRLF باختيار موثق بدليل مقيس لا بترجيح: git ls-files --eol يعطي i/crlf w/crlf لنظير كل منهما (assets/js/lesson-viewer.js وtests/test_lesson_ui_contract.py وtests/test_verify_lesson.py)، و.gitattributes لا يحوي إلا *.svg -text فلا قاعدة text عامة تتدخل، ولم يُمسّ .gitattributes. والملفات المعدلة خمسة: index.html و404.html وصفحة الدرس courses/programming-ai-baccalaureate-2/term-1/chapter-01/lesson-01/index.html بسطر <script src="/assets/js/pwa-install.js" defer></script> واحد لكل صفحة وفق D1، وassets/css/parmaga.css بقسم مكوّن معزول واحد بين علامتي BEGIN pwa-install وEND pwa-install مُدرَج قبل ترويسة Layer 5 — Print مباشرة وفق D3، وهذا السجل في docs/ai/ARCHITECT_EVIDENCE_LEDGER.md بالإلحاق وحده بلا تعديل أي سجل قائم. وانحراف معلن عن صياغة الخطة: index.html و404.html لم يكن فيهما أي سطر <script> قبل التنفيذ (grep -n '<script' أعطى مطابقة واحدة في الشجرة كلها هي سطر 26 في صفحة الدرس)، فكان العمل إدراج سطر جديد قبل </head> مرآةً لموضع سطر العارض لا تعديل سطر قائم، وجوهر D1 مستوفى: سطر <script defer> واحد لكل صفحة من الثلاث. وانحراف معلن ثانٍ: ADR-0019 لا يسمّي معرّف الجذر ولا الفئات ولا مفتاح الجلسة، فاعتُمدت السابقة --pg-install- المنصوص عليها في §6 أساسًا للتسمية: pg-install-root وفئات pg-install* ومفتاح sessionStorage واحد اسمه pg-install-dismissed. وانحراف معلن ثالث: القسم خالٍ من animation وtransition كليًا، فلم تُعرَّف خاصية المدة التي أجازها §6 ولم تُكتب كتلة prefers-reduced-motion، لأن إلغاء الحركة المطلوب في §7 متحقق بغيابها أصلًا. والملفات المحمية لم تُمسّ وبصماتها بعد التنفيذ مطابقة لما قبله: manifest.webmanifest bc2cb4f45f39e848fc215ef6e7f0d450aede55f9e9b4454c94e96e41d35e915c، وassets/js/lesson-viewer.js 01422204dcd5876e5e37c5082b75a8da7efa752820fd2107a2a009a483b0003a، وdocs/decisions/ADR-0019-install-promotion-ui.md 8bbb616d95771b5a2f082007545dde9e0222004a17af524856554307d433a464؛ وكتلة الطباعة المجمدة باقية 98 سطرًا ببصمة SHA-1 f8bf32aa9b06dd8d72704d6abab9a37a987a14c3 محسوبة بعد الكتابة لا قبلها. وملخص التطبيق: الحالة الافتراضية صامتة بلا أي عنصر في DOM، والجذر يُبنى hidden ثم لا يظهر إلا في prompt-ready بعد وصول beforeinstallprompt فعليًا أو في ios-manual ضمن نطاق §4؛ وpreventDefault في مسار الحدث وحده، ومرجع الحدث في ذاكرة السكربت ويُمسح قبل استدعاء prompt()؛ وprompt() لا يُستدعى إلا من مستمع click واحد على زر الترويج؛ وdismissed يفعّل suppression لبقية الجلسة براية sessionStorage واحدة بقراءة وكتابة محميتين باستثناء؛ وaccepted يخفي الواجهة ولا يُعامل بديلًا عن appinstalled الذي ينفذ الإخفاء والتنظيف وإزالة المستمعات؛ وفشل prompt أو رفض userChoice أو تعذّر sessionStorage كلها فشل ناعم بصفر console وبلا إعادة ظهور تلقائية؛ وكشف وضع التطبيق يطابق standalone أو minimal-ui أو fullscreen أو navigator.standalone بفحص تأكيدي على browser ومستمعات change؛ وكشف Safari heuristic من platform وmaxTouchPoints ووجود navigator.standalone بلا userAgent ولا أثر له على الحكم بوصول الحدث؛ ومسار iOS يصمت عند غياب HTMLDialogElement أو showModal؛ والنافذة <dialog> أصلية بـaria-modal وaria-labelledby وقائمة ol دلالية ورمز SVG مضمّن aria-hidden وإغلاق بـcancel وبزر «إغلاق» وبالنقر خارج اللوحة عبر wrapper مع اختبار حدود اللوحة، وإعادة التركيز إلى زر التثبيت عند close، وقفل تمرير بclass على html مع حفظ الموضع واستعادته دون position:fixed على body؛ وصفحة الدرس تُفحَص فيها F1 وقت التشغيل على سلسلة الحاويات قبل الإدراج ثم يُدرَج الجذر شقيقًا بعد .lesson-viewer-controls تحت main نفسه بتحقق compareDocumentPosition وبإزالة الجذر وإسقاط العرض عند أي فشل، والرئيسية و404 يُدرَج فيهما آخر body، ولا تكرار للجذر عند إعادة التنفيذ؛ وإخفاء المكوّن عند فتح لوحة العارض عقد CSS أخوي عام وحده وJavaScript لا يقرأ data-panel-open ولا يكتبه؛ وصفر Service Worker وصفر Cache API وصفر localStorage وصفر IndexedDB وصفر cookies وصفر طلب شبكة وصفر dependency وصفر innerHTML وصفر inline handler وصفر MutationObserver وصفر polling وصفر تعديل على lesson-viewer.js. والاختبارات لم تُنفَّذ في هذه الحزمة ونتائجها غير مسجَّلة هنا عن قصد: مشغّلها المقرر unittest حصرًا بأمر PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_*.py'، وتُلحق نتائجها الفعلية ومخرجات git diff --check وtools/verify_lesson.py في سجل ثانٍ append-only بعد تشغيلها بيد المالك، ولا يُدّعى منها شيء قبل ذلك. ويبقى Unknown ولا يُفترض: كل بنود التحقق المتصفحي والأجهزة في ADR-0019 §11.9، ودعم <dialog> وshowModal() في المتصفحات المستهدفة، وfalse positives وfalse negatives في heuristic كشف Safari، وسلوك ما بعد التثبيت على iOS مع minimal-ui، وسلوك Chrome على أندرويد، ووصول الحدث على مسارات الدروس؛ وG1 الموجبة المقيسة على الجذر تعني وصول beforeinstallprompt وحده ولا تعني تلقائيًا صحة مسار prompt() ولا userChoice ولا appinstalled فهي ثلاثتها NOT VERIFIED هنا. والتراجع الكامل يبقى ميكانيكيًا وفق §14: حذف assets/js/pwa-install.js، وحذف ما بين BEGIN pwa-install وEND pwa-install في assets/css/parmaga.css، وحذف ثلاثة أسطر <script>، وحذف tests/test_install_promotion_contract.py.

### سجل مصالحة ADR-0020 — 2026-09-16

نُفِّذت مصالحة نصية واختبارية لـADR-0020 بقرار المالك الحرفي: «اعتمد الخطة واكتب برومبت المهندس التنفيذي»، ولا تغيير منتج فيها إطلاقًا. والـbaseline المقيس قبل التنفيذ: الفرع feat/install-promotion-ui، وHEAD 60746e2d067931c340b792259c73128e99c31cb5 مطابقًا لـmain ولـorigin/main بمخرج git rev-parse للثلاثة، وgit log --oneline -3 يعطي 60746e2 Merge pull request #36. والشجرة dirty بتغييرات Install Promotion UI وحدها بمخرج git status --short --untracked-files=all: خمسة ملفات معدَّلة هي 404.html وassets/css/parmaga.css وصفحة الدرس courses/programming-ai-baccalaureate-2/term-1/chapter-01/lesson-01/index.html وdocs/ai/ARCHITECT_EVIDENCE_LEDGER.md وindex.html، وثلاثة ملفات نطاق غير متتبَّعة هي assets/js/pwa-install.js وdocs/decisions/ADR-0020-smart-install-banner-and-hero-cta.md وtests/test_install_promotion_contract.py، وأربعة ملفات .pyc غير متتبَّعة في tests/__pycache__ وtools/__pycache__ لم تُحذف ولم يُنشأ .gitignore لغياب إذن مالك. وgit diff --stat يعطي 5 files changed, 241 insertions(+) منها 234 في assets/css/parmaga.css، وgit diff --cached --stat فارغ وgit stash list فارغ، فصفر staging وصفر commit. وHEAD بعد هذه الحزمة هو الـbaseline نفسه ولا يتغير حتى يُنفَّذ commit، ولم يُنفَّذ commit ولا push ولا PR. والملفات المصونة لم تُمسّ ببايت، وبصماتها المقيسة قبل التنفيذ بـsha256sum هي: index.html 00fec0e034568eb4173af47d99e0d9aa813d5f1e431fb1967f4f705b469de8d1، و404.html 44778735a67d9b08b3e2e016b0e81044a5e7145ac9c664ec2fb59a85fb4319e8، وصفحة الدرس 7bd2afe45f54bbfa493f8bba20c5eca46495448b7e9386d5a76bd1e28296e92f، وassets/css/parmaga.css 1faad95d924135bac720e47f17472827cac1cf6b8f3575c6e601e96dba31e0e2، وassets/js/pwa-install.js 86e8ee90dcfa4b40cdb7e3beae1146a3269dd3f08c9d5aecb9f9c046f5cc339f، وdocs/decisions/ADR-0019-install-promotion-ui.md 8bbb616d95771b5a2f082007545dde9e0222004a17af524856554307d433a464، و.gitattributes 3536d4e1764291a9d0f880e9f657f0b0c3771153f1e39f72ad6e40f8f26207a6. ونمط الأسطر CRLF كامل قبل التنفيذ بعدّ البايتات: ADR-0020 393/393، وtests/test_install_promotion_contract.py 561/561، وهذا الدفتر 1215/1215. وجوهر المصالحة أن ADR-0020 كان يصف عقدًا عدديًا مخالفًا للتنفيذ المقيس، فصُحِّح النص لا الكود: صيغة العرض الضيق في assets/css/parmaga.css:962 هي calc(var(--pg-touch-target) * 2 + var(--pg-space-7)) وناتجها 112px، وصيغة 800px وما فوق في :1128 هي calc(var(--pg-touch-target) + var(--pg-space-7)) وناتجها 68px، بالرمزين --pg-space-7: 24px في :41 و--pg-touch-target: 44px في :73؛ بينما كانت E4 تنص على touch-target + space-7 ضيقًا وtouch-target + space-2 عند 800px، أي 68px و54px. وانحرافات ADR المعلنة صارت أربعة بعد أن كانت اثنين: جذر pg-install-root بدل حرف E2؛ و112px بصفّين بدل سقف 72px؛ و68px عند 800px بدل صيغة 54px؛ والإخفاء الافتراضي بـdisplay: none مع حصر الإظهار والحجز في @media screen بدل إنشاء @media print داخل القسم المعزول. وأُسقط من E4 ومن E14 ادعاء بقاء الارتفاع دون 72px، وسُجِّل نقض السقف عمدًا مع نصّ صريح بأن 112px لا يُدّعى تحقيقه لإرشاد «جزء صغير من الشاشة». وانحراف سادس اكتشفه المنفّذ ولم يكن مُعدَّدًا في برومبت المرحلة: E4 كانت تصف قيمة الحجز بأنها calc(var(--pg-install-bar-block-size) + env(safe-area-inset-bottom, 0px)) بينما التنفيذ في :964 يضيف var(--pg-space-4) على padding-block-end، وهو مؤكَّد بثلاث assertions قائمة في test_reservation_is_permanent_and_preserves_body_padding، فصُحِّح النص. وأُضيف حارس عددي واحد في tests/test_install_promotion_contract.py داخل TestStyles باسم test_bar_height_formulas_resolve_to_112px_and_68px، يستخرج الرمزين من CSS الفعلي بمطابقة وحدانية لكل منهما، ويثبت 44 و24 و44×2+24=112 و44+24=68، ويثبت وحدانية كل من الصيغتين داخل القسم المعزول، ويثبت ترتيب الصيغة الضيقة ثم @media screen and (min-width: 800px) ثم الصيغة الواسعة، بلا eval وبلا parser عام لـCSS. ولم تُضعَف أي assertion قائمة: البنود التي كانت منفّذة سلفًا لم تُكرَّر، وهي عدّ تعريفات --pg-install-bar-block-size عند اثنين في :469، وربط الحجز بالمتغير نفسه في :467، ونفي @media print من القسم المعزول في :503، وبصمة كتلة الطباعة المجمّدة 98 سطرًا بـSHA-1 f8bf32aa9b06dd8d72704d6abab9a37a987a14c3 في :510-519. وأُعيد توجيه تثبيت حالة القرار: كان test_adr_0020_is_accepted_and_complete يؤكد '## Status\r\nAccepted' وينفي سطر Proposed المجرد، فصار test_adr_0020_status_and_completeness يؤكد الحالة الانتقالية بمساواة نصية دقيقة وينفي سطر Accepted صراحةً، والاسم محايد بين المرحلتين فلا يحتاج إعادة تسمية عند الإغلاق. والاختبارات قبل المصالحة نُفِّذت بيد المالك وأعطت Ran 191 tests OK بأمر PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests، وقائمة git status بعد التشغيل مطابقة لما قبله فلا مخلفات bytecode جديدة؛ ونتائج ما بعد المصالحة غير مسجَّلة هنا عن قصد وتُلحق في سجل الإغلاق بمخرجها الفعلي. وبوابة E13 لم تُنفَّذ: لا قياس CLS ولا LCP ولا INP قبل/بعد، ومسار قياس INP لم يُحسم بعد، ولذلك حالة ADR-0020 صارت Proposed — Owner-approved reconciliation; pending E13 verification ولا تُعدّ مقبولة نهائيًا، ولا يُكتب Confirmed على أي من المقاييس الثلاثة. ويبقى Unknown ولا يُفترض: كل بنود التحقق المتصفحي والأجهزة في ADR-0019 §11.9 وE13، وأثر التنفيذ الفعلي على CLS وLCP وINP، وسلوك احتساب الزمن المرئي عبر تعليق التبويب وتجميد الصفحة، وصحة مسار prompt ثم userChoice ثم appinstalled. وملاحظة مؤجَّلة لم تُنفَّذ: ملفات .pyc الأربعة وغياب .gitignore يبقيان قرار مالك. والتراجع عن هذه الحزمة وحدها ميكانيكي: عكس خمس كتل نصية في ADR-0020، وعكس كتلتين في tests/test_install_promotion_contract.py، وحذف هذا السجل من الدفتر، ولا شيء غير ذلك إذ لم يُمسّ كود المنتج.

دفتر التسليم
المرحلة الحالية: مصالحة ADR-0020 وحراسة هندسته العددية قبل الاعتماد النهائي
الحالة: BLOCKED — المصالحة وإصلاحها مطبَّقان نصيًا، وبوابة E13 لم تُقَس فلا اعتماد نهائي لـADR-0020؛ وحالة Open السابقة كانت انحرافًا عن حالات §10 و§21 وقد صُحِّحت
HEAD: 60746e2d067931c340b792259c73128e99c31cb5 | الفرع: feat/install-promotion-ui | الشجرة: dirty بتغييرات Install Promotion UI وحدها، بلا staging ولا commit
الملفات المعدلة: docs/decisions/ADR-0020-smart-install-banner-and-hero-cta.md وtests/test_install_promotion_contract.py وdocs/ai/ARCHITECT_EVIDENCE_LEDGER.md؛ وصفر تغيير في كود المنتج ببصمات sha256 مسجَّلة
الأدلة الجديدة: صيغتا الارتفاع المقيستان من CSS وناتجهما 112px و68px، وحارس عددي يمنع الانزياح، وبصمات الملفات المصونة، وعدّ CRLF للملفات غير المتتبَّعة
القرارات المعتمدة حرفيًا: الحفاظ على 112px و68px ومسار screen-only بلا تعديل منتج؛ ومصالحة النص لا الكود؛ واعتماد Chrome DevTools Performance → Live metrics مسارًا وحيدًا لقياس CLS وLCP وINP بلا dependency ولا أداة مكتوبة في المستودع، بقيوده الخمسة عشر ومنها baseline من worktree عند origin/main والمنفذ نفسه بالتتابع، وثلاث جولات لكل صفحة لكل نسخة بقيم خام معلنة والوسيط للمقارنة، وLocal metrics بتعطيل CrUX، ومنع استبدال INP بـLighthouse أو TBT أو FID، ومنع القياس على تفاعل غير مشترك مثل زر التثبيت، ورفع Blocker عند غياب تفاعل مشترك غير انتقالي قابل للتكرار
الأسئلة المفتوحة: أرقام E13 قبل/بعد للصفحات الثلاث، ومسار قياس INP المسموح، وبنود المتصفحات والأجهزة غير المقيسة
الانحرافات: انحراف سادس مُصحَّح لم يكن مُعدَّدًا في البرومبت، هو غياب var(--pg-space-4) من وصف الحجز في E4؛ وإعادة توجيه اختبار حالة ADR لأنه كان يثبّت Accepted
المرحلة التالية الوحيدة: غير محددة حتى إغلاق المرحلة الحالية؛ وبوابة E13 استكمال لهذه المرحلة لا مرحلة لاحقة، وقد كان وصفها مرحلةً تاليةً انحرافًا صُحِّح هنا
شرط بدء المرحلة التالية: نجاح E13 وإغلاق ADR-0020 بحالة Accepted بأرقام مقيسة ملصقة
الخطوة التالية الوحيدة: تقديم E13 Measurement Readiness Report بجرد التفاعلات المشتركة في الصفحات الثلاث وviewport وطريقة إعادة الحالة بين الجولات وطريقة تسجيل Local CLS وLCP وINP، ولا يبدأ أي رقم قبل إقراره ولا إن تعذّرت مقارنة INP بعدالة

### سجل تمييز CTA ومصالحة قابلية تطبيق E13 — 2026-09-16

قرار المالك الحرفي: «اعتمد الخطة المعدلة واكتب برومبت المهندس التنفيذي الجديد.»
وكتلة التسليم التي تسبق هذا السجل مباشرة لم تُعدَّل بحرف، وتُنسَخ بالموضع لا
بالتحرير التزامًا بقاعدة الإلحاق فقط.

والـbaseline المقيس قبل هذه الحزمة: الفرع feat/install-promotion-ui، وHEAD
60746e2d067931c340b792259c73128e99c31cb5 مطابقًا لـmain ولـorigin/main بمخرج
git rev-parse للثلاثة. والشجرة dirty بتغييرات Install Promotion UI وحدها:
git diff --stat قبل هذه الحزمة يعطي 5 files changed, 258 insertions(+) موزَّعة
234 في assets/css/parmaga.css وسطر سكربت واحد في كلٍّ من index.html و404.html
وصفحة الدرس و21 في هذا الدفتر، وgit diff --cached --stat فارغ وgit stash list
فارغ وgit diff --check نظيف، فصفر staging وصفر commit وصفر push وصفر PR.
وبصمة assets/css/parmaga.css قبل التعديل
1faad95d924135bac720e47f17472827cac1cf6b8f3575c6e601e96dba31e0e2. وأربعة ملفات
.pyc غير متتبَّعة لم تُحذف ولم يُنشأ .gitignore لغياب إذن مالك.

وتغيير CSS محدود في قاعدتين داخل القسم المعزول ولا ثالثة: أُضيفت إلى
.pg-install-cta ثلاث خصائص لونية بالتوكنات وحدها هي border-color وbackground
بـvar(--pg-blue-500) وcolor بـvar(--pg-paper)؛ وأُنشئت .pg-install-cta:hover عند
السطر 1062 بحدّ var(--pg-navy-900) وخلفية var(--pg-blue-500) ونص var(--pg-paper)
وتسطير بـtext-underline-offset من var(--pg-space-1). وسند قاعدة hover تقني لا
تجميلي: .button:hover وزنها النوعي 0,2,0 فلا يغلبها override بوزن 0,1,0 مهما
تأخر، فلولا القاعدة لعاد CTA إلى Navy عند المرور. وقاعدة .button:active المقيسة
في الأسطر 194–201 لا تضبط background إطلاقًا، وهو مثبَّت بحارس اختبار جديد،
فخلفية CTA تبقى زرقاء في active سواء تزامن مع hover أو لم يتزامن، ولم يُنشأ لها
override. ولم تُنشأ قاعدة .pg-install-cta:focus-visible، فالقاعدة العامة
element-based ثنائية الطبقة في الأسطر 213–215 باقية. ولم تُمسّ .button العامة
ولا HTML ولا JavaScript ولا كتلة الطباعة المجمّدة، وصفر transition وصفر transform
وصفر animation فعلية في الملف كله بمخرج grep، وما ظهر منها في الأسطر 94 و193
و921 تعليقات وفي 897–898 داخل prefers-reduced-motion.

والتباين مُعاد حسابه محليًا من قيمتي :root الفعليتين --pg-paper: #FDFBF2 في
السطر 15 و--pg-blue-500: #2E6DA4 في السطر 20، بصيغة WCAG 2.x على sRGB، وأعطى
paper=0.962878 وblue=0.141985 وratio=5.275831، أي 5.2758:1 فوق عتبة 4.5:1
(Confirmed). ولم يُنسخ الرقم من تقرير سابق.

ومصالحة E10 نصية: كانت تعطف CTA على زر إجراء الشريط في --pg-wood-700، وهو وصف
صحيح لـ.pg-install-button وحده بدليل الحد والخلفية في الأسطر 1062–1065 قبل
التعديل، فبقي وصف زر الشريط كما هو وصُحِّح عطف CTA وحده. ومصالحة E13 استبدلت
عقدًا غير قابل للتنفيذ بمصفوفة صريحة: CLS وLCP مطلوبان قبل/بعد على الصفحات
الثلاث، وINP مطلوب على صفحة الدرس وحدها بعيّنة <summary> الأصلية، وN/A مبرَّرة
على index.html و404.html.

وسند N/A جردٌ مقيس لا منقول: grep -c -o -E على
'<(button|details|summary|select|input|textarea)\b' يعطي صفرًا في index.html
و404.html في شجرة العمل وفي git show origin/main للملفين معًا، وgrep على
href="#" يعطي صفر مطابقة فيهما. وصفحة الدرس تعطي 22 عنصر <summary> في النسختين
بترتيب عناصر متطابق، وفرقها الوحيد عن origin/main سطر
<script src="/assets/js/pwa-install.js" defer> واحد بمخرج git diff. وN/A قرار
انطباق لا نجاح أداء، ولا تُقرأ Pass ولا Unknown، ولا تُعدّ إعفاءً دائمًا.

وملاحظة نطاق مسجَّلة: صفحة الدرس مستثناة سلوكيًا من الترويج بدليل
test_lesson_page_is_excluded، لكنها تحمّل ملف pwa-install.js المؤجَّل في
التنفيذ، فقياس LCP وINP عليها يقارن كلفة تحميل سكربت مؤجَّل وأثر CSS، لا أثر
شريط ترويج، ولا يُقرأ رقمها على غير ذلك.

وأُضيفت ثلاثة حراس اختبار ولم تُضعَف أي assertion قائمة: حارس ألوان CTA وhover
بلا raw hex وبلا حركة وبنفي .pg-install-cta:focus-visible؛ وحارس ثبات عقد
.button العام بما فيه أن .button:active لا تضبط background؛ وحارس نصّي لـADR
يثبت 5.2758:1 وبقاء واتساب Navy ويثبت وجود خليتي N/A بالصيغة المعتمدة مرتين
بالضبط وينفي بقاء جملة فرض INP على الصفحات الثلاث. وحارس حالة القرار
test_adr_0020_status_and_completeness لم يُمسّ، فالحالة تبقى انتقالية.

والتحقق بعد التطبيق مقيس لا مُدَّعى: الاختبارات بأمر
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_*.py'
تعطي Ran 195 tests in 1.875s وOK، بزيادة ثلاثة اختبارات عن 192 السابقة. والأسطر
بعد التعديل مع CRLF كامل: assets/css/parmaga.css 1266/1266، وADR-0020 467/467،
وtests/test_install_promotion_contract.py 650/650، وهذا الدفتر 1232/1232 قبل
إلحاق هذا السجل. والملفات المصونة لم تتغير ببايت بعد التعديل:
index.html 00fec0e034568eb4173af47d99e0d9aa813d5f1e431fb1967f4f705b469de8d1،
و404.html 44778735a67d9b08b3e2e016b0e81044a5e7145ac9c664ec2fb59a85fb4319e8،
وassets/js/pwa-install.js
86e8ee90dcfa4b40cdb7e3beae1146a3269dd3f08c9d5aecb9f9c046f5cc339f، وصفحة الدرس
7bd2afe45f54bbfa493f8bba20c5eca46495448b7e9386d5a76bd1e28296e92f. وgit
diff --check صامت، وgit diff --cached --stat فارغ، وgit status غير متغير عن
الـbaseline في عدد الملفات وأنواعها فلا مخلفات bytecode جديدة. وبصمات الملفات
الأربعة المعدَّلة لا تُثبَّت هنا لأنها ستتغير مرة أخرى في حزمة الإغلاق،
وتُسجَّل هناك بقيمها النهائية.

وبوابة E13 لم تُنفَّذ في هذه الحزمة: لا CLS ولا LCP ولا INP مقيسة قبل/بعد، ولا
يُكتب Confirmed على أي منها، ولا تُستبدل بـTBT ولا FID ولا Lighthouse ولا CrUX.
وADR-0020 يبقى Proposed — Owner-approved reconciliation; pending E13 verification
ولا يُعاد إلى Accepted إلا بأرقام مقيسة ملصقة. والتراجع عن هذه الحزمة وحدها
ميكانيكي: عكس كتلتين في assets/css/parmaga.css، وكتلتين في
docs/decisions/ADR-0020-smart-install-banner-and-hero-cta.md، وكتلتين في
tests/test_install_promotion_contract.py، وحذف هذا السجل، ولا شيء غير ذلك إذ لم
يُمسّ كود المنتج.

### مصالحة ما بعد دمج Install Promotion UI — PR #37 — 2026-09-16

هذا السجل يصالح حالةً تجاوزها التنفيذ: السجل السابق مباشرةً كُتب قبل الالتزام
وينصّ على صفر staging وصفر commit وصفر دمج، وكتلة التسليم التي تسبقه تنصّ على
BLOCKED؛ وكلاهما كان صحيحًا لحظة كتابته. ولا يُعدَّل أيٌّ منهما بحرف، والمصالحة
بالإلحاق وحده.

وسبب التجاوز قرار مالك حرفي لاحق: «محتاجين نقفل الخطوة دى وندمج الفرع بتايتل
ووصف بدون استخدام gh». وهذا القرار ينسخ صراحةً حظر برومبت المرحلة على staging
وcommit وpush وPR، ويُسجَّل انحرافًا معلنًا بإذن مالك لا اجتهادًا تنفيذيًا. وقد
سبقه تصحيح مالك لافتراض تنفيذي خاطئ: كان المنفّذ قد رفع احتمال ألا يظهر CTA بلا
Service Worker، فأبلغ المالك أن الزر ظاهر فعلًا وأن التعديلات صحيحة، ويؤيده جرد
assets/js/pwa-install.js إذ مسار iOS في السطور 130–135 و310 يبني الواجهة من
heuristic منصة لا من beforeinstallprompt، والسطر 425 يُظهر CTA خارج مسار الحدث
وحده. وهذه ملاحظة مالك مباشرة Reported لا قياسًا مخبريًا Confirmed.

والالتزام تم بثمانية مسارات صريحة لا بـgit add -A ولا بنقطة، فبقيت ملفات .pyc
الأربعة غير متتبَّعة كما كانت ولم يُنشأ .gitignore. وgit diff --cached --stat
أعطى 8 files changed, 2180 insertions(+) وصفر حذف، موزَّعة: assets/js/pwa-install.js
702 سطرًا جديدًا، وtests/test_install_promotion_contract.py 650، وADR-0020 467،
وassets/css/parmaga.css 248، وهذا الدفتر 110، وسطر سكربت مؤجَّل واحد في كلٍّ من
index.html و404.html وصفحة الدرس. وgit diff --cached --check صامت، وgit ls-files
--eol أعطى i/crlf وw/crlf لكل من assets/css/parmaga.css وassets/js/pwa-install.js
وADR-0020 وtests/test_install_promotion_contract.py وindex.html، فعرف CRLF محفوظ
في الـindex وفي الشجرة معًا.

وcommit التنفيذ 8820138 برسالة feat(pwa): install promotion UI with distinct blue
hero CTA على صيغة type(scope): subject المعتمدة في المستودع، وجسمها ينصّ صراحةً
على أن ADR-0020 يبقى Proposed وأن بوابة E13 لم تُنفَّذ. ودُفع الفرع بـgit push -u
origin feat/install-promotion-ui إلى git@github.com:amr-abd-elsalam/parmaga.git.
وفُتح PR #37 ودُمج من واجهة GitHub بلا استعمال gh، حفاظًا على عرف المستودع
القائم على merge commit وعلى تشغيل Gate A وBrowser baseline على الـPR. وmerge
commit هو 572245e727755542009ab419f193f588a3b7e11a، وصار رأس main وorigin/main
بعد git pull --ff-only، ومخرج git log --oneline -3 يعطي 572245e Merge pull
request #37 ثم 8820138 ثم 60746e2. والـbaseline السابق 60746e2 صار الأب الأول
لـmerge commit.

والتحقق بعد الدمج على main: الاختبارات بأمر PYTHONDONTWRITEBYTECODE=1 python3 -m
unittest discover -s tests -p 'test_*.py' تعطي Ran 195 tests in 1.875s وOK؛
وgit status --short --untracked-files=all يعطي ملفات .pyc الأربعة وحدها فصفر
مخلفات جديدة وصفر تغيير غير ملتزم. ونتيجة Gate A ونتيجة Browser baseline على
PR #37 لم تُقرأ محليًا ولا تُسجَّل هنا؛ وتبقى Unknown حتى تُقيَّد من واجهة
Actions بأرقام run فعلية، على أن Gate A إشارة تحقق لا حماية دمج إلزامية وفق
README.

وبوابة E13 تبقى مفتوحة بعد الدمج ولا يغلقها الدمج: لا CLS ولا LCP ولا INP مقيسة
قبل/بعد على أي صفحة، ولا تُستبدل بـTBT ولا FID ولا Lighthouse ولا CrUX، ولا
يُكتب Confirmed على أي منها. وADR-0020 يبقى
Proposed — Owner-approved reconciliation; pending E13 verification، ولا يُعاد إلى
Accepted إلا بأرقام مقيسة ملصقة في هذا الدفتر. والفحص البصري المنهجي على العروض
320 و360×640 و799 و800 و1280×800 لحالات normal وhover وactive وfocus-visible
والطباعة لم يُنفَّذ بعد، والمسجَّل هو ملاحظة المالك المباشرة وحدها.

والتراجع عن الدمج نفسه لم يعد soft reset لأن الفرع مدفوع ومدموج: المسار الوحيد
النظيف هو git revert -m 1 572245e727755542009ab419f193f588a3b7e11a، ويعيد
الصفحات الثلاث وCSS وJS وADR-0020 والاختبار إلى حالة 60746e2 دفعة واحدة.

دفتر التسليم
المرحلة الحالية: استكمال ADR-0020 بتمييز CTA وإصلاح قابلية تطبيق E13
الحالة: BLOCKED — الكود مدموج في main بأمر مالك، وبوابة E13 غير مقيسة فلا اعتماد نهائي لـADR-0020
HEAD: 572245e727755542009ab419f193f588a3b7e11a | الفرع: main = origin/main | الشجرة: نظيفة عدا أربعة ملفات .pyc غير متتبَّعة
الملفات المعدلة: ثمانية مسارات في PR #37 بـ2180 إدراجًا وصفر حذف
الأدلة الجديدة: merge 572245e وcommit 8820138؛ Ran 195 tests OK بعد الدمج؛ CRLF مؤكَّد بـgit ls-files --eol؛ التباين المُعاد حسابه محليًا 5.275831
القرارات المعتمدة حرفيًا: الدمج بلا gh بعنوان ووصف؛ CTA أزرق وواتساب Navy؛ CLS/LCP للصفحات الثلاث وINP لصفحة الدرس وN/A مبرَّرة للرئيسية و404؛ وبقاء ADR-0020 Proposed لغياب الأرقام
الأسئلة المفتوحة: أرقام E13 قبل/بعد؛ الفحص البصري المنهجي؛ نتائج Gate A وBrowser baseline على PR #37
الانحرافات: نسخ حظر staging وcommit وpush وPR بأمر مالك — معلن ومسجَّل؛ وإغفال المنفّذ قراءة README والبروتوكولات في مستهل المرحلة — مُقَرٌّ به ومُصحَّح قبل أي أمر كتابة
المرحلة التالية الوحيدة: بوابة E13 استكمالًا لهذه المرحلة لا مرحلة لاحقة
شرط بدء المرحلة التالية: إقرار المالك ببدء القياس وتثبيت البيئة
الخطوة التالية الوحيدة: تنفيذ E13 على baseline من worktree عند 60746e2 مقابل 572245e، أو تسجيل تأجيلها بقرار مالك

---

### تأجيل بوابة E13 بقرار مالك، وقيد أدلة CI، وتنظيف الفروع — 2026-09-16

قرار المالك الحرفي: «خلينا نأجل قياسة الـ E13 ونقفل الفرع المفتوح وننظف الفروع
البعيدة والقريبة». وهذا القرار يؤجّل البوابة ولا يغلقها ولا يستبدلها: تبقى CLS
وLCP وINP غير مقيسة قبل/بعد على الصفحات الثلاث، ويبقى تصنيفها `Unknown`، ولا
تُستبدل بـTBT ولا FID ولا Lighthouse ولا CrUX. وADR-0020 يبقى `Proposed`، ولا
يُرقّى إلى `Accepted` إلا بأرقام مقيسة ملصقة في هذا الدفتر. والفحص البصري المنهجي
على العروض 320 و360×640 و799 و800 و1280×800 لم يُنفَّذ، ويبقى مؤجَّلًا معها.

وبهذا التأجيل تُغلق مرحلة «استكمال ADR-0020» إجرائيًا لا قياسيًا، فلا تبقى مرحلة
نشطة، ويصير فتح المرحلة التالية ممكنًا بإذن مالك مستقل وفق §6 بلا مرحلتين نشطتين.

ودُمجت مصالحة ما بعد PR #37 في PR #38: التنفيذ 3f3fa3f ودُمج في
ec7e7e80b7464fe52f5de17c74ea6206f2aa879e، بملف واحد لا ثانيَ له هو هذا الدفتر
بإحصاء 70 إضافة وصفر حذف، وحُدِّث main محليًا بـgit pull --ff-only فكان
Fast-forward من 572245e إلى ec7e7e8. وgit ls-files --eol يعطي i/crlf وw/crlf
للدفتر فعرف CRLF محفوظ، والمجموعة الكاملة تعطي Ran 195 tests OK، و
git status --untracked-files=all يعطي ملفات .pyc الأربعة وحدها.

وانحراف إجرائي مُقَرٌّ به: حزمة التحقق قبل الدمج نُفِّذت **بعد** الدمج لا قبله،
فمخرج git log origin/main..branch وgit diff --stat جاء فاضيًا لأن الفرع كان
مدموجًا وقت التشغيل. فأدلة «صفر production code» على الـPR قبل الدمج غير ملتقطة،
وتستند بعد الأمر الواقع إلى إحصاء ملف واحد في مخرج fast-forward. ويُسجَّل كذلك
أن أمر الفحص المستخدم كان git diff --check بلا cr-at-eol خلافًا للعرف المعتمد
في §2، فنتيجته لا تصلح معيار قبول ولا تُقيَّد دليلًا.

وقيد أدلة CI مقروءًا من واجهة Actions لا محليًا:
على merge commit 572245e — فحص `Gate A - Lesson verification` بحالة `success`
في run 35142062648 وjob 104948741761 من 19:41:25Z إلى 19:41:30Z؛ و`build` و
`deploy` و`report-build-status` بحالة `success` في run 35142061558، وdeployment
6489007238 على بيئة `github-pages`.
وعلى merge commit ec7e7e8 — `Gate A - Lesson verification` بحالة `success` في
run 35147516613 وjob 104967235757 من 20:36:03Z إلى 20:36:10Z؛ و`build` و`deploy`
و`report-build-status` بحالة `success` في run 35147515828، وdeployment 6489930554.
فبند «نتيجة Gate A لم تُقرأ» في السجل السابق يصير `Confirmed` بأرقامه، ولا
يُعدَّل نص السجل السابق بحرف.

وتنظيف الفروع تم بعد تأكيد الدمج بـgit branch --merged origin/main: حُذف
feat/install-promotion-ui (كان 8820138) وdocs/reconcile-adr-0020-post-merge
(كان 3f3fa3f) بعيدًا بـgit push origin --delete ومحليًا بـgit branch -d لا -D،
ثم git fetch --prune وgit remote prune origin، فصار git branch -a يعطي main
وremotes/origin/main وحدهما.

ويبقى `Unknown` صريحًا: لا يوجد فحص باسم `Browser baseline` ضمن أربعة فحوص
572245e ولا ضمن أربعة فحوص ec7e7e8، فسؤاله ينتقل إلى رأس الـPR عند 8820138 ولم
يُقرأ؛ وannotations_count يساوي 1 على كلٍّ من `Gate A` و`build` في التشغيلين ولم
يُقرأ نصّهما، فلا يُكتب «نظيف بلا تنبيهات»؛ وصفُّ §7 لهذه المرحلة غير موجود
والجدول يقف عند 7.4، وهي متابعة مفتوحة تُصالَح بقرار مالك.

وكشفٌ مقيس أثناء هذا التسليم يُقيَّد ولا يُطوى: سطر حالة ADR-0020 محروس حرفيًا
باختبار عقدي هو tests/test_install_promotion_contract.py عند السطر 622، الذي
يؤكد وجود السلسلة `## Status\r\nProposed — Owner-approved reconciliation; pending
E13 verification\r\n` بنهايات CRLF ضمنها. فمحاولة أولى لتعديل السطر أسقطت
الاختبار (194 نجاحًا وفشل واحد)، وأُعيد الملف إلى أصله بـgit checkout --، فصار
نطاق هذا التسليم ملفًا واحدًا هو هذا الدفتر. والنتيجة الحوكمية: سطر حالة ADR-0020
ليس نصًّا وثائقيًا حرًّا بل عقد مقفل، ولا يُعدَّل إلا بقرار مالك يشمل تعديل
الاختبار معه في المرحلة نفسها. والتأجيل لا يوجب تعديله أصلًا، إذ يبقى القرار
`pending E13 verification` صحيحًا حرفيًا بعد التأجيل كما كان قبله.

دفتر التسليم
المرحلة الحالية: لا مرحلة نشطة — أُغلقت «استكمال ADR-0020» إجرائيًا بتأجيل E13
الحالة: Awaiting Approval — فتح مرحلة قرار طبقة الكتابة بقلم البورد
HEAD: ec7e7e8 قبل هذا التسليم | الفرع: main = origin/main | الشجرة: نظيفة عدا أربعة ملفات .pyc غير متتبَّعة
الملفات المعدلة/المضافة: هذا الدفتر وحده — ملف واحد لا ثانيَ له، وصفر production code وصفر تعديل اختبار
الأدلة الجديدة: أرقام run لـGate A وPages على 572245e وec7e7e8؛ ودمج PR #38؛ وحذف الفرعين
القرارات المعتمدة حرفيًا: تأجيل E13 بلا إغلاق ولا استبدال؛ وبقاء ADR-0020 Proposed
الأسئلة المفتوحة: §9 كما هي؛ ويضاف: Browser baseline على 8820138، ونصّ التنبيهين
الانحرافات: تشغيل حزمة ما قبل الدمج بعده؛ واستخدام diff --check بلا cr-at-eol؛ وغياب صف §7؛ ومحاولة تعديل سطر حالة ADR-0020 المحروس باختبار ثم التراجع عنها
المرحلة التالية الوحيدة: قرار معماري لطبقة الكتابة بقلم البورد فوق صفحة الدرس
شرط بدء المرحلة التالية: إذن مالك صريح، وتقرير بحثي قراءة-فقط قبل أي ADR
الخطوة التالية الوحيدة: تسليم برومبت الباحث المعماري وانتظار تقريره

### سجل تنفيذ طبقة بورد الدرس وفق ADR-0021 — 2026-09-17

نُفِّذ ADR-0021 محليًا على الفرع `feat/lesson-board-overlay` من baseline هو `6e93a03c7b73096b1be633a8f198dc648d462f19`، وهو merge القرار نفسه إلى `main`. انحصرت البصمة الإنتاجية في ملف جديد هو `assets/js/lesson-board.js`، وقسم CSS معزول بين `BEGIN lesson-board` و`END lesson-board` داخل `assets/css/parmaga.css`، وسطر تحميل مؤجل واحد في صفحة الدرس المرشحة. وأضيف عقد مستقل هو `tests/test_lesson_board_contract.py`. لم يُعدَّل `assets/js/lesson-viewer.js`، ولم تُقرأ أو تُكتب `data-panel-open`، ولم تُمس كتلة الطباعة المجمدة، ولم يُضف `z-index` أو dependency أو build step أو تخزين دائم.

التنفيذ يستخدم Canvas ونموذج strokes وأوامر جلسة في الذاكرة، ويدعم الإصبع والقلم والماوس عبر Pointer Events، مع pointer capture وcoalesced events عند توفرها، وضغط قلم صالح أو fallback من سرعة الحركة، ورفض best-effort لراحة الكف واللمسات الإضافية، ورسم تزايدي مجمّع في إطار العرض. ويدعم الرسم والممحاة والتراجع والإعادة ومسح الكل القابل للتراجع، وإعادة الرسم بعد تغيير الحجم أو الاتجاه، والحفاظ على المحتوى خلال الإخفاء والإظهار، وانتهاء الجلسة عند إعادة التحميل. وسقف backing store هو `8,294,400` بكسل.

نتائج ما قبل الالتزام المسلَّمة من WSL: عقد البورد `36/36 OK`، والمجموعة الكاملة `231/231 OK`، و`python3 tools/verify_lesson.py .` أعاد `RESULT: PASS (0 errors)`. حجم `lesson-board.js` هو `18793` بايتًا دون حد `24576`، وبصمته SHA-256 هي `060291c0b4e7002698603bb9ed97da5ae1f03e379f1aca00badf1cb6422fc413`. وبصمة `lesson-viewer.js` بقيت `01422204dcd5876e5e37c5082b75a8da7efa752820fd2107a2a009a483b0003a`. وبقيت كتلة الطباعة 98 سطرًا ببصمة SHA-1 هي `f8bf32aa9b06dd8d72704d6abab9a37a987a14c3`. وحُفظ CRLF كاملًا في الملفات المأذونة، ونجح فحص الفراغات السابق للالتزام باستخدام `core.whitespace=cr-at-eol`.

صدر قبول بصري نصي من المالك بعد جعل زر البورد في الطرف المنطقي المقابل لأدوات الصفحات والكتابة، وضغط رأس الحوار لزيادة مساحة الرسم، وإزالة مؤشر الصليبة. يصنَّف ذلك `Reported — owner textual visual acceptance` لعدم تسليم لقطة أو قياس متصفحي محفوظ. ويبقى `Unknown`: اختبار الكتابة الطويلة بإصبع فعلي وراحة كف فعلية على البورد المستهدفة، ومعايرة مساحة التلامس، وسلوك الضغط الخاص بالعتاد، وCLS وLCP وINP. ولا تغلق هذه الحزمة E13 ولا تغيّر ADR-0020 من Proposed.

دفتر التسليم
المرحلة الحالية: تنفيذ ADR-0021 — طبقة بورد الدرس العائمة
الحالة: Awaiting Approval — التنفيذ مكتمل محليًا وبوابات ما قبل الالتزام ناجحة
HEAD: 6e93a03 قبل التزام التنفيذ | الفرع: feat/lesson-board-overlay | الشجرة: dirty بالتغييرات الخمسة المأذونة ومجلدي __pycache__ غير المتتبعين
الملفات المعدلة/المضافة: lesson-board.js وparmaga.css وصفحة الدرس وtest_lesson_board_contract.py وهذا الدفتر — خمسة لا سادس لها
الأدلة الجديدة: سجل تنفيذ ADR-0021 أعلاه؛ 36 عقدًا و231 اختبارًا وverify PASS وحجم JavaScript وبصمات الحماية
القرارات المعتمدة حرفيًا: ADR-0021 Accepted؛ وتأجيل E13 وبقاء ADR-0020 Proposed
الأسئلة المفتوحة: اختبار الإصبع وراحة الكف والضغط والاتجاه على العتاد المستهدف؛ وCLS وLCP وINP
الانحرافات: لا يوجد انحراف معروف عن ADR-0021؛ التحسينان البصريان وغياب مؤشر الصليبة داخل البصمة المعتمدة
المرحلة التالية الوحيدة: مراجعة PR تنفيذ ADR-0021 والتحقق على البورد الفعلية
شرط بدء المرحلة التالية: قبول المالك للفرق ونجاح CI؛ ولا يدَّعى قبول العتاد قبل اختباره
الخطوة التالية الوحيدة: التزام الملفات الخمسة ودفع الفرع وفتح PR دون دمج

---

### مراجعة كود مستقلة ومصالحة توثيقية — 2026-09-18

أُجريت مراجعة كود مستقلة على baseline واحد ثابت هو main عند 2df52515b3d2da38fb26fca282b2b464c5259c5e، بشجرة عمل نظيفة، وبتحقق بصمات في كل جلسة على ثماني بصمات: lesson-board.js وlesson-viewer.js وpwa-install.js وparmaga.css وverify_lesson.py وbrowser_baseline.py وملفَّي الـworkflow. المراجعة قراءة وقياس فقط: لم يُعدَّل أي ملف منتج، ولم يُنفَّذ أي git add أو commit أو push، ولم يُنشأ أي ملف جديد داخل المستودع. ونطاق التعديل المأذون به من المالك ملفان لا ثالث لهما: README.md وهذا الدفتر.

قيد تصحيح — 2026-09-18 على ذيل §2: سطرا Current approved phase وCurrent phase status المقيَّدان بعد قيد 2026-09-13 يصفان baseline قرار ADR-0019 عند 60a3748 عبر PR #34، ولا يمثلان الحالة الراهنة. يبقيان سجلًا تاريخيًا، وتُقرأ هذه الفقرة بوصفها الحالة الأحدث: الـbaseline الراهن main عند 2df5251، وهو merge commit لـPR #42 من الفرع fix/lesson-board-input-pipeline، وcommit التنفيذ فيه 00655c8 بعنوان feat(lesson): implement ADR-0022 transparent ink board، وملفاته الأربعة parmaga.css وlesson-board.js وADR-0022 وtest_lesson_board_contract.py متطابقة بين 00655c8 وorigin/main. والفرعان feat/lesson-board-overlay وfix/lesson-board-input-pipeline محذوفان محليًا وبعيدًا. Confirmed locally.

قيد تصحيح — 2026-09-18 على §7: جدول حالة المراحل يقف عند المرحلة 7.4، ولا صف فيه للمراحل التي أنتجت ADR-0019 وADR-0020 وADR-0021 وADR-0022. هذا إغفال تسجيل لا خطأ نصي؛ لا يُحذف شيء من الجدول، وتُقرأ هذه الفقرة مع قيد §2 أعلاه بوصفها الحالة التشغيلية الراهنة.

قيد تصحيح — 2026-09-18 على سجل تنفيذ ADR-0021 المؤرَّخ 2026-09-17: قيمه صحيحة في تاريخها وقد تجاوزها التنفيذ، ولا تُحذف. الأحدث منها عند 2df5251: المجموعة الكاملة 256 اختبارًا بنتيجة OK لا 231، وبصمة lesson-board.js هي 660adb963a7c1c2ec7e072bca55b58f266e45c3bda86f95face7f242976dade4 لا 060291c0…، وحالة Awaiting Approval على فرع feat/lesson-board-overlay انقضت بدمج PR #42. وبصمة lesson-viewer.js باقية على 01422204… دون تغيير، وهو ما أعاد إثباته checkpoint هذه المراجعة. وكذلك بلوك «دفتر التسليم» الأخير في §10 الذي يصف المرحلة 7.4 يبقى سجلًا تاريخيًا ولم يعد العقد النشط.

إغلاق ملاحظة مؤجَّلة — 2026-09-18: بند Deferred Observations الخاص بالفرع المحلي phase-2-verification-gate-a صار متقادمًا؛ مخرج git branch -a عند 2df5251 هو main وremotes/origin/main فقط. الحالة Resolved by execution. Confirmed locally.

حالة Gate A — Owner-reported في 2026-09-18: أكّد المالك أن فحص Gate A مسجَّل اليوم Required Status Check على main، وهو متسق مع ruleset 21795074 المقيَّدة في §7 صف المرحلة 4. لم يُقَس من داخل الشجرة ولا يجوز ترقيته إلى Confirmed. ويبقى قيد الحدود ساريًا: الـworkflow بصلاحية contents: read لا يملك منع دمج ولا نشر، فالحجب مصدره قاعدة حماية الفرع وحدها، وGitHub Pages يخدم main مباشرة فالتشغيل على مسار push يقع بعد النشر. وقد صُحِّح نص README الذي كان يصف Gate A بأنها إشارة تحقق غير إلزامية.

نتائج المراجعة — عيوب مؤكدة بمسار كود، لم يُصلَح منها شيء ولا يُصلح إلا بنطاق مستقل وإذن مالك صريح:

- F1 — assets/js/lesson-board.js — خلط activeMode وstrokeMode: الضربة تثبّت هويتها عند البداية بينما مسارا الحركة والإنهاء يقرآن activeMode المتغيّر، وأزرار الأدوات تستدعي setMode بلا حارس أثناء pointer نشط. مخالفة مباشرة لـADR-0022 D9. ولا اختبار يغطي تغيير الوضع أثناء pointer نشط.
- F2 — onPointerUp ينادي acceptSample قبل أي حارس هوية، وفحص pointerId يقع داخل finishStroke بعدها، فمؤشر ثانٍ يستطيع إدخال نقطة في الضربة النشطة.
- F3 — تجاوز MAX_STROKES عبر Clear: clearAll يسجّل أمرًا بلا فحص limitReached، فيستمر نمو undoStack بعد 500 أمر.
- R-S8 — tools/verify_lesson.py:515 و552-561 — عيب أمني متوسط دفاعًا في العمق: محلّل XML يحترم إعلان الترميز بينما الماسح الأمني يفرض utf-8 باستبدال صامت، فالجهتان تريان مستندين مختلفين، وSVG بترميز UTF-16 يحمل script قد يمر بـPASS محليًا وفي Gate A معًا. العيب قائم في الكود ونظري على المحتوى الحالي: الأصول الـ22 مقيسة utf-8 بصفر BOM وصفر UTF-16.
- BW1 — .github/workflows/browser-baseline.yml:28-29 — خطوة checkout بلا persist-credentials: false خلافًا لنظيرتها في verify-lessons.yml:33، انحراف داخلي لا سياسة موحّدة، يتفاعل مع B2.
- B1 — tools/browser_baseline.py — أدلة مؤقتة من mkdtemp لا تُنظَّف؛ الأثر محلي فقط لأن runner الـCI عابر.
- B2 — الأداة تخدم جذر المستودع كاملًا ومنه .git مفهرسًا على 127.0.0.1، والـworkflow يمرّر «.» فالسلوك فعّال في CI أيضًا.
- ملاحظات أدنى مسجَّلة ولا تُنفَّذ: R-S5 وR-S6 وB3-B5 وW2 وW3 وBW2-BW5 وP1 وV1-V3 وH1 وH2 وH4 وC1-C4.

ادّعاءات كانت قائمة في README وصُحّحت في هذه المصالحة: عدد ملفات JavaScript ومواضع تحميلها، وشجرة الملفات بستة عشر مسارًا ناقصًا، وقائمة ADRs، وعدّ الاختبارات ونطاق أمر تشغيلها، ووصف تحميل صور الدرس، وإدراج sitemap.xml ضمن ما ليس موجودًا وهو موجود ومتتبَّع، ووصف حالة Gate A، وتاريخ بدء الدراسة. وأُضيف إلى README وصفٌ لطبقة البورد ولواجهة ترويج التثبيت، ونفيٌ صريح لوجود Service Worker أو عمل دون اتصال، وجردٌ دقيق للأداتين والـworkflowين مع حدود أداة القياس.

أدلة إيجابية مقيسة صالحة للاستشهاد بها كما هي:

- سلسلة العهدة مدعومة: لكل صفحة من الـ22 الملف موجود، وsha256 يطابق المعلن، وطول البايتات يطابق المعلن، وفكّ utf-8 ينجح — 22/22 في كل فحص، واللقطة 6bd7b72303be65404915c85ef8e2239b6e0a7e4c حيّة في manifest الدرس. وهذا يدعم شقّ §4 «محليًا: manifest ≡ العهدة». وقيده: التكافؤ على مستوى البايتات لا يشهد لصدق أعلام security، وفرض PAGE_FIELDS بنيوي لا دلالي فلا مقارنة بين width وheight وviewBox المعلنة ومحتوى الـSVG الفعلي.
- صفر اعتمادية خارجية على مستوى CSS بقياس مباشر لا باستنتاج: @import صفر، و@font-face صفر، وurl( صفر على كامل parmaga.css، والخط stack نظام. وصفحات الموقع الثلاث بلا مورد خارجي عدا روابط التنقّل.
- الأمر المحلي وأمر CI متطابقان حرفيًا: verify-lessons.yml:42 يطابق ما يوثّقه README حرفًا بحرف بما فيه العلم -v، ولا منطق تحقق مكرر داخل YAML.
- سلسلة أبعاد متسقة عبر ثلاث طبقات: viewBox في المانيفست، وwidth وheight في الوسم، وaspect-ratio في CSS للمسرح وحده. وحجز أبعاد صور الدرس مصدره سمات الوسم لا CSS.
- لون واحد مصدرًا للحقيقة عبر CSS وmeta وwebmanifest.
- دعم RTL منطقي بالكامل: صفر إزاحة أفقية فيزيائية في ورقة الأنماط.

بنود Unknown صريحة لم تُقَس ولا يجوز ترقيتها: قياس CLS وLCP وINP؛ والطباعة الفعلية على محرك حقيقي وهل تخرج 22 ورقة بالضبط؛ وتدقيق تباين WCAG فعلي للوحة، علمًا بأن ورقة الأنماط نفسها توثّق توكنين تحت العتبة بقيود استعمال؛ وتغطية اختبارات R-S8؛ وسلوك رفض راحة الكف على العتاد المستهدف؛ ومطابقة بصمات الإجراءات المثبَّتة لوسومها.

نطاق هذه المصالحة: الوصف وحده. الملفان المتغيّران README.md وهذا الدفتر، وصفر تعديل في HTML وCSS وJavaScript وSVG وmanifest وtools وtests و.github وdocs/decisions وPROJECT_VISION.md والبروتوكولين. ولم يُحذف نص تاريخي: ما بطل قُيِّد إبطاله أعلاه وبقي مقروءًا في موضعه.

دفتر التسليم
المرحلة الحالية: مصالحة توثيقية بعد مراجعة كود مستقلة عند 2df5251
الحالة: Completed — النصان معتمدان من المالك ومطبَّقان على الملفين
HEAD baseline: 2df52515b3d2da38fb26fca282b2b464c5259c5e | الفرع: main | الشجرة قبل التعديل: clean عدا tests/__pycache__ وtools/__pycache__ غير المتتبعين
الملفات المعدَّلة: README.md وهذا الدفتر — اثنان لا ثالث لهما
الأدلة الجديدة: checkpoint مطابق على ثماني بصمات؛ 86 ملفًا متتبعًا؛ 256 اختبارًا OK وverify PASS؛ العيوب المؤكدة أعلاه؛ الأدلة الإيجابية أعلاه
القرارات المعتمدة حرفيًا: لا قرار جديد، ولا ADR يُصدر لمرحلة توثيقية
الأسئلة المفتوحة: بنود Unknown أعلاه
الانحرافات: لا انحراف عن نطاق المصالحة، ولم يُفتح أي نطاق إصلاح
المرحلة التالية الوحيدة: لا شيء مفتوح — أي إصلاح لعيب مؤكد يحتاج نطاقًا مستقلًا وإذن مالك صريحًا
شرط بدء المرحلة التالية: baseline جديد ونطاق صريح من المالك
الخطوة التالية الوحيدة: فتح PR من الفرع docs/code-review-reconciliation وإبقاؤه دون دمج إلى أن ينهي النموذج التالي مهمته الموصوفة في الهاند أوف

إغلاق بند Unknown — 2026-09-18: قيست إعلانات outline في assets/css/parmaga.css بأمر grep -nE 'outline[[:space:]]*:' على الملف عند بصمة faa01398ddf256b5fb5c0bcf8d324d66bc21d79935adf57029d6263ffe45869b. المخرَج ثلاثة أسطر لا رابع لها: 216 و544 و879، وقيمتها جميعًا outline: var(--pg-focus-width) solid var(--pg-navy-700)، أي حلقة تركيز مرئية. ولم يظهر outline: none ولا outline: 0، فلا ملاحظة وصولية من هذا النوع ولا إصلاح. Confirmed locally.

وحدود هذا القياس مقيَّدة معه: النفي محصور بنمط الأمر، أي ما كُتب outline متبوعًا بنقطتين، فلا يشمل إلغاء حلقة التركيز بطريق آخر مثل all: unset، ولا يشمل outline-offset أو outline-width منفصلين. ويبقى Unknown: هل تغطي هذه القواعد الثلاث كل العناصر التفاعلية، وهل يفي تباين --pg-navy-700 بوصفه حلقة تركيز بعتبة WCAG، مع ما توثّقه ورقة الأنماط من توكنين تحت العتبة بقيود استعمال.

تدقيق أوصاف ADR في README — 2026-09-18: قورنت أوصاف ADR-0020 وADR-0021 وADR-0022 في README (الأسطر 221 و222 و223) بترويسات ملفاتها في docs/decisions (الأسطر 1-14 من كل ملف). لا مخالفة، فلا تعديل على README. Confirmed locally على المطابق نصًّا: عنوان ADR-0020 «Smart Install Banner وCTA المقدمة — ملحق تنفيذي لـADR-0019»، وعنوان ADR-0021 «طبقة بورد عائمة للكتابة الحرة فوق صفحة الدرس» مع استبعاد الحفظ الدائم والسحابي من نطاقه، وعنوان ADR-0022 «طبقة حبر شفافة متصلة لبورد الدرس» مع جملة بقاء صفحة الدرس ظاهرة بصريًا تحت البورد. وقُيِّد أن عبارات «ببوابتين مستقلتين وظهور محكوم بالجلسة» و«Canvas ونموذج strokes بلا شبكة وبلا build step» و«تنتهي أوامر الجلسة بانتهائها» لا ترد في الأسطر 1-14، فسندها الدفتر والكود المقيس لا الترويسة. وحالات الترويسات مقيسة كما هي: ADR-0020 Proposed — Owner-approved reconciliation; pending E13 verification، وADR-0021 وADR-0022 Accepted — Owner-approved; implementation pending، وهذه الأخيرة متقادمة على واقع تنفيذ ADR-0022 عند 00655c8 المدموج بـPR #42؛ لا تُحرَّر ملفات ADR فهي خارج نطاق التعديل المأذون، وREADME لا يعلن حالة أي ADR فلا ادّعاء خاطئ فيه.

دفتر التسليم — 2026-09-18 (يَنسخ حكم بلوك دفتر التسليم السابق ولا يحذفه)
المرحلة: مصالحة توثيقية بعد مراجعة كود مستقلة، مع تدقيق أوصاف ADR وإغلاق بند outline
الحالة: Completed
merge SHA: bf8c22fa947c25d32084a36baa41a15f64a20a25 — دمج PR #43 من الفرع docs/code-review-reconciliation إلى main. Confirmed locally بأمر git rev-parse origin/main بعد git fetch --prune، وبـfast-forward لـmain المحلي من 2df5251 إلى bf8c22f بفارق ملفين و+97/−11.
commits المدموجة: 30395f2 (README) ثم 11d1636 (الدفتر) ثم a61f264 (الدفتر — إغلاق outline وتدقيق ADR)
حالة CI بعد الدمج على main: تشغيل Verify lessons #91 على bf8c22f، ونتيجته Gate A - Lesson verification — succeeded in 4s. ومعه pages build and deployment #65 في 1m 8s. وقُيِّد أن Browser baseline لم تُشغَّل على main عند bf8c22f؛ آخر تشغيل لها كان #16 على رأس الفرع a61f264 قبل الدمج بنتيجة succeeded in 26s، ومعه Verify lessons #90 بنتيجة succeeded in 7s. مصدر هذه الأرقام صفحات التشغيل العامة على GitHub بروابط أرسلها المالك، لا قياس من داخل الشجرة؛ والسجلات نفسها تتطلب تسجيل دخول فلم تُقرأ، فتبقى دلالات شيفرات الخروج وما فعله الـjob داخليًا Unknown. ويبقى قيد الحدود ساريًا: Gate A محجوبة القوة بقاعدة حماية الفرع لا بالـworkflow، وتشغيلها على مسار push يقع بعد النشر.
الملفات المعدَّلة عبر المرحلة كلها: README.md وهذا الدفتر — اثنان لا ثالث لهما. صفر مساس بكود المنتج والاختبارات وworkflows وADR والأصول، وبصمة README ثابتة على 73e1d1eb92b747b5a1eebea5ce31c6a93112591f8877433a3a0e11afd042e717.
الأدلة المضافة في الجولة الأخيرة: ترويسات ADR-0020 و0021 و0022 مقروءة ومطابِقة لأوصاف README؛ وثلاثة إعلانات outline في parmaga.css كلها حلقة تركيز مرئية بصفر outline: none.
Unknown الباقية دون ترقية: CLS وLCP وINP؛ والطباعة الفعلية وعدد الأوراق؛ وتباين WCAG للوحة وحلقة التركيز؛ وتغطية اختبارات R-S8؛ ورفض راحة الكف على العتاد المستهدف؛ ومطابقة بصمات الإجراءات لوسومها؛ وتغطية إعلانات outline لكل العناصر التفاعلية؛ وسبب عدم تشغيل Browser baseline على دفع main وهل ذلك مقصود في تعريف الـworkflow.
العيوب المؤكدة: قائمة كما هي ولم يُصلَح منها شيء — كل إصلاح يحتاج نطاقًا مستقلًا وإذن مالك صريحًا.
الخطوة التالية الوحيدة: مرحلة Protocol Consistency Reconciliation على فرع جديد من main عند bf8c22f، بنطاق ملفَّي البروتوكول وحدهما.

---

### عقد التسليم النشط — 2026-09-19 (ز) — RBE-9: تصحيح أمر عدّ طول العقد

المرحلة: RBE-9 — إصلاح أمر عدّ طول عقد التسليم المثبَّت في §20 من بروتوكول المعماري. الحالة: Applied, Uncommitted. وهذا العقد يحلّ محل العقد (و)، وما دون هذا العنوان يُقرأ سجلًا منسوخًا ومضمونه النافذ مثبَّت هنا.

baseline: main عند 758a51ee48818aa872e96251a4303191dbee2e4e، رسالته «Merge pull request #49 from amr-abd-elsalam/docs/post-merge-contract»، وهو التزام دمج بأبوين 2ef3ea9 و7ccd82c لا تقديمًا سريعًا — Confirmed locally بـgit rev-list --parents، وهو تصحيح لوصف ورد في تسليم هذه الجلسة.

انحراف HEAD عن 2ef3ea9 المقيَّد في العقد (و) صُنِّف Expected Self-Reference Drift باجتماع شروطه الأربعة مقيسةً: التزام تسجيل واحد 7ccd82c مع التزام الدمج، وتغيير محصور في هذا الدفتر بـ37 إضافة و0 حذف، وتطابق معرّفي البروتوكولين، وإقرار المالك بالمضي صراحةً في هذه الجلسة.

الفرع: docs/count-command-fix منشأ من 758a51e بإذن مالك صريح قبل أول تحرير، Confirmed locally بـgit branch --show-current وgit rev-parse HEAD. وmain لم يُمس، ولم يُنفَّذ fetch ولا push ولا طلب دمج.

الشجرة المتتبَّعة كانت نظيفة عند إنشاء الفرع، وغير المتتبَّع tests/__pycache__/ وtools/__pycache__/ فقط، لم يُحذفا ولم تُقرأ .pyc. ولم يقع إنذار Stale Index False Positive فلم يلزم git update-index --refresh.

التعديل: سطر واحد في docs/ai/AI_ARCHITECT_PROTOCOL.md صار ثلاثة، فالملف 870 ← 872 سطرًا، وgit --no-pager diff --stat يعطي ملفًا واحدًا بثلاث إضافات وحذف واحد، وgit -c core.whitespace=cr-at-eol diff --check بلا مخرَج. Confirmed locally. والأسطر الجديدة CRLF بلا تطبيع ولم تُمس .gitattributes.

معرّف المعماري بعد التعديل وقبل الالتزام — Confirmed locally بـgit hash-object، والمنفّذ لم يتغير، ولا يُسجَّل معرّف حيّ لهذا الدفتر عملًا بالقاعدة:

```text
AI_ARCHITECT_PROTOCOL.md  f362c5cfc270e725a1e6df24633d3a6fef56ae44  (872 سطرًا / 37413 بايتًا)
AI_EXECUTOR_PROTOCOL.md   2a6f325c22ba2f4f7e6f34f0dbfe89b1c044511b  (922 سطرًا / 27816 بايتًا)
```

مضمون RBE-9: أمر العدّ المعتمد صار يقف عند أول عنوان من أي مستوى بعد عنوان العقد، ويخرج بالرمز 2 بلا رقم إن غاب العنوان، ويبقى طرح \r قبل اختبار الفراغ. ونص الأمر المُبطَل محفوظ في موضعه موسومًا أثرًا للتصحيح لا قالبًا للاستعمال. ولم يُوحَّد به أمر القراءة الافتتاحي عمدًا وإن تشابه محدِّدهما، لأن أمر القراءة يطبع ولا يختبر الفراغ، ودخولُ قيود التصحيح في نافذة القراءة مقصود.

القياسات السانِدة، Confirmed locally: الأمر المُبطَل أعطى 62 على عقد طوله 36؛ وأعطى 1 برمز خروج 0 على ملف خالٍ من العنوان بينما أعطى الجديد لا شيء برمز 2؛ والتوقف عند عنوان من المستوى الثالث وحده أعطى 38 مقابل 36 على محاكاة بنية ما بعد نقل العقود المنسوخة تحت حدّ الأرشيف. وبنية الدفتر عند القياس: عنوان العقد (و) عند 11، وآخر سطر غير فارغ عند 46، والعنوان التالي عند 48. والرقمان 60 و34 في العقد (و) صحيحان لوقتهما ومتقادمان ذاتيًا لأن الإدراج صار 37 سطرًا بعد قياسهما عند 35، ولا يُحرَّر العقد (و) والتصحيح مثبَّت هنا.

ثمن مسجَّل: السلسلة last-s+1 لم تعد فريدة في بروتوكول المعماري بعد هذا التعديل — هِتّان عند 794 و795 — فالمرتكز الفريد لأي FIND لاحق هو «RBE-9 — علتان مقيستان».

Unknown متبقٍّ: سطر يبدأ بعلامة عنوان داخل كتلة كود محصورة في عقد يقطع العدّ مبكرًا، ولا وجود لمثله اليوم؛ وحالة CI على 758a51e وعلى هذا الفرع؛ وحالة CI محليًا على أي التزام؛ وحالة المراجع البعيدة. ولم تُشغَّل مجموعة الاختبارات ولا توصف بالنجاح، والنطاق توثيقي بحت.

النطاق: docs/ai/AI_ARCHITECT_PROTOCOL.md وهذا الدفتر بكتابة هذا العقد، لا ثالث لهما. لا كود ولا اختبارات ولا workflows ولا ADR، ولم يُمس نص تحت حدّ الأرشيف ولم يُنقل منه سطر إلى هنا.

العيوب المؤكدة (F1-F3، R-S5، R-S6، R-S8، B1-B5، W1-W3، BW1-BW5، P1، V1-V3، H1-H4، C1-C4) قائمة بلا إصلاح، ولا يُصلَح منها شيء إلا بنطاق مستقل وإذن مالك صريح. وسندها القسم المؤرَّخ «مراجعة كود مستقلة ومصالحة توثيقية — 2026-09-18» في الأرشيف.

الخطوة التالية الواحدة: stage والتزام هذين الملفين على هذا الفرع بإذن مالك صريح جديد.

شروط التوقف: فرع غير docs/count-command-fix قبل الدمج وغير main بعده، أو HEAD يخالف 758a51e بفارق لا تنطبق عليه شروط Expected Self-Reference Drift، أو معرّف كائن يخالف ما أعلاه، أو شجرة غير نظيفة بعد استبعاد Stale Index False Positive، أو تغيير متتبَّع خارج هذين الملفين، أو طلب تعديل نص تحت حدّ الأرشيف، أو تعذر صياغة FIND حرفي فريد، أو مخرَج أمر القراءة لا يحوي عنوان العقد مرة واحدة بالضبط.

### عقد التسليم النشط — 2026-09-19 (و) — إغلاق ما بعد دمج PR #48

المرحلة المغلقة: Reading Boundary & Environment Rule (RBE-1..RBE-8a) بدمج طلب الدمج #48. الحالة: Merged, Committed. وهذا العقد يحلّ محل العقد (هـ) الذي صار كاذبًا في ثلاثة مواضع: baseline عند e686ec5، وفرع عمل لم يعد قائمًا، وحالة Applied, Uncommitted. وما دون هذا العنوان — قيد RBE-8/RBE-8a ثم العقد (هـ) — يُقرأ سجلًا منسوخًا، ومضمونه النافذ مثبَّت هنا.

baseline: main عند 2ef3ea936f8397a0add0f624241ea6fc296bf03e، برسالة «Merge pull request #48 from amr-abd-elsalam/docs/reading-boundary-and-environment». Confirmed locally بـgit rev-parse HEAD وgit branch -vv. والرأس التزام دمج بأبوين هما e686ec5 وf1ea908 لا تقديمًا سريعًا، Confirmed locally بـgit rev-list --parents؛ وفارق e686ec5..2ef3ea9 ثلاثة ملفات و81 إضافة و8 حذوفات. والتزاما المرحلة على الفرع d30d321 ثم f1ea908.

الفروع: main وحده محليًا، مربوطًا بـorigin/main بلا فارق، Confirmed locally بـgit branch -vv. وفرع docs/reading-boundary-and-environment لم يعد موجودًا محليًا. وحالة المراجع البعيدة Reported by owner ولم تُعَد قياسًا في جلسة هذا العقد، فلا fetch.

الشجرة المتتبَّعة نظيفة، وغير المتتبَّع tests/__pycache__/ وtools/__pycache__/ فقط، لم يُحذفا ولم تُقرأ .pyc. ولم يقع إنذار Stale Index False Positive فلم يلزم git update-index --refresh.

معرّفات كائنات البروتوكولين عند 2ef3ea9 — Confirmed locally بـgit rev-parse HEAD:<path>، ومطابقة حرفيًا لما قِيس قبل الدمج بـgit hash-object. ولا يُسجَّل هنا معرّف حيّ لهذا الدفتر عملًا بالقاعدة، لأن كتابة هذا العقد تُبطل كل قيمة تُقاس قبلها:

```text
AI_ARCHITECT_PROTOCOL.md  16cf09c87b28b93029c18ef664e5a1c241400a67  (870 سطرًا / 35779 بايتًا)
AI_EXECUTOR_PROTOCOL.md   2a6f325c22ba2f4f7e6f34f0dbfe89b1c044511b  (922 سطرًا / 27816 بايتًا)
```

وطول هذا الدفتر عند baseline قبل كتابة هذا العقد: 1774 سطرًا و398482 بايتًا، Confirmed locally بـwc -l -c. وحدّ الأرشيف كان عند السطر 214 قبل الإدراج، Confirmed locally بـgrep -n.

ما صار نافذًا بالدمج: أمر قراءة الدفتر الافتتاحي هو awk الواقف عند عنوان أول عقد منسوخ بسقف 120، والسقف سقف أمان لا حدّ قراءة؛ والتحقق واجب على القارئ فيتوقف إن لم يظهر العنوان مرة واحدة بالضبط أو بلغ المخرَج 120 سطرًا. وعنوان «### عقد التسليم النشط» سلسلة حاملة لحدّ القراءة: لا يُغيَّر نصه ولا يُدرج بهذا النص خارج موضعه في المنطقة النشطة. وحدّ عقد التسليم 40 سطرًا منزوعةً عنه صفته الضامنة، مقياسه من سطر العنوان إلى آخر سطر غير فارغ دون احتساب الفاصل الفارغ الذي يليه، وأمر عدّه المعتمد يطرح \r قبل اختبار الفراغ. وقاعدة Stale Index False Positive نافذة في قسم التوقف من §21 من بروتوكول المعماري.

حالة CI: على رأس PR #48 مرّ فحصان هما Browser baseline / CLI harness وVerify lessons / Gate A - Lesson verification، كلاهما بحدث pull_request والثاني Required — Reported by owner من صفحة الـPR. وعلى 2ef3ea9 تعرض صفحة الالتزام أربعة فحوص ناجحة من أربعة — Reported by owner من المتصفح، وأسماؤها وتوزيعها على حدثَي push وpull_request غير مقيسة. ولا شيء من ذلك Confirmed locally.

الاختبارات: لم تُشغَّل مجموعة python3 -m unittest discover -s tests -p 'test_*.py' -q في جلسة الدمج ولا في جلسة هذا العقد، ولا توصف بالنجاح. والنطاق توثيقي بحت لا يمس كودًا ولا اختبارًا ولا workflows ولا ADR.

نطاق هذه المرحلة: هذا الدفتر وحده بكتابة هذا العقد، على فرع docs/post-merge-contract المنشأ من 2ef3ea9 بإذن مالك صريح قبل أول تحرير. لا ملف آخر، ولم يُمس نص تحت حدّ الأرشيف، ولم يُنقل منه سطر إلى هنا.

المرحلة التالية: Awaiting Owner Decision. والمرشحات بأولوية مسنَدة: أولًا نقل العقود المنسوخة حرفيًا إلى ما تحت حدّ الأرشيف دون حذف ولا تلخيص ولا إعادة صياغة، علاجًا لتكرار قائمة العيوب وتضخّم نافذة القراءة؛ ثم العيب B2 بفرع كود مستقل مع تشغيل مجموعة الاختبارات وGate A ولا يُخلط بفرع docs/*؛ ثم PROJECT_VISION.md وهو أخفضها إلحاحًا، وسؤاله المفتوح الوحيد هل يذكر §13 دفترَ الأدلة في ترتيب مصادر الحقيقة.

العيوب المؤكدة (F1-F3، R-S5، R-S6، R-S8، B1-B5، W1-W3، BW1-BW5، P1، V1-V3، H1-H4، C1-C4) قائمة بلا إصلاح، ولا يُصلَح منها شيء إلا بنطاق مستقل وإذن مالك صريح. وسندها القسم المؤرَّخ «مراجعة كود مستقلة ومصالحة توثيقية — 2026-09-18» في الأرشيف.

Unknown متبقٍّ: حالة CI محليًا غير مقيسة على أي التزام. ولم يُفحص البروتوكولان كاملين قط. وحالة المراجع البعيدة غير مقيسة في هذه الجلسة. والسقف 120 رقم ثابت قابل للتقادم، لكنه لا يحمل ضمان القراءة فتقادمه لا يبتر حالة.

عيب مقيَّد كشفه اختبار هذا العقد على نفسه: أمر العدّ المعتمد في §20 من بروتوكول المعماري يحدّ منطقته بظهور عنوان عقد تسليم تالٍ، فإن فصل قيدُ تصحيحٍ بين عقدين امتدّت المنطقة عبره واحتُسبت أسطره. Confirmed locally: أعطى 60 على هذا العقد، بينما أعطى أمرٌ مصحَّح يقف عند أي عنوان من المستوى الثالث الرقمَ 34، ويسنده مستقلًّا git diff --stat بـ35 إضافة و0 حذف، وgrep -n بعنوانين عند السطرين 11 و46. فالحدّ 40 مستوفًى، والأداة كاذبة للمرة الثانية بعلة غير علة \r. وإصلاح §20 خارج نطاق هذا الفرع ويلزمه بند مستقل بإذن مالك، ويُقترح له الاسم RBE-9.

شروط التوقف: فرع غير docs/post-merge-contract قبل الدمج وغير main بعده، أو HEAD يخالف 2ef3ea9 بفارق لا تنطبق عليه شروط Expected Self-Reference Drift، أو معرّف كائن يخالف ما أعلاه، أو شجرة غير نظيفة بعد استبعاد Stale Index False Positive، أو تغيير متتبَّع خارج هذا الدفتر، أو طلب تعديل نص تحت حدّ الأرشيف، أو تعذر صياغة FIND حرفي فريد، أو مخرَج أمر القراءة لا يحوي عنوان العقد مرة واحدة بالضبط.

### قيد تصحيح — 2026-09-19 — RBE-8 وRBE-8a: مقياس عدّ طول العقد وأمر عدّه

الالتزام المغلق قبل هذا القيد: d30d3216e70b67ea2a9a3ffc147215db5752a210 على فرع docs/reading-boundary-and-environment فوق e686ec5، بثلاثة ملفات و54 إضافة و8 حذوفات. ومعرّفات كائناته طابقت ما قِيس قبله بـgit hash-object، ومنها الدفتر 41e362f7d7f27a253af612a5c3e63a8ee58e681a. Confirmed locally.

انحراف HEAD عن e686ec5 المقيَّد في العقد (هـ) صُنِّف Expected Self-Reference Drift باجتماع شروطه الأربعة مقيسةً: git log على المدى أظهر التزام تسجيل واحدًا، وgit diff --stat حصر التغيير في ملفات النطاق الثلاثة، وتطابقت معرّفات الكائنات، وأقرّ المالك المضي صراحةً. وmain باقٍ عند e686ec5 مربوطًا بـorigin/main ولم يُمس.

علة أولى: RBE-4 رفع حدّ العقد إلى 40 سطرًا ولم يعرّف طريقة العدّ، فصار العقد (هـ) يُقرأ 41 سطرًا بعدّ الفاصل الفارغ و40 بإسقاطه. وحدٌّ رقمي بلا مقياس يُخالَف بالتأويل لا بالتجاوز، وهي عين العلة التي أسقطت حدّ الـ25 صامتًا.

علة ثانية كشفها القياس نفسه: أمر العدّ الأول أعطى 41 لأن الملف CRLF فالفاصل «الفارغ» يحوي \r وNF فيه 1 لا صفر، فاحتُسب سطرًا غير فارغ. فالتعريف سليم والأداة كاذبة. Confirmed locally: الأمر الطارح لـ\r أعطى 40، وcat -A أظهر سطر الفاصل بمحتوى ^M$ وحده. وأمر القراءة في RBE-1..RBE-3 لا يمسه هذا لأنه يطبع الأسطر ولا يختبر فراغها.

RBE-8: أُلحقت بقاعدة حدّ العقد في §20 من بروتوكول المعماري جملةُ مقياس صريحة — العدّ من سطر العنوان إلى آخر سطر غير فارغ، ولا يُحسب الفاصل الفارغ الذي يليه. والعقد (هـ) بهذا المقياس 40 سطرًا مستوفٍ للحد.

RBE-8a: ثُبِّت في §20 أمرُ العدّ المعتمد طارحًا \r قبل اختبار الفراغ، لأن قاعدة عدّ بلا أمر عدّ موثوق تعيد إنتاج الخطأ نفسه على كل قارئ لاحق.

معرّفا كائني المعماري المقيَّدان سابقًا — 7fc66174 في العقد (هـ) و02a04d8 بعد RBE-8 — أبطلهما التعديل تباعًا، ويحل محلهما ما دونه. ولم يتغير المنفّذ فمعرّفه 2a6f325c22ba2f4f7e6f34f0dbfe89b1c044511b قائم، ولا يُسجَّل معرّف هذا الدفتر عملًا بالقاعدة.

الملفان المعدَّلان: docs/ai/AI_ARCHITECT_PROTOCOL.md (869 ← 870 سطرًا) وهذا الدفتر بكتابة القيد. لا كود ولا اختبارات ولا workflows ولا ADR، ولم يُمس نص تحت حدّ الأرشيف. وحالة CI على d30d321 وعلى e686ec5 تبقى Unknown، ولم يُنفَّذ fetch ولا push ولا طلب دمج.

معرّف المعماري الجديد قبل commit — Confirmed locally بـgit hash-object:

```text
AI_ARCHITECT_PROTOCOL.md  16cf09c87b28b93029c18ef664e5a1c241400a67  (870 سطرًا / 35779 بايتًا)
```

وسائر بنود العقد (هـ) قائمة: النطاق، والفرع، وقائمة العيوب، وشروط التوقف — عدا HEAD ومعرّف المعماري المصحَّحين هنا. والمرحلة التالية: دفع الفرع وفتح طلب دمج بإذن المالك الصادر في هذه الجلسة، ثم نقل العقود المنسوخة تحت حدّ الأرشيف وB2 بنطاقين مستقلين بعد الدمج.

### عقد التسليم النشط — 2026-09-19 (هـ) — بعد قاعدة حدّ القراءة والبيئة

المرحلة المغلقة: Reading Boundary & Environment Rule (RBE-1..RBE-7). الحالة: Applied, Uncommitted. واعتمدها المالك بإذن صريح مسجَّل في الجلسة، بعد تقرير مراجعة خارجي فُرزت بنوده بالقياس لا بالقبول.

baseline قبل التطبيق: main عند e686ec530ff658bbf0312463e9656325b63303ab — دمج PR #47 لمرحلتَي المصالحة وقاعدة الانحراف المرجعي. Confirmed locally بـgit rev-parse وgit log --oneline. ومعرّفات الكائنات عنده: المعماري 9b0733be والمنفّذ 13afcaa5 والدفتر a41020d9f4cf9df993a477692822cc057e1b4244، والأولان مطابقان لما قيَّده العقد (د) فالدمج لم يغيّر محتوى ملف من النطاق. وفرع docs/protocol-reconciliation لم يعد موجودًا محليًا ولا كمرجع تتبّع، Confirmed locally بـgit branch -a --list بلا fetch.

الفرع: docs/reading-boundary-and-environment، أُنشئ من e686ec5. وHEAD قبل commit e686ec5 ولا يتغير حتى يتم. لم يُنفَّذ fetch ولا push ولا طلب دمج ولا حذف فرع، ولا يوجد commit hash لهذا العمل.

انحراف إجرائي مسجَّل: جرى التحرير على شجرة عمل main قبل إنشاء الفرع، ثم نُقلت التغييرات غير المُلتزَمة بـgit switch -c. لم يُمس main المُلتزَم، ولا يتكرر: إنشاء الفرع يسبق أول تحرير.

الملفات المعدَّلة ثلاثة لا رابع: docs/ai/AI_ARCHITECT_PROTOCOL.md (865 ← 869 سطرًا) وdocs/ai/AI_EXECUTOR_PROTOCOL.md (921 ← 922) وهذا الدفتر. لا ملف جديد ولا محذوف، ولا تبعيات، ولا كود منتج، ولا اختبارات ولا workflows ولا ADR، ولم يتغير README.md ولا PROJECT_VISION.md، ولم يُمس نص تحت حدّ الأرشيف.

ما عولج، علة أولى: حدّ القراءة الثابت head -n 80 كان يحمل وظيفتين، نافذةَ قراءة وضامنًا ضمنيًا لعدم بتر العقد النشط، وكان مشدودًا إلى حدّ «25 سطرًا» المخالَف فعليًا — العقد (د) 39 سطرًا مقيسًا بـawk. فلو طال عقد واحد لبُتر صامتًا بلا رسالة خطأ. وRBE-1 وRBE-2 وRBE-3 استبدلا الأمر في §4 و§20 من المعماري و§26 من المنفّذ بـawk يقف عند عنوان أول عقد منسوخ فيتكيف مع أي طول، و120 سقف أمان لا حدّ قراءة. وRBE-2 وRBE-3 نقلا التحقق إلى القارئ: يتوقف إن لم يرَ العنوان مرة واحدة بالضبط أو بلغ المخرَج 120. وRBE-2 حصّن العنوان بوصفه سلسلة حاملة لا يُغيَّر نصه. وRBE-4 رفع حدّ العقد إلى 40 مطابقةً للممارسة المقيسة، ونزع عنه صفته الضامنة صراحةً فصار انضباط صياغة وحده. وRBE-7 واءم فقرة سلطة المنطقة النشطة، ووسم ذكرَ head -n 80 في العقود المنسوخة بأنه سجل أمر متقادم لا تعارض قائم.

ما عولج، علة ثانية: حادثة stat cache البائت على مسار /mnt/i مقيَّدة في الأرشيف عند baseline المرحلة 7.2، وعولجت حينها بالعرض لا بالسبب، ولا قاعدة تثبّت البيئة. وRBE-5 عرّف في قسم التوقف من §21 من المعماري استثناءً باسم Stale Index False Positive يثبّت WSL2 و/usr/bin/git ويُلزم بـgit update-index --refresh ثم إعادة git status قبل إعلان «شجرة غير نظيفة»، ثم مقارنة git hash-object بـgit rev-parse HEAD:<path> عند بقاء الفارق. وRBE-6 ربط شرطي التوقف في §21 من المعماري و§26 من المنفّذ بالاسم. والبيئة مقيسة: Linux 6.6.87.2-microsoft-standard-WSL2 وgit 2.43.0 وcore.autocrlf=false من .git/config وcore.filemode غير مضبوط.

اختبار القاعدة على نفسها: awk ثم head -n 120 أعاد 49 سطرًا وعنوانًا واحدًا بالضبط قبل إدراج هذا القيد، وgrep -c على head -n 80 أعاد صفرًا في الملفين. Confirmed locally. ويُعاد القياس بعد الإدراج فيصير المخرَج فقرات السلطة وهذا القيد وحده.

حالة الشجرة قبل هذا القيد: ثلاثة ملفات M لا رابع، وغير المتتبع tests/__pycache__/ وtools/__pycache__/ فقط ولم يُحذفا ولم تُقرأ .pyc. وgit -c core.whitespace=cr-at-eol diff --check أرجع فراغًا. وCRLF قائم على الثلاثة، Confirmed locally بأمر file. وgit diff --stat أعطى 13 إضافة و8 حذوفات، والمعماري 8 و4 لا 9 و5 لأن سطر ESRD أُعيد حرفيًا في RBE-5 فبقي سياقًا.

معرّفات كائنات ملفات النطاق قبل commit — Confirmed locally بـgit hash-object. ولا يُسجَّل هنا معرّف هذا الدفتر ولا بصمته الحية، عملًا بالقاعدة، لأن كتابة هذا القيد تُبطل كل قيمة تُقاس قبلها:

```text
AI_ARCHITECT_PROTOCOL.md  7fc6617484f7fc8f1b89caf525ca9ae282ce7edb  (869 سطرًا / 35227 بايتًا)
AI_EXECUTOR_PROTOCOL.md   2a6f325c22ba2f4f7e6f34f0dbfe89b1c044511b  (922 سطرًا / 27816 بايتًا)
```

الأوامر التي نفّذها المالك فعلًا: git branch --show-current وgit rev-parse بصيغه وgit log --oneline وgit branch -vv وgit branch -a --list وgit status --short وgit diff --name-only و--stat وgit -c core.whitespace=cr-at-eol diff --check وgit hash-object وgit switch -c وgit add بمسارات صريحة وgit commit وgrep -n وgrep -c وgrep -rn وsed وawk وwc -l -c وfile وuname وgit --version وgit config --show-origin --get. والأوامر غير المنفذة: git fetch وgit push وأي إنشاء لطلب دمج وأي حذف فرع وأي أمر اختبار.

الاختبارات: لم تُشغَّل مجموعة python3 -m unittest discover -s tests -p 'test_*.py' -q، ولا توصف بالنجاح. وحالة CI على e686ec5 وعلى هذا العمل غير مقيسة وتبقى Unknown، والفرع لم يُدفع فلا تشغيل له. والنطاق توثيقي بحت لا يمس كودًا ولا اختبارًا.

نطاق القراءة المستهلَك: المنطقة النشطة، وgrep -n على أنماط head -n 80 وحدود القراءة وحدّ الأرشيف وESRD وعناوين الأقسام وشرط الشجرة، وgrep -rn على المستودع لإغلاق وجود الأمر في ملف ثالث، ونطاق sed واحد هو 78-96 من المعماري، 19 سطرًا. لم يُقرأ أي سطر تحت حدّ الأرشيف، ولم يُقرأ أي من الملفين كاملًا.

Unknown متبقٍّ: لم يُفحص البروتوكولان كاملين. وحالة CI غير مقيسة. وحذف فرع docs/protocol-reconciliation من المنصة البعيدة غير مقيس، فلا fetch. وتكرار قاعدة «120 سطرًا / 40 سطرًا» تُرك عمدًا غير متعارض. وسقف الأمان 120 رقم ثابت باقٍ، لكنه لا يحمل ضمان القراءة فتقادمه لا يبتر حالة.

المرحلة التالية: Awaiting Owner Decision. والمرشحات المؤجلة بنطاق مستقل وإذن مستقل: دفع هذا الفرع وفتح طلب دمج، ثم نقل العقود المنسوخة حرفيًا إلى ما تحت حدّ الأرشيف لعلاج التكرار وتضخّم المنطقة دون تحرير سند، ثم العيب B2.

العيوب المؤكدة (F1-F3، R-S5، R-S6، R-S8، B1-B5، W1-W3، BW1-BW5، P1، V1-V3، H1-H4، C1-C4) قائمة بلا إصلاح، ولا يُصلَح منها شيء إلا بنطاق مستقل وإذن مالك صريح. وسندها القسم المؤرَّخ «مراجعة كود مستقلة ومصالحة توثيقية — 2026-09-18» في الأرشيف.

شروط التوقف: الفرع غير docs/reading-boundary-and-environment، أو HEAD يخالف e686ec5 بفارق لا تنطبق عليه شروط Expected Self-Reference Drift، أو معرّف كائن يخالف ما أعلاه، أو تغيير متتبَّع خارج الملفات الثلاثة، أو شجرة غير نظيفة بعد استبعاد Stale Index False Positive، أو تعذر صياغة FIND حرفي فريد، أو طلب تعديل نص تحت حدّ الأرشيف.

### عقد التسليم النشط — 2026-09-19 (د) — بعد قاعدة الانحراف المرجعي

المرحلة المغلقة: Baseline Self-Reference Rule. الحالة: Applied, Uncommitted. واعتمدها المالك بتفويض صريح مسجَّل في الجلسة بعد أن كشفت مرحلةُ المصالحة العلةَ ثلاث مرات متتابعة.

baseline قبل التطبيق: الفرع docs/protocol-reconciliation عند 4b8f0e7cb793ae7eb08ff1bf098b90fd4baa531c، وهو التزام مرحلة المصالحة فوق baa46ec. Confirmed locally بـgit rev-parse وgit branch -vv. والفروع المحلية اثنان لا ثالث: فرع العمل هذا، وmain الساكن عند baa46ec مربوطًا بـorigin/main ولم يُمس. وكل خطوات البروتوكولات تجري على فرع العمل وحده.

HEAD قبل commit: 4b8f0e7، ولا يتغير حتى يتم commit. لم يُنفَّذ fetch ولا push ولا طلب دمج ولا حذف فرع، ولا يوجد commit hash لهذا العمل.

الملفان المعدَّلان: docs/ai/AI_ARCHITECT_PROTOCOL.md (860 ← 865 سطرًا) وdocs/ai/AI_EXECUTOR_PROTOCOL.md (919 ← 921 سطرًا). لا ملف جديد ولا محذوف، ولا تبعيات، ولا كود منتج، ولا اختبارات ولا workflows ولا ADR، ولم يتغير README.md ولا PROJECT_VISION.md، ولم يُمس نص تحت حدّ الأرشيف.

ما عولج: العلة أن العقد يقيّد HEAD وبصمةَ الدفتر، ثم يُبطلهما فعلُ تسجيل العقد نفسه، فينطبق شرط التوقف بلا سبب حقيقي. وBSR-1 عرّف في قسم التوقف من §21 من بروتوكول المعماري استثناءً وحيدًا باسم Expected Self-Reference Drift بأربعة شروط مقيسة: git log --oneline على المدى يُظهر التزامات التسجيل وحدها، وgit diff --stat على المدى يحصر التغيير في الدفتر أو ملفات النطاق، وتطابق بصمات ملفات النطاق، وإقرار المالك الصريح. وBSR-2 وBSR-5 واءما التوقف المطلق في §20 من المعماري و§26 من المنفّذ بالإحالة إلى التعريف. وBSR-3 وBSR-3a نقلا تسجيل البصمات إلى كائنات Git. وBSR-4 ألزم المنفّذ بفرز الانحراف قبل التوقف وبتسجيل معرّفات الكائنات.

تطبيق القاعدة على نفسها: تطبيق BSR-3 بصيغته الأولى تعذّر عمليًا لأن العقد يُكتب قبل الالتزام فلا يكون الكائن في HEAD، فصُحِّح بـBSR-3a ليكون git hash-object هو أمر ما قبل الالتزام وgit rev-parse HEAD:<path> أمر ما بعده. وأُثبت تطابق الأمرين لمحتوى واحد قياسًا: كلاهما أعاد 8fb9f998efeeaeff3e007f45192fdf900f7165da لهذا الدفتر عند 4b8f0e7. Confirmed locally.

حالة الشجرة قبل كتابة هذا القيد: ملفا البروتوكول بحالة M، ثم يصير هذا الدفتر ثالثًا بكتابة القيد نفسه، ولا تغيير متتبَّع سواها. وغير المتتبع tests/__pycache__/ وtools/__pycache__/ فقط ولم يُحذفا ولم تُقرأ .pyc. وgit -c core.whitespace=cr-at-eol diff --check أرجع فراغًا. وCRLF قائم على الملفين، Confirmed locally بأمر file.

معرّفات كائنات ملفات النطاق قبل commit — Confirmed locally بـgit hash-object:

```text
AI_ARCHITECT_PROTOCOL.md  9b0733bedab84106bef4e0232cee5e938945ae2f  (865 سطرًا / 32844 بايتًا)
AI_EXECUTOR_PROTOCOL.md   13afcaa55c9537df528a4a37e26f876272d1149e  (921 سطرًا / 26912 بايتًا)
```

ولا يُسجَّل هنا معرّف كائن هذا الدفتر ولا بصمته الحية، عملًا بالقاعدة الجديدة، لأن كتابة هذا القيد تُبطل كل قيمة تُقاس قبلها. ومعرّفه يُقاس بعد الحفظ وعند الالتزام.

الأوامر التي نفّذها المالك فعلًا في هذه المرحلة: git switch -c، وgit add بمسارات صريحة، وgit commit، وgit branch -vv، وgit rev-parse بصيغه، وgit status --short، وgit diff بصيغ --name-only و--stat و--cached و-U1، وgit -c core.whitespace=cr-at-eol diff --check، وgit hash-object، وgrep -n وgrep -c، وsed على النطاقات المحددة، وfile، وwc -l -c، وsha256sum. والأوامر غير المنفذة: git fetch، وgit push، وأي إنشاء لطلب دمج، وأي حذف فرع، وأي أمر اختبار.

الاختبارات: لم تُشغَّل مجموعة python3 -m unittest discover -s tests -p 'test_*.py' -q، ولا توصف بالنجاح. وحالة CI على 4b8f0e7 غير مقيسة وتبقى Unknown، والفرع لم يُدفع فلا تشغيل له أصلًا. والنطاق توثيقي بحت لا يمس كودًا ولا اختبارًا.

نطاق القراءة المستهلَك في هذه المرحلة: grep -n على أنماط baseline وHEAD والبصمات وشروط التوقف، ثم نطاقان بـsed هما 841-860 من المعماري و881-919 من المنفّذ، مجموعهما 59 سطرًا ولا نطاق تجاوز 40. لم يُقرأ أي سطر تحت حدّ الأرشيف، ولم يُقرأ أي من الملفين كاملًا.

Unknown متبقٍّ: لم يُفحص الملفان كاملين. وقاعدة Expected Self-Reference Drift تُحيل إليها ثلاثة مواضع برقم §21، وهو نمط الإحالة نفسه الذي تقادم في §10؛ خُفِّف بجعل الاسم الإنجليزي هو حامل الإحالة الأول ليبقى grep عليه كافيًا، ولم يُزَل. وتكرار قاعدة «120 سطرًا / 40 سطرًا» أربع مرات تكرار غير متعارض تُرك عمدًا.

المرحلة التالية: Awaiting Owner Decision. لا مرحلة مقيَّدة، والخطوة المرشحة الوحيدة هي دفع فرع docs/protocol-reconciliation وفتح طلب دمج، ولا تُنفَّذ بلا إذن صريح جديد.

العيوب المؤكدة (F1-F3، R-S5، R-S6، R-S8، B1-B5، W1-W3، BW1-BW5، P1، V1-V3، H1-H4، C1-C4) قائمة بلا إصلاح، ولا يُصلَح منها شيء إلا بنطاق مستقل وإذن مالك صريح. وسندها القسم المؤرَّخ «مراجعة كود مستقلة ومصالحة توثيقية — 2026-09-18» في الأرشيف.

شروط التوقف: الفرع غير docs/protocol-reconciliation، أو HEAD يخالف 4b8f0e7 بفارق لا تنطبق عليه شروط Expected Self-Reference Drift، أو معرّف كائن يخالف ما أعلاه، أو تغيير متتبَّع خارج ملفَّي البروتوكول والدفتر، أو تعذر صياغة FIND حرفي فريد، أو طلب تعديل نص تحت حدّ الأرشيف.

### عقد التسليم النشط — 2026-09-19 (ج) — بعد مصالحة البروتوكولين

المرحلة المغلقة: Protocol Consistency Reconciliation. الحالة: Applied, Uncommitted.

baseline قبل التطبيق: main عند baa46ec8e70caa3d7dc1f28f7889e96fb46a1d9d — دمج PR #46. وهو يخالف 31cec1a المقيَّد في العقد السابق، والفارق التزامان فقط، c7989bf وbaa46ec، غيّرا هذا الدفتر وحده بـ+30 سطرًا (1598 ← 1628) ولم يمسّا ملفَّي البروتوكول. Confirmed locally بـgit log --oneline وgit diff --stat على المدى 31cec1a..HEAD، وبتطابق بصمتَي البروتوكولين مع المسجَّل. والمضي رغم شرط التوقف جرى بقرار مالك صريح مسجَّل في الجلسة، لا باجتهاد النموذج. وupstream المحلي baa46ec بفارق 0/0، وُصف بأنه Matched against locally known upstream بلا fetch.

HEAD قبل commit: baa46ec، ولا يتغير حتى يتم commit. لم يُنفَّذ stage ولا commit ولا push ولا دمج ولا حذف فرع، ولا يوجد commit hash لهذا العمل.

الملفان المعدَّلان: docs/ai/AI_ARCHITECT_PROTOCOL.md وdocs/ai/AI_EXECUTOR_PROTOCOL.md. لا ملف جديد ولا محذوف، ولا تبعيات، ولا كود منتج، ولا اختبارات ولا workflows ولا ADR، ولم يتغير README.md ولا PROJECT_VISION.md.

ما عولج: PCR-1 استبدال الأمر بقراءة الدفتر بلا حد في §4 و§20 من بروتوكول المعماري بقراءة المنطقة النشطة بأمر head -n 80، مع منع القراءة الكاملة وإتاحة grep -n ثم نطاق بحد 40 سطرًا للسؤال التاريخي وحده. وPCR-2 إزالة إحالة «القالب في §10 من الدفتر» من §20 وتعريف العقد النشط بأنه أعلى عقد في المنطقة النشطة وحده، ووسم §10 بالتاريخية دون تحريره في الدفتر. وPCR-3 تحديد موضع عقد التسليم في §26 من بروتوكول المنفّذ بالمنطقة النشطة في رأس الدفتر. وPCR-4، وقد أُدرج بإذن مالك صريح بعد كشفه بـgrep، تحديد موضع الكتابة عند الإغلاق في §20 و§26 ومنع الإلحاق في الذيل وأي كتابة تحت حدّ الأرشيف.

حالة الشجرة بعد التطبيق: ثلاثة ملفات بحالة M هي ملفا البروتوكول وهذا الدفتر بسبب كتابة هذا القيد نفسه، ولا تغيير متتبَّع سواها، وغير المتتبع tests/__pycache__/ وtools/__pycache__/ فقط ولم يُحذفا ولم تُقرأ .pyc. وgit -c core.whitespace=cr-at-eol diff --check أرجع فراغًا. وCRLF صار Confirmed locally بأمر file على الملفين بعد أن كان Reported.

بصمات بعد التطبيق وقبل commit — Confirmed locally بـsha256sum:

```text
AI_ARCHITECT_PROTOCOL.md      1295c605841ae3b8cd64aba7db568861e924e3a618d61213ef48353f28a4bb0a  (860 سطرًا / 30946 بايتًا)
AI_EXECUTOR_PROTOCOL.md       a7e8e7d0b22f9a70356e7573fcc5dc77d01e2b39348230746cc692acb1cc3994  (919 سطرًا / 26066 بايتًا)
ARCHITECT_EVIDENCE_LEDGER.md  4c26a10f18b1739623c596c361d3b639dc99bc196218c8ab95ba2d3649c02372  (1628 سطرًا / 370735 بايتًا)
README.md                     73e1d1eb92b747b5a1eebea5ce31c6a93112591f8877433a3a0e11afd042e717
PROJECT_VISION.md             88a7757fc1a78794a2ff4768a341270007607113925b2bb1f470b3c8013ac4f8
```

بصمة الدفتر أعلاه مقيسة قبل كتابة هذا القيد، فكتابته تُبطلها حتمًا؛ وهذه خاصية ذاتية المرجع في تصميم القيد لا انحراف في الشجرة، وتُقاس البصمة الجديدة بعد الحفظ.

الأوامر التي نفّذها المالك فعلًا: git branch --show-current وgit rev-parse HEAD و@{upstream} وgit rev-list --left-right --count وgit status --short وgit log --oneline وgit diff --stat وgit diff وgit diff --name-only وgit -c core.whitespace=cr-at-eol diff --check وsha256sum وwc -l -c وfile وhead -n 80 وgrep -n وgrep -c وsed على النطاقات المحددة. والأوامر غير المنفذة: git fetch، وgit add، وgit commit، وgit push، وأي أمر اختبار.

الاختبارات: لم تُشغَّل مجموعة python3 -m unittest discover -s tests -p 'test_*.py' -q في هذه المرحلة، ولا توصف بالنجاح. وحالة CI على baa46ec غير مقيسة وتبقى Unknown. والنطاق توثيقي بحت لا يمس كودًا ولا اختبارًا.

نطاق القراءة المستهلَك: المنطقة النشطة بـhead -n 80، وثلاثة نطاقات sed هي 75-100 و768-806 من المعماري و836-870 من المنفّذ، مجموعها 100 سطر ولا نطاق تجاوز 40. لم يُقرأ أي سطر تحت حدّ الأرشيف، ولم يُقرأ أي من الملفين كاملًا.

Unknown متبقٍّ: لم يُفحص الملفان كاملين، بل أُغلقت الإشارات عبر grep على ARCHITECT_EVIDENCE_LEDGER وعقد التسليم و§10 وأوامر القراءة-أولًا وحدود القراءة. وتكرار قاعدة «120 سطرًا / 40 سطرًا» أربع مرات (المعماري 781 و835، المنفّذ 853 و904) تكرار غير متعارض تُرك عمدًا. وما تبقى من إشارات الملفين خارج هذه الأنماط يبقى Unknown.

المرحلة التالية: Awaiting Owner Decision. لا مرحلة تالية مقيَّدة، والخطوة المرشحة الوحيدة هي staging وcommit وPR لهذين الملفين، ولا تُنفَّذ بلا إذن صريح جديد.

العيوب المؤكدة (F1-F3، R-S5، R-S6، R-S8، B1-B5، W1-W3، BW1-BW5، P1، V1-V3، H1-H4، C1-C4) قائمة بلا إصلاح، ولا يُصلَح منها شيء إلا بنطاق مستقل وإذن مالك صريح. وسندها القسم المؤرَّخ «مراجعة كود مستقلة ومصالحة توثيقية — 2026-09-18» في الأرشيف.

شروط التوقف: HEAD يخالف baa46ec، أو بصمة تخالف ما أعلاه، أو تغيير متتبَّع خارج ملفَّي البروتوكول والدفتر، أو تعذر صياغة FIND حرفي فريد، أو طلب تعديل نص تحت حدّ الأرشيف.

### عقد التسليم النشط — 2026-09-19 (ب) — بعد دمج PR #45

موضع الإدراج المعتمد: يُدرج كل عقد جديد تحت فقرات السلطة مباشرة وفوق أحدث عقد قائم، وهذا هو المعنى الدقيق لعبارة «يُدرج مباشرة تحت هذا العنوان». والعقد الأعلى موضعًا هو النشط وحده، وما دونه سجل منسوخ لا يُحذف.

baseline: main عند 31cec1a614bf86c9b74669e2e1d866321e6c4e35 — دمج PR #45. Confirmed locally بـgit rev-parse HEAD بعد fast-forward من 74eaacf ومخرج git fetch --prune. ولا فرع عمل مفتوح.

حالة الشجرة: نظيفة، وغير المتتبع منها tests/__pycache__/ وtools/__pycache__/ فقط؛ لا يُحذفان ولا تُقرأ .pyc.

بصمات عند 31cec1a — Confirmed locally بـsha256sum:

```text
ARCHITECT_EVIDENCE_LEDGER.md  cbfc2d47cc59b969e3aa8ac4f1db24b5c96c80b49e198c9372325cd192ec0d0b  (1598 سطرًا / 365544 بايتًا)
AI_ARCHITECT_PROTOCOL.md      f4f9d8b35ad24da745e07720fc7143c2b22e00824bf7793a4af8ab5632d86042  (854 سطرًا)
AI_EXECUTOR_PROTOCOL.md       1fe7b90b5ebc6b22a0f7d2e660d4b3e2d9adb969c910ec6a705695d556bf5abd  (917 سطرًا)
README.md                     73e1d1eb92b747b5a1eebea5ce31c6a93112591f8877433a3a0e11afd042e717  (229 سطرًا)
PROJECT_VISION.md             88a7757fc1a78794a2ff4768a341270007607113925b2bb1f470b3c8013ac4f8  (554 سطرًا)
```

حالة CI: Gate A ناجحة على main عند 31cec1a — تشغيل Verify lessons #95 في 9s، ومعه pages build and deployment #67 في 35s. وعلى رأس الفرع قبل الدمج بوسم pull_request: Gate A في 6s وBrowser baseline في 19s. المصدر صفحات التشغيل العامة لا قياس من الشجرة، والسجلات محجوبة خلف تسجيل الدخول فتبقى دلالات شيفرات الخروج Unknown. وBrowser baseline لا تُشغَّل على دفع main، وسبب ذلك Unknown.

المرحلة التالية الوحيدة: Protocol Consistency Reconciliation. نطاق التعديل docs/ai/AI_ARCHITECT_PROTOCOL.md وdocs/ai/AI_EXECUTOR_PROTOCOL.md، مع إلحاق قيد في هذه المنطقة عند الإغلاق. وما عداهما خارج النطاق: كود المنتج والاختبارات وworkflows وADR وREADME وPROJECT_VISION والأصول، ولا ملف جديد.

ما تعالجه تلك المرحلة، مقيسًا لا مفترضًا: أولًا أمر «اقرأ دفتر الأدلة قبل أي ملف آخر» في §4 من بروتوكول المعماري و«اقرأ الدفتر قبل أي قراءة أخرى» في §20 منه، بلا حدّ معلن رغم أن الدفتر 1598 سطرًا — يُستبدل بقراءة المنطقة النشطة بأمر head -n 80. وثانيًا إحالة §20 إلى «القالب في §10 من الدفتر» وقد نُسخت صفة §10 بقيد 2026-09-19. وثالثًا أمر §26 في بروتوكول المنفّذ بقراءة «عقد التسليم النشط وبيانات المرحلة في الدفتر» دون تحديد موضعه. ولم يُفحص كامل الملفين بل هذه النطاقات وحدها، فبقية الإشارات فيهما Unknown تُغلق بـgrep قبل أي تعديل.

قواعد ملزمة للنموذج التالي: لا shell ولا gh ولا token ولا إنترنت لقراءة ملف محلي؛ المالك ينفّذ الأوامر ويلصق المخرجات، ولا يُقال إن النموذج نفّذ أمرًا. والمسار /mnt/i/parmaga في WSL هو I:\parmaga في Windows، شجرة واحدة لا نسختان. وبروتوكول القراءة: بصمة ثم wc -l -c ثم grep -n بلا أجسام ثم نطاقات sed بحد 40 سطرًا، كل نطاق مسبوق بـ«أقرأ X لأثبت/أنفي Y». والتعديل بصيغة FIND/REPLACE حرفية مسبوقة بمسار الملف، تُعرض على المالك قبل الكتابة. والملفات CRLF بنسبة 100% وأي نص جديد يُحفظ CRLF، وأمر فحص الفراغات المعتمد git -c core.whitespace=cr-at-eol diff --check. ولا staging ولا commit ولا push ولا دمج ولا حذف فرع بلا إذن صريح. وPYTHONDONTWRITEBYTECODE=1 مع كل استدعاء Python، والاختبار python3 -m unittest discover -s tests -p 'test_*.py' -q لا pytest.

شروط التوقف: baseline يخالف 31cec1a، أو بصمة تخالف ما أعلاه، أو تغيير متتبَّع خارج ملفَّي البروتوكول، أو تعذر صياغة FIND حرفي فريد.

العيوب المؤكدة (F1-F3، R-S5، R-S6، R-S8، B1-B5، W1-W3، BW1-BW5، P1، V1-V3، H1-H4، C1-C4) قائمة بلا إصلاح، ولا يُصلَح منها شيء إلا بنطاق مستقل وإذن مالك صريح. وسندها القسم المؤرَّخ «مراجعة كود مستقلة ومصالحة توثيقية — 2026-09-18» في الأرشيف.

### عقد التسليم النشط — 2026-09-19

المرحلة المغلقة: مصالحة توثيقية بعد مراجعة كود مستقلة، ثم إلحاق بلوك تسليم ما بعد الدمج. الحالة: Completed.
baseline الحالي: main عند 74eaacf666b10051e33890e94035d52701de01e5 — دمج PR #44. Confirmed locally بـgit rev-parse بعد fast-forward من bf8c22f.
حالة الشجرة: نظيفة عدا tests/__pycache__/ وtools/__pycache__/ غير المتتبعَين، ولا يُحذفان.
الفروع: main وremotes/origin/main فقط؛ حُذف docs/code-review-reconciliation وdocs/ledger-closeout محليًا وبعيدًا بعد دمجهما، بـgit branch -d أي بتأكد من الدمج.
حالة CI: Gate A ناجحة على bf8c22f — تشغيل Verify lessons #91 في 4s، ومعه pages build and deployment #65. ولم تُقَس على 74eaacf فهي Unknown. وBrowser baseline لا تُشغَّل على دفع main، وسبب ذلك Unknown.
العيوب المؤكدة: قائمة كما هي بلا إصلاح — كل إصلاح يحتاج نطاقًا مستقلًا وإذن مالك صريحًا.
الخطوة التالية الوحيدة: مرحلة Protocol Consistency Reconciliation، بنطاق docs/ai/AI_ARCHITECT_PROTOCOL.md وdocs/ai/AI_EXECUTOR_PROTOCOL.md وحدهما.
شرط التوقف: أي اختلاف في baseline عن 74eaacf، أو أي تغيير متتبَّع خارج ملفَّي البروتوكول.

### قيد 2026-09-19 — إنشاء المنطقة النشطة وقلب اتجاه الكتابة

سبب التغيير: بلغ الدفتر 1561 سطرًا و358821 بايتًا عند 74eaacf، بينما يأمر البروتوكولان بقراءته قبل أي ملف آخر بلا حدّ معلن، فصار المدخل الافتتاحي مكلفًا وعرضة لالتقاط حالة تاريخية بوصفها راهنة. والعلاج المعتمد أدنى ما يحقق الغرض: منطقة نشطة في الرأس تُكتب من الأعلى.

ما لم يُفعل عمدًا: لم يُنقل سطر واحد، ولم يُعد صوغ حقيقة قديمة، ولم يُنشأ ملف أرشيف، ولم يُقسَّم الدفتر، ولم يُغيَّر مساره. ورُفض التلخيص لأن الحقيقة المُعاد صوغها تفقد سندها ولا يوجد فحص آلي يكشف انحرافها، ورُفض النقل لأنه يُبطل الإشارات القائمة. وقياس ذلك: ست عشرة إشارة إلى docs/ai/ARCHITECT_EVIDENCE_LEDGER.md داخل الشجرة، كلها بالمسار وبلا رقم سطر، موزعة على البروتوكولين وسبعة ملفات ADR وREADME وtests/test_lesson_board_contract.py. Confirmed locally بأمر grep -rn. وحدّه: يلتقط السلسلة الحرفية وحدها، فالإشارة عبر متغير أو glob تبقى Unknown.

وقُيس أن tests/test_lesson_board_contract.py لا يفتح الدفتر: الفحص يقع على نص ADR-0022 ويتأكد من ذكر المسار فيه بين backticks ضمن بصمة التنفيذ، فلا أثر لهذا القيد على المجموعة. Confirmed locally.

نسخ صفة §10: عنوان «10. عقد التسليم النشط» يبقى نصًا تاريخيًا في موضعه ولا يُحرَّر، وقد نُسخت صفته بوصفه موضع العقد النشط. العقد النشط من اليوم هو الأعلى موضعًا في هذه المنطقة.

تقادم مقصود معروف الموضع: يحيل AI_ARCHITECT_PROTOCOL.md في قسم «20. دفتر الأدلة والقراءة الموجهة وعقد التسليم» إلى «وفق القالب في `§10` من الدفتر»، ويأمر AI_EXECUTOR_PROTOCOL.md في قسم «26.» بقراءة «عقد التسليم النشط وبيانات المرحلة في الدفتر»، وكلاهما يأمر بقراءة الدفتر قبل أي قراءة أخرى بلا حدّ. تصير هذه المواضع متقادمة بهذا القيد وتُصحَّح في المرحلة التالية مباشرة. ولم يُفحص كامل الملفين بل النطاقات المقروءة وحدها، فبقية الإشارات فيهما Unknown.

لا ADR لهذا التغيير: جرى بالعرف القائم بألا تُصدر مرحلة توثيقية قرارًا، ولأن إصدار ADR-0023 يستلزم تعديل قائمة ADR في README وهي خارج نطاق هذه المرحلة. والقرار مقيَّد هنا بسنده، ويجوز للمالك ترقيته إلى ADR لاحقًا بلا إبطال لما كُتب.

### عقد التسليم النشط — 2026-09-19 (ح) — نقل العقود المنسوخة تحت حدّ الأرشيف وRBE-10..RBE-12

تصحيح العقد (ز): قيّد baseline عند 758a51e وأعلن الحالة Applied, Uncommitted، والصواب أن تعديله التُزم بـ7a753ce ودُمج بطلب الدمج #50 فصار main عند a65ed9a والحالة Merged, Committed. والعقد (ز) سجل لوقته لا يُحرَّر، والتصحيح مثبَّت هنا. Confirmed locally: git rev-list --parents أعطى التزام دمج بأبوين 758a51e و7a753ce، وgit diff --stat على 758a51e..HEAD أعطى ملفين و40 إضافة وحذفًا واحدًا.

المرحلة: نقل العقود المنسوخة تحت حدّ الأرشيف مع RBE-10 وRBE-11 وRBE-12. الحالة: Applied, Uncommitted. baseline: main عند a65ed9a36a4c69a15750868fae520e65873f29d3، والفرع docs/archive-contract-move منشأ منه بإذن مالك صريح قبل أول تحرير، Confirmed locally. والشجرة المتتبَّعة كانت نظيفة، وغير المتتبَّع tests/__pycache__/ وtools/__pycache__/ فقط، ولم يقع إنذار Stale Index False Positive.

النقل: العقود المنسوخة والعقد (ز) وقيدا التصحيح — المدى 11..284 — نُقلت حرفيًا إلى ذيل الملف تحت تعليق حدّ الأرشيف، بلا حذف ولا تلخيص ولا إعادة صياغة، بأمر awk نطاقي مشروط بالبصمة لا بلصق يدوي. وأنه تبديل موضع محض لا تحريف مثبَّت Confirmed locally: بصمة md5 للمحتوى المرتَّب 49c54199913e2bd131c1827d08646980 قبل النقل وبعده، والملف بعد النقل وقبل تحريرات RBE 1848 سطرًا و412952 بايتًا كالأصل، وCRLF على 1848 سطرًا بشرط /\r$/ لا بـcat -A.

RBE-10: محدِّد أمر القراءة الافتتاحي صار تعليق حدّ الأرشيف بدل ثاني ظهور لعنوان العقد، في أربعة مواضع حية — §4 و§20 من بروتوكول المعماري، و§26 من بروتوكول المنفّذ، وفقرات السلطة هنا. والعلة مقيسة: المحدِّد القديم على بنية ما بعد النقل يطبع 1608 أسطر فيضرب سقف 120 ويوجب توقفًا كاذبًا في كل جلسة. والجديد أعطى 287 على بنية ما قبل النقل و47 على محاكاتها في /tmp. Confirmed locally.

RBE-11: أمر العدّ في §20 زِيد بحارس غير مشروط عند تعليق حدّ الأرشيف. Confirmed locally: 36 على بنية ما قبل النقل بلا تغيّر في السلوك القائم، و36 على محاكاة ما بعده حيث أعطى الأمر السابق 38، ولا رقم بالرمز 2 على منطقة نشطة بلا عقد. ولم يُضف حارس ^--- عمدًا: فاصل داخل عقد يقطعه فيعطي رقمًا أصغر من الحقيقة يمرّ من الحد صامتًا، وغيابه يعطي أكبر فالخطأ في جانب الحيطة؛ و^--- مقيس بـ12 إصابة لا واحدة منها داخل عقد.

RBE-12: شرط التحقق من مخرَج القراءة كان «إن لم يحوِ العنوان مرة واحدة بالضبط»، وهو يفشل حرفيًا لأن السلسلة ترد في نثر فقرات السلطة أيضًا — ثلاث مرات في مخرَج مقيس بينما العدّ على بداية السطر يعطي 1، Confirmed locally. فصار الشرط أمرًا صريحًا يعدّ العنوان في بداية السطر، في البروتوكولين وفقرات السلطة.

حذف مقصود واحد: سطر --- الذي كان يفصل المنطقة النشطة عن تعليق حدّ الأرشيف لم يُعَد فوق الحدّ، لأنه سطر غير فارغ لا يبدأ بعلامة عنوان فيُحتسب آخرَ سطر غير فارغ فيرفع العدّ من 36 إلى 38. والثلاثي «فارغ، ---، فارغ» نُقل بوصفه فاصل الحدّ إلى وصلة الذيل، فبقي عدد الأسطر والبايتات كما هو. وأول محاولة نقل بمدى 11..287 تركت سطرًا فارغًا في نهاية الملف كشفه git -c core.whitespace=cr-at-eol diff --check، فأُلغيت وأُعيد البناء من git show HEAD المتحقق معرّفه 722d5973، ولم تُلتزم.

النطاق: ثلاثة ملفات لا رابع — هذا الدفتر، وdocs/ai/AI_ARCHITECT_PROTOCOL.md (872 ← 873 سطرًا)، وdocs/ai/AI_EXECUTOR_PROTOCOL.md (922 سطرًا بلا تغيّر في العدد). لا كود ولا اختبارات ولا workflows ولا ADR. ولم يُحرَّر نص تحت حدّ الأرشيف ولم يُنقل منه سطر إلى هنا؛ والنقل كان إليه وهو مأذون بالقاعدة. ومعرّفا الكائنين قبل الالتزام، Confirmed locally بـgit hash-object وبترويسة git diff معًا، ولا يُسجَّل معرّف حيّ لهذا الدفتر عملًا بالقاعدة:

```text
AI_ARCHITECT_PROTOCOL.md  34c31cba07fef346f7bd7d6fe8bbf380bd0b088a  (873 سطرًا / 39721 بايتًا)
AI_EXECUTOR_PROTOCOL.md   522d6ee4bf92eca42fd550f83b65c4dc22053def  (922 سطرًا / 27974 بايتًا)
```

ثمن مسجَّل ومراسي FIND: المرتكز «RBE-9 — علتان مقيستان» ما زال فريدًا، وn==2{exit} بقي في موضع واحد هو نص RBE-9 المُبطَل المحفوظ أثرًا في §20 ولم يُمس. وبند «وما دونه سجل منسوخ» في §20 و§26 صار خاليَ المحل في المنطقة النشطة بعد النقل — صادق لا كاذب، ويُترك بلا تحرير. وأداة كذبت خامسة: grep -c -F بنمط يبدأ بشرطة يقرأ النمط خيارًا فيفشل، والصواب -e قبله؛ سقط به خمسة فحوص تفرّد، وعُوِّضت ببصمة الأثر — 13 سطر فرق في المعماري هي ست حذوفات وسبع إضافات، وأربعة في المنفّذ.

Unknown: حالة CI على a65ed9a وعلى هذا الفرع، وحالتها محليًا على أي التزام. ولم تُشغَّل مجموعة الاختبارات ولا توصف بالنجاح، والنطاق توثيقي بحت. وUnknown موروث: سطر يبدأ بعلامة عنوان داخل كتلة كود محصورة في عقد يقطع العدّ مبكرًا، ولا وجود لمثله اليوم.

العيوب المؤكدة (F1-F3، R-S5، R-S6، R-S8، B1-B5، W1-W3، BW1-BW5، P1، V1-V3، H1-H4، C1-C4) قائمة بلا إصلاح، ولا يُصلَح منها شيء إلا بنطاق مستقل وإذن مالك صريح. وسندها القسم المؤرَّخ «مراجعة كود مستقلة ومصالحة توثيقية — 2026-09-18» في الأرشيف.

الخطوة التالية الواحدة: stage والتزام هذه الملفات الثلاثة بمسارات صريحة على هذا الفرع بإذن مالك صريح جديد.

قرار مالك مسجَّل في هذه الجلسة: تُفتح العيوب المسجَّلة بعد ذلك واحدًا واحدًا، وأولها B2 — خدمة جذر المستودع كله بما فيه .git على المضيف المحلي في tools/browser_baseline.py — بفرع كود مستقل مع تشغيل مجموعة الاختبارات وGate A، ولا يُخلط بفرع docs/*.

شروط التوقف: فرع غير docs/archive-contract-move قبل الدمج وغير main بعده، أو HEAD يخالف a65ed9a، أو معرّف كائن يخالف ما أعلاه، أو شجرة غير نظيفة بعد استبعاد Stale Index False Positive، أو تغيير متتبَّع خارج هذه الملفات الثلاثة، أو طلب تعديل نص تحت حدّ الأرشيف، أو تعذر صياغة FIND حرفي فريد، أو مخرَج القراءة لا يعطي 1 بالضبط بعدّ العنوان في بداية السطر.

### عقد التسليم النشط — 2026-09-20 (ط) — تصحيح حالة العقد (ح) ونقله إلى الأرشيف وفتح العيب B2

تصحيح العقد (ح): قيّد baseline عند a65ed9a وأعلن الحالة Applied, Uncommitted، والصواب أن تعديله التُزم بـ6bc73b5c872dde20feb03f433e9d0713408a3a36 ودُمج بطلب الدمج #51 فصار main عند aa2d9386dced9b617dbd3d5f52de1ea1555b0707 والحالة Merged, Committed. والعقد (ح) سجل لوقته لا يُحرَّر، والتصحيح مثبَّت هنا. Confirmed locally: git rev-list --parents -n 1 HEAD أعطى aa2d938 بأبوين a65ed9a و6bc73b5، وgit log --oneline a65ed9a..HEAD أعطى التزامين لا ثالث، وgit diff --stat أعطى ثلاثة ملفات و1458 إضافة و1422 حذفًا.

المرحلة: تصحيح حالة العقد (ح) ونقله تحت حدّ الأرشيف، وفتح العيب B2 بقياسه. الحالة: Applied, Uncommitted. baseline: main عند aa2d9386dced9b617dbd3d5f52de1ea1555b0707، والفرع docs/contract-teh-archive-move منشأ منه بإذن مالك صريح قبل أول تحرير، Confirmed locally. والشجرة المتتبَّعة كانت نظيفة، وغير المتتبَّع tests/__pycache__/ وtools/__pycache__/ فقط، ولم يقع إنذار Stale Index False Positive.

النقل: العقد (ح) — المدى 11..44 — نُقل حرفيًا إلى ذيل الملف تحت تعليق حدّ الأرشيف بأمر مشروط بالبصمة وعدد البايتات لا بلصق يدوي، بلا حذف ولا تلخيص ولا إعادة صياغة، وهذه أول مرة تُطبَّق فيها قاعدة العقد الواحد. Confirmed locally قبل النقل: الملف 1883 سطرًا و421942 بايتًا، وطول العقد 34، وبصمة md5 للأسطر غير الفارغة مرتَّبةً 454dc7497ba42dce730424262bf0661c، وCRLF على كل سطر بشرط /\r$/، والسطر 45 فارغ وتعليق الحدّ عند 46 بإصابة واحدة. وبصمة 49c54199913e2bd131c1827d08646980 المقيَّدة في العقد (ح) سابقة لتحريرات RBE فلا تُستعمل مرساةً بعد اليوم.

قياس العيب B2، Confirmed locally بمخرَج حاضر لا نقلًا: tools/browser_baseline.py معرّفه 04703e92728c34f1b6dacb16bad10cbddf8dff26 بتطابق rev-parse وhash-object، وهو 416 سطرًا و14433 بايتًا. وسلسلة الجذر مكتملة بلا حلقة مفقودة: الوسيط الموضعي root افتراضه النقطة عند 237 بلا أي قيد، وroot = os.path.abspath(args.root) عند 245، وstart_server(root) عند 273 وهو الاستدعاء الوحيد، وfunctools.partial(QuietHandler, directory=root) عند 126، وThreadingHTTPServer على 127.0.0.1 بمنفذ عابر عند 127. وQuietHandler عند 118 وارث SimpleHTTPRequestHandler لا يعطّل إلا log_message، فلا ترشيح مسار ولا منع سرد أدلة، ولا os.chdir ولا os.getcwd في الملف كله، ولا فحص بين 245 و273 غير os.path.isfile للدرس وهو شرط بدء لا ترشيح خدمة. و.github/workflows/browser-baseline.yml يمرّر النقطة صراحةً عند سطره 41. فالمخدوم جذر المستودع كله بما فيه .git وكل غير المتتبَّع، بفهرسة أدلة. وحدّ الشدة مسجَّل: الربط محلي على 127.0.0.1 وطوال عمر العملية فقط، فالانكشاف على المضيف لا على الشبكة.

اتجاه الإصلاح المعتمد بإذن المالك ولم يُنفَّذ بعد: تشديد QuietHandler وحده مع إبقاء واجهة root كما هي — رفض أي مسار يحوي مقطعًا يبدأ بنقطة، وتعطيل سرد الأدلة. وثمنه مسجَّل لا مخفيّ: قائمة منع لا قائمة سماح، فلا يحمي من ملف مكشوف لا يبدأ اسمه بنقطة. والبديل الأقوى عزلًا، وهو خدمة دليل مؤقت خارج الشجرة بقائمة سماح، مؤجَّل إلى عيب لاحق مستقل. وتضييق الجذر إلى دليل الدرس مستبعَد لأن LESSON_URL_PATH مسار عميق وبنية مراجع الأصول الاثنتين والعشرين غير مقيسة.

النطاق: ملف واحد لا ثانٍ في هذه المرحلة، هو هذا الدفتر. لا كود ولا اختبارات ولا workflows ولا ADR ولا بروتوكولات. ولم يُحرَّر نص تحت حدّ الأرشيف ولم يُنقل منه سطر إلى هنا؛ والنقل كان إليه وهو مأذون بالقاعدة.

Unknown ولا يوصف بغيره: حالة CI على aa2d938 وعلى هذا الفرع، وفحوص طلب الدمج #51، وحالة CI محليًا على أي التزام. ولم تُشغَّل مجموعة الاختبارات في هذه الجلسة ولا في سابقتها. ولا اختبار في tests يمسّ browser_baseline، Confirmed locally بـgit grep بلا إصابة واحدة، فإصلاح B2 القادم بلا حارس قائم ويستلزم اختبارًا جديدًا معه.

العيوب المسجَّلة F1-F3 وR-S5 وR-S6 وR-S8 وB1 وB3-B5 وW1-W3 وBW1-BW5 وP1 وV1-V3 وH1-H4 وC1-C4 قائمة بلا إصلاح وكلها Reported لم يُقَس منها شيء، وسندها القسم المؤرَّخ «مراجعة كود مستقلة ومصالحة توثيقية — 2026-09-18» في الأرشيف. وB2 وحده صار مقيسًا بهذا العقد.

الخطوة التالية الواحدة: stage والتزام هذا الملف بمسار صريح على هذا الفرع بإذن مالك صريح جديد، ثم طلب دمج ودمج بإنشاء التزام دمج لا squash ولا rebase، ثم مواءمة محلية بـff-only، ثم حذف الفرع من الطرفين بـ-d. وبعده فرع كود مستقل لإصلاح B2، اسمه المقترح fix/browser-baseline-serve-scope.

شروط التوقف: فرع غير docs/contract-teh-archive-move قبل الدمج وغير main بعده، أو HEAD يخالف aa2d938 قبل الالتزام، أو معرّف كائن يخالف المسجَّل، أو شجرة غير نظيفة بعد استبعاد Stale Index False Positive، أو تغيير متتبَّع خارج هذا الملف، أو طلب تعديل نص تحت حدّ الأرشيف، أو تعذر صياغة FIND حرفي فريد، أو مخرَج القراءة لا يعطي 1 بالضبط بعدّ العنوان في بداية السطر.

### عقد التسليم النشط — 2026-09-20 (ي) — تصحيح حالة العقد (ط) ونقله إلى الأرشيف وخطة إصلاح B2

تصحيح العقد (ط): قيّد baseline عند aa2d9386dced9b617dbd3d5f52de1ea1555b0707 وأعلن الحالة Applied, Uncommitted، والصواب أن تعديله التُزم بـ6ff66dafd9cdaef13638d7db165ab53f5f23746a ودُمج بطلب الدمج #52 فصار main عند be5a57a8eb55dc05fcf6bb4e05a8b15acbfd3917 والحالة Merged, Committed. والعقد (ط) سجل لوقته لا يُحرَّر، والتصحيح مثبَّت هنا. Confirmed locally: git rev-list --parents -n 1 HEAD أعطى be5a57a بأبوين aa2d938 و6ff66da، وgit log --oneline aa2d938..HEAD أعطى التزامين لا ثالث، وgit diff --stat أعطى ملفًا واحدًا و46 إضافة و24 حذفًا بصافٍ 22 سطرًا.

المرحلة: تصحيح حالة العقد (ط) ونقله تحت حدّ الأرشيف، وتقييد أساس مجموعة الاختبارات، وتسجيل خطة إصلاح العيب B2. الحالة: Applied, Uncommitted. baseline: main عند be5a57a8eb55dc05fcf6bb4e05a8b15acbfd3917، والفرع docs/contract-yaa-archive-move منشأ منه بإذن مالك قائم قبل أول تحرير. والشجرة المتتبَّعة نظيفة، وغير المتتبَّع tests/__pycache__/ وtools/__pycache__/ فقط، ولم يقع إنذار Stale Index False Positive.

النقل: العقد (ط) — المدى 11..31 — نُقل حرفيًا إلى ذيل الملف تحت تعليق حدّ الأرشيف بأمر مشروط بالبصمة وعدد البايتات لا بلصق يدوي، بلا حذف ولا تلخيص ولا إعادة صياغة، وهذه ثاني مرة تُطبَّق فيها قاعدة العقد الواحد. Confirmed locally قبل النقل: الملف 1905 أسطر و428765 بايتًا ومعرّفه be0f457814355717d6c34ac0a21591c32e056aa7، وطول العقد 21 برمز خروج 0، وبصمة md5 للأسطر غير الفارغة مرتَّبةً df2d0772623ad507a7fa338138884c39، وبصمة المدى المنقول 26500e0b353f0ce0af3ac8cbac1a9963، والأسطر بلا مِحرف الإرجاع صفر، والسطر 32 فارغ وتعليق الحدّ عند 33 بإصابة واحدة.

أساس مجموعة الاختبارات، Confirmed locally ولأول مرة في المشروع: python3 -m unittest discover على tests بنمط الملفات القياسي وعلى main عند be5a57a أعطى 256 اختبارًا بنتيجة OK في 2.045 ثانية بلا فشل ولا خطأ، مع PYTHONDONTWRITEBYTECODE=1 ولا pytest. فصار لكل تحرير قادم قياس أساس، ولا يُنسب فشل لاحق إلى سبب سابق بلا دليل.

استكمال قياس B2، Confirmed locally: إغلاق الخادم عند 395 بـhttpd.shutdown() وعند 396 بـhttpd.server_close()، وstart_server تُرجع httpd عند 130 والخيط daemon عند 128 وdirectory=root عند 126 وحده. ولا ترد سلسلة list_directory في tools/browser_baseline.py كله، فلا تعطيل قائم لسرد الأدلة ولا استدعاء صريح له، وسرد SimpleHTTPRequestHandler الموروث نافذ. وكون خدمة index.html لا تمرّ بالسرد توقُّع بنيوي غير مقيس بعد، يثبته الاختبار الجديد لا الظن.

نمط استيراد وحدة من tools في الاختبارات، Confirmed locally بقراءة tests/test_verify_lesson.py في المدى 20..26: REPO_ROOT من os.path.dirname مرتين فوق os.path.abspath للملف، ثم sys.path.insert على os.path.join لدليل tools، ثم الاستيراد موسومًا noqa E402 بتعليق أن المسار هُيّئ فوقه. ويُتبع هذا النمط حرفيًا في أي ملف اختبار جديد ولا يُخترع غيره. وعرف البنية: لا ملف تهيئة في tests، والملفات الأربعة القائمة كلها أكبر من 120 سطرًا فلا يُقرأ منها ملف كامل.

خطة إصلاح B2، معتمدة بإذن المالك ولم تُنفَّذ بعد: فرع كود مستقل لا يُخلط بفرع التوثيق، اسمه المقترح fix/browser-baseline-serve-scope، وتشديد QuietHandler وحده مع إبقاء واجهة root كما هي برفض أي مسار يحوي مقطعًا يبدأ بنقطة وتعطيل سرد الأدلة، ومعه ملف اختبار جديد لأن لا اختبار قائمًا يحرس هذا الملف، Confirmed locally بـgit grep على tests بلا إصابة واحدة. والشرط مقطع يبدأ بنقطة لا مسار يحوي نقطة، فأصل مثل page-001.svg يجب أن يمرّ، وتُختبر الحالتان معًا قبل الاعتماد.

وثمن هذا الاتجاه مسجَّل لا مخفيّ: قائمة منع لا قائمة سماح، فلا يحمي من ملف مكشوف لا يبدأ اسمه بنقطة. والبديل الأقوى عزلًا، وهو خدمة دليل مؤقت خارج الشجرة بقائمة سماح، مؤجَّل إلى عيب لاحق مستقل. وتضييق الجذر إلى دليل الدرس مستبعَد لأن LESSON_URL_PATH مسار عميق وبنية مراجع الأصول الاثنتين والعشرين غير مقيسة.

النطاق: ملف واحد لا ثانٍ في هذه المرحلة، هو هذا الدفتر. لا كود ولا اختبارات ولا workflows ولا ADR ولا بروتوكولات. ولم يُحرَّر نص تحت حدّ الأرشيف ولم يُنقل منه سطر إلى هنا؛ والنقل كان إليه وهو مأذون بالقاعدة.

Unknown ولا يوصف بغيره: حالة CI على be5a57a، فالتشغيل 35502753159 لم تُلصق نتيجته مستقلة، وفحوص طلب الدمج #52 منقولة عن متصفح المالك لا مقيسة، وحالة CI على هذا الفرع. والعيوب المسجَّلة F1-F3 وR-S5 وR-S6 وR-S8 وB1 وB3-B5 وW1-W3 وBW1-BW5 وP1 وV1-V3 وH1-H4 وC1-C4 قائمة بلا إصلاح وكلها Reported لم يُقَس منها شيء، وسندها القسم المؤرَّخ «مراجعة كود مستقلة ومصالحة توثيقية — 2026-09-18» في الأرشيف، وB2 وحده مقيس.

الخطوة التالية الواحدة: stage والتزام هذا الملف بمسار صريح على هذا الفرع، ثم طلب دمج ودمج بإنشاء التزام دمج لا squash ولا rebase، ثم مواءمة محلية بـff-only، ثم حذف الفرع من الطرفين بـ-d لا -D. وبعده فرع الكود المستقل لإصلاح B2.

شروط التوقف: فرع غير docs/contract-yaa-archive-move قبل الدمج وغير main بعده، أو HEAD يخالف be5a57a قبل الالتزام، أو معرّف كائن يخالف المسجَّل، أو شجرة غير نظيفة بعد استبعاد Stale Index False Positive، أو تغيير متتبَّع خارج هذا الملف، أو طلب تعديل نص تحت حدّ الأرشيف، أو تعذر صياغة FIND حرفي فريد، أو مخرَج القراءة لا يعطي 1 بالضبط بعدّ العنوان في بداية السطر، أو فشل في مجموعة الاختبارات يخالف أساس 256 اختبارًا بنتيجة OK.

### عقد التسليم النشط — 2026-09-20 (ك) — تصحيح حالة العقد (ي) ونقله إلى الأرشيف وتقييد إصلاح B2 المدموج

تصحيح العقد (ي): قيّد baseline عند be5a57a8eb55dc05fcf6bb4e05a8b15acbfd3917 وأعلن الحالة Applied, Uncommitted، والصواب أن تعديله التُزم بـf6051ec ودُمج بطلب الدمج #53 فصار main عند 53f325a0716510fbbb432c996ced5c80db1d5e0f والحالة Merged, Committed. والعقد (ي) سجل لوقته لا يُحرَّر، والتصحيح مثبَّت هنا. وهذا التقادم بنيوي متوقَّع لا عطل: العقد يُكتب قبل الالتزام فيسجّل حاله ساعتئذ، فيصحّحه العقد التالي؛ ولذلك يحمل كل عقد تصحيح سابقه مع مضمون جديد مقيس، ولا يُكتب عقد تصحيح خالٍ من المضمون كي لا تنشأ دورة طلبات دمج توثيقية لا تنتهي.

المرحلة: تصحيح حالة العقد (ي) ونقله تحت حدّ الأرشيف، وتقييد إصلاح العيب B2 المدموج وأساس مجموعة الاختبارات الجديد. الحالة: Applied, Uncommitted. baseline: main عند 793a744b210d81230eadcdd2890038cdfc16bba4، وهو التزام دمج بأبوين 53f325a0716510fbbb432c996ced5c80db1d5e0f و3d806411f84ce74a3ab9be141c88e634f00a896c، Confirmed locally بـgit rev-list --parents -n 1 HEAD، والفارق 53f325a..HEAD ملفان و168 إضافة بلا حذف واحد. والفرع docs/contract-kaf-archive-move منشأ من main بإذن مالك قائم قبل أول تحرير. والشجرة المتتبَّعة نظيفة، وغير المتتبَّع tests/__pycache__/ وtools/__pycache__/ فقط، ولم يقع إنذار Stale Index False Positive.

النقل: العقد (ي) — المدى 11..35 — نُقل حرفيًا إلى ذيل الملف تحت تعليق حدّ الأرشيف بأمر مشروط بالبصمة وعدد البايتات لا بلصق يدوي، بلا حذف ولا تلخيص ولا إعادة صياغة، وهذه ثالث مرة تُطبَّق فيها قاعدة العقد الواحد بعد العقدين (ح) و(ط). Confirmed locally قبل النقل: الملف 1931 سطرًا و436385 بايتًا ومعرّفه 1e51430f6cda166c40a280fd3a3be02d09c45aca، وطول العقد 25 برمز خروج 0، ونافذة القراءة 36 سطرًا وعدّ العنوان فيها 1، وبصمة md5 للأسطر غير الفارغة مرتَّبةً 2993b3fd3286e3f4134bab605f67c862، وبصمة المدى المنقول b414e2d32d0eeffd45c21101b4cfc850، والأسطر بلا محرف الإرجاع صفر، والسطر 36 فارغ وتعليق الحدّ عند 37 بإصابة واحدة، وعدّ العنوان في الملف كله 10.

إصلاح العيب B2 أُنجز ودُمج، Confirmed locally في كل خطوة: تشديد QuietHandler وحده في tools/browser_baseline.py مع إبقاء واجهة root كما هي، بإضافة hidden_segment دالةً ساكنة ترفض أي مسار يحوي مقطعًا يبدأ بنقطة، وفحصٍ في send_head لمخرَج translate_path نسبةً إلى directory يردّ 404 عند الرفض، وتعطيلِ list_directory بردّ 404. سبعة وعشرون سطرًا مضافًا وصفر محذوف. والبنية بعد الإصلاح: 118 عنوان الصنف، و121-122 log_message كما كان، والكتلة الجديدة 124..149، وstart_server عند 152؛ وحارس الوحدة الرئيسة كان عند 415-416 قبل الإصلاح Confirmed locally وهو الآن عند 442-443 بحساب الإزاحة لا بقياس مباشر. والالتزام 3d806411f84ce74a3ab9be141c88e634f00a896c، ثم طلب الدمج #54 ودمج بالتزام دمج حقيقي، ثم مواءمة محلية بـff-only، ثم حذف الفرع fix/browser-baseline-serve-scope من الطرفين بـ-d.

أساس مجموعة الاختبارات الجديد، Confirmed locally على main عند 793a744 بأمر unittest discover على tests بنمط الملفات القياسي مع PYTHONDONTWRITEBYTECODE=1 ولا pytest: 272 اختبارًا بنتيجة OK في 5.976 ثانية بلا فشل ولا خطأ. والأساس السابق 256 فارتفع بستة عشر اختبارًا جديدة. والزمن قفز من 1.885 إلى نحو 5.9 ثانية، وهو أثر متوقَّع لثمانية اختبارات تنشئ خادمًا حيًّا، مسجَّل ولا يُعدّ عطلًا. وأي فشل يخالف 272 OK شرط توقف.

ملف الاختبار الجديد tests/test_browser_baseline_serve_scope.py، 141 سطرًا بنهايات CRLF، ستة عشر اختبارًا في صنفين: ثمانية نقية على hidden_segment بلا خادم ولا قرص، وثمانية على خادم حيّ من start_server على دليل مؤقت بسابقة parmaga-. ودليل أن الحارس يحرس Confirmed locally: تشغيل الستة عشر على الملف قبل الإصلاح أعطى أربعة إخفاقات وثمانية أخطاء، وعلى الملف بعده تمرّ كلها؛ ونوع الأخطاء لم يظهر في المخرَج الملصوق فالعدد وحده مقيس. فالاختبار ليس ساكتًا، ولا يُنسب نجاحه إلى سكوته.

وأُغلق بهذا سؤالٌ كان توقُّعًا بنيويًّا في العقد (ي): خدمة index.html لا تمرّ بمسار السرد، صار مقيسًا بالاختبار الحيّ، فتعطيل السرد لا يكسر الـharness. وشاهد المقارنة من CI منقول عن متصفح المالك لا مقيس: تشغيل Browser baseline على #54 أعطى BASELINE: PASS بلا إخفاق حاجب، وdom bytes 54379 وdom sha256 bbfecb2346b19f40a0eed5395a3703b1dc87a542822f5d5f72a1699c3a6ec527 وscreenshot 102635 بايتًا وsha 6e96baf1d1488079cce74e8f2200dc52b2ff0112fcd20d3df009bbfae223f76f، مطابقةً حرفيًّا لقيم التشغيل على #53 قبل الإصلاح، وM2 svg-refs-in-dom: PASS 22 refs فلم يُحجب أصل واحد في الشجرة الحقيقية.

قاعدة نهايات السطور، مصحَّحة بقياس: اتفاقية المستودع CRLF عامةً — verify_lesson.py 935 من 935، وtest_verify_lesson.py 703 من 703، وtest_lesson_ui_contract.py 752 من 752، وهذا الدفتر 1931 من 1931 — وملف السمات ثلاثة أسطر و153 بايتًا لا يحمل إلا استثناء svg بتعليق أن تطبيع نهايات السطور يُبطل بصمات SHA-256، فلا تطبيع مفروضًا على غيره. والشاذّ الوحيد المعروف tools/browser_baseline.py بـcr=0 خالص LF وينتهي بسطر مجرد بشهادة od -c. فالقاعدة العملية: تُقاس نهايات السطور من الملف المستهدَف نفسه قبل كل كتابة، ولا تُعمَّم قاعدة المشروع ولا قاعدة ملف مجاور؛ وكلّف تجاهلُ هذا جولةً كاملة حين حُقن CRLF في ملف LF فرفض الحارس المشروط الكتابة ولم يُكتب حرف. وكونُ أمر فحص الفراغات المعتمد أعمى عن CRLF مدسوس في ملف LF توقُّع غير مقيس، دلالةُ cr-at-eol ترجّحه ولم يُختبر لأن الملف الملوَّث لم يدخل الشجرة قط؛ فحارس نهايات السطور هو عدّ الأسطر الحاملة لمحرف الإرجاع في الملف المستهدَف وحده.

عرف عنوان الالتزام، Confirmed locally من الستة الأخيرة: المرصود 70 إلى 75 محرفًا. وعنوان التزام إصلاح B2 بلغ 103 محارف فخالف العرف، ولم يُصحَّح بـamend عمدًا ليبقى الأثر مقروءًا، وهو مسجَّل هنا لا مخفيّ.

عرف ملفات الاختبار: لا ملف تهيئة في tests، صار Confirmed locally بـls -a بعد أن كان Reported. والملفات خمسة الآن: test_install_promotion_contract.py وtest_lesson_board_contract.py وtest_lesson_ui_contract.py وtest_verify_lesson.py وtest_browser_baseline_serve_scope.py، وكلها إلا الأخير أكبر من 120 سطرًا فلا يُقرأ منها ملف كامل. ونمط استيراد وحدة من tools يُتبع حرفيًّا ولا يُخترع غيره، ويجعله آمنًا أن الوحدة المستوردة تحمل حارس الوحدة الرئيسة فلا يشتغل الـharness بمجرد الاستيراد، ويُتحقق من نظير هذا الحارس في أي أداة تُستورد.

وثمن إصلاح B2 يُعاد تسجيله لا يُخفى: هو قائمة منع لا قائمة سماح، فلا يحمي من ملف مكشوف لا يبدأ اسمه بنقطة. والبديل الأقوى عزلًا، وهو خدمة دليل مؤقت خارج الشجرة بقائمة سماح، مؤجَّل إلى عيب لاحق مستقل بنطاقه وإذنه.

النطاق: ملف واحد لا ثانٍ في هذه المرحلة، هو هذا الدفتر. لا كود ولا اختبارات ولا workflows ولا ADR ولا بروتوكولات، ولا يُخلط تحرير الدفتر بتحرير الكود في فرع واحد. ولم يُحرَّر نص تحت حدّ الأرشيف ولم يُنقل منه سطر إلى هنا؛ والنقل كان إليه وهو مأذون بالقاعدة.

Unknown ولا يوصف بغيره: حالة CI على 793a744، فلم تُلصق نتيجة أي تشغيل على main بعد الدمج ولم تُشغَّل CI محليًا قط؛ وفحوص طلب الدمج #54 منقولة عن متصفح المالك لا مقيسة؛ وسببُ تغيّر pdf sha256 من 1745f4db إلى c40466c7 مع تطابق عدد البايتات 995125، والبند artifact only غير حاجب، والفارق قد يكون بين تشغيلين لا بين إصلاح وعدمه، فلا يُبنى عليه شيء ولا يُدّعى إغلاقه. والعيوب المسجَّلة F1-F3 وR-S5 وR-S6 وR-S8 وB1 وB3-B5 وW1-W3 وBW1-BW5 وP1 وV1-V3 وH1-H4 وC1-C4 قائمة بلا إصلاح وكلها Reported لم يُقَس منها شيء، وسندها القسم المؤرَّخ «مراجعة كود مستقلة ومصالحة توثيقية — 2026-09-18» في الأرشيف، وB2 وحده قِيس وأُصلح ودُمج.

الخطوة التالية الواحدة: stage والتزام هذا الملف بمسار صريح على هذا الفرع، ثم طلب دمج عنوانه نصّ رسالة الالتزام، ثم دمج بإنشاء التزام دمج لا squash ولا rebase، ثم مواءمة محلية بـff-only، ثم حذف الفرع من الطرفين بـ-d لا -D مشروطًا بوجود مرجعه البعيد. وبعده تُفتح العيوب واحدًا واحدًا بنطاق مستقل وإذن مالك صريح بحسب قراره المسجَّل، ومرشّح توثيقي أخفض إلحاحًا هو PROJECT_VISION.md وسؤاله المفتوح الوحيد هل يذكر القسم 13 دفترَ الأدلة في ترتيب مصادر الحقيقة.

شروط التوقف: فرع غير docs/contract-kaf-archive-move قبل الدمج وغير main بعده، أو HEAD يخالف 793a744 قبل الالتزام، أو معرّف كائن يخالف المسجَّل، أو شجرة غير نظيفة بعد استبعاد Stale Index False Positive، أو تغيير متتبَّع خارج هذا الملف، أو طلب تعديل نص تحت حدّ الأرشيف، أو تعذر صياغة FIND حرفي فريد، أو مخرَج القراءة لا يعطي 1 بالضبط بعدّ العنوان في بداية السطر، أو فشل في مجموعة الاختبارات يخالف أساس 272 اختبارًا بنتيجة OK.

### عقد التسليم النشط — 2026-09-20 (ل) — تصحيح حالة العقد (ك) ونقله إلى الأرشيف وتقييد إصلاح BW1 المدموج

تصحيح حالة العقد (ك): قيّد baseline عند 793a744b210d81230eadcdd2890038cdfc16bba4 وأعلن الحالة Applied, Uncommitted، والصواب أن تعديله التُزم بـ755d7f5d0283447fdc64c5e695dcfcf3a3c6a46a ودُمج بطلب الدمج #55 في التزام الدمج 7903d16e5eb491523f3d336258c65a8d3f8d9c5b فصارت حالته Merged, Committed. وهذا التقادم بنيوي متوقَّع لا عطل: العقد يُكتب قبل الالتزام فيسجّل حاله ساعتئذ، فيصحّحه العقد التالي. والعقد (ك) سجل لوقته لا يُحرَّر، والتصحيح مثبَّت هنا.

دفتر التسليم

المرحلة الحالية: تقييد إصلاح العيب BW1 المدموج، مع تصحيح حالة العقد (ك) ونقله إلى الأرشيف.

الحالة: Applied, Uncommitted — تعديل الدفتر معتمد محليًّا بلا التزام بعد.

baseline: main عند f9497787d40bf5aef501e6a89a98d055ab10d4bc — التزام دمج طلب الدمج #56 بأبوين 7903d16e5eb491523f3d336258c65a8d3f8d9c5b وd33c85c24f7bcef6ea21f325bfa6cd823b511acd، Confirmed locally بـgit rev-list --parents -n 1 HEAD.

الفرع: docs/contract-lam-archive-move عند f949778 ومطابق لـmain، منشأ بإذن مالك قائم قبل أول تحرير.

الشجرة المتتبَّعة: نظيفة قبل هذا التحرير، وغير المتتبَّع tests/__pycache__/ وtools/__pycache__/ فقط، ولم يدخل منهما شيء الفهرس.

الملفات المعدَّلة: هذا الدفتر وحده، لا ثانيَ له في هذه المرحلة.

إصلاح BW1 المدموج: الالتزام d33c85c24f7bcef6ea21f325bfa6cd823b511acd غيّر ملفين — سطران مضافان في .github/workflows/browser-baseline.yml وملف tests/test_workflow_checkout_contract.py جديدًا — بـ135 إضافة وصفر حذف، Confirmed locally بفارق المدى 7903d16..f949778، ومعرّف كائن الدفتر لم يتغيّر بينهما فلم يمسّه ذلك الالتزام.

أساس المجموعة: 282 اختبارًا بنتيجة OK في 6.115 ثانية، Confirmed locally على f949778، مرتفعًا عن 272 مع دخول ملف اختبار عقد الـworkflow، وهو الأساس النافذ الآن.

قاعدة العقد الواحد: هذا رابع تطبيق لها بعد (ح) و(ط) و(ي)، ويُنقل به العقد (ك) حرفيًّا إلى ما تحت تعليق حدّ الأرشيف بلا حذف ولا تلخيص، وحرفيةُ النقل مثبتة ببصمة المدى قبله وبعده وببصمة الاحتواء.

عرف عنوان الالتزام: عنوان العقد (ك) بلغ 75 محرفًا فوقع في المرصود 70..75، وعنوان إصلاح B2 بلغ 103 فخالفه ولم يُصحَّح بـamend عمدًا ليبقى الأثر مقروءًا.

ثمن إصلاح B2 قائم ويُعاد تسجيله: الحارس قائمة منع لا قائمة سماح، فلا يحمي من ملف مكشوف لا يبدأ اسمه بنقطة، والبديل الأقوى عزلًا وهو خدمة دليل مؤقت خارج الشجرة بقائمة سماح مؤجَّل إلى عيب لاحق مستقل.

أثر مسجَّل لا يُخفى: مسوَّدة غير ملتزَمة من جولة سابقة نسبت التزام العقد (ك) إلى d33c85c ودمجه إلى طلب الدمج #56 خلافًا لسجل Git، وحملت عيبين بنيويين هما سقوط السطر الفارغ قبل تعليق حدّ الأرشيف وسطر فارغ زائد في نهاية الملف كشفه فحص الفراغات برسالة new blank line at EOF. أُلغيت المسوَّدة، واستُعيد الملف من HEAD بمعرّف كائن مطابق، وأُعيد البناء بالوصفة المجرَّبة، ولم يدخل شيء من ذلك أيَّ التزام.

Unknown ولا يوصف بغيره: حالة CI على f949778، وفحوص #55 و#56 منقولة عن المتصفح لا مقيسة، وسبب تغيّر pdf sha256 عبر التشغيلات — 1745f4db في #53 وc40466c7 في #54 وfca8d71b في #55 منقولة عن المالك، و8a1e47f5 في #56 مقيَّدة في مسوَّدة الجولة السابقة ولم تُعرض نصًّا في هذه الجلسة — مع تطابق dom وscreenshot حرفيًّا وثبات عدد بايتات الـPDF عند 995125، وهو ترجيح قويّ لاحتميّة داخلية في الـPDF لا إغلاق له، والبند artifact only غير حاجب.

النطاق: ملف واحد هو هذا الدفتر، لا كود ولا workflows ولا اختبارات.

الانحرافات: لا انحراف.

الخطوة التالية الواحدة: stage بمسار صريح والتزام هذا الملف على هذا الفرع، ثم طلب دمج عنوانه نصّ رسالة الالتزام، ثم دمج بإنشاء التزام دمج، ثم مواءمة محلية بـff-only، ثم حذف الفرع من الطرفين بـ-d.

شروط التوقف: فرع غير docs/contract-lam-archive-move قبل الدمج، أو HEAD يخالف f949778 قبل الدمج بفارق لا يفسّره الفرز، أو معرّف كائن يخالف المسجَّل، أو تغيير متتبَّع خارج هذا الملف، أو طلب تعديل نص تحت حدّ الأرشيف، أو فشل في مجموعة الاختبارات يخالف أساس 282 OK.

### عقد التسليم النشط — 2026-09-20 (م) — تصحيح حالة العقد (ل) ونقله إلى الأرشيف وتقييد دمج توثيق §13 وREADME

تصحيح حالة العقد (ل): قيّد baseline عند f9497787d40bf5aef501e6a89a98d055ab10d4bc وأعلن الحالة Applied, Uncommitted، والصواب أن تعديله التُزم بـade095368cef20d48333777c3df7aac1d46a960d ودُمج بطلب الدمج #57 في التزام الدمج 0224ef2f031edac63b10de84bea5c0f77b101b8c فصارت حالته Merged, Committed. وهذا التقادم بنيوي متوقَّع لا عطل: العقد يُكتب قبل الالتزام فيسجّل حاله ساعتئذ، فيصحّحه العقد التالي. والعقد (ل) سجل لوقته لا يُحرَّر، والتصحيح مثبَّت هنا.

دفتر التسليم

المرحلة الحالية: تقييد دمج توثيق §13 وREADME المدموج بـ#58، مع تصحيح حالة العقد (ل) ونقله إلى الأرشيف.

الحالة: Applied, Uncommitted — تعديل الدفتر معتمد محليًّا بلا التزام بعد.

baseline: main عند a1c01771196fc1a38438655b2ab6a7b503b5e4ae — التزام دمج طلب الدمج #58 بأبوين 0224ef2f031edac63b10de84bea5c0f77b101b8c و159468b8b4a7cb777a40a2a0b81c256637702005، Confirmed locally بـgit rev-list --parents -n 1 HEAD.

الفرع: docs/contract-mim-archive-move عند a1c0177 ومطابق لـmain، منشأ بإذن مالك قائم قبل أول تحرير.

الشجرة المتتبَّعة: نظيفة قبل هذا التحرير، وغير المتتبَّع tests/__pycache__/ وtools/__pycache__/ فقط، ولم يدخل منهما شيء الفهرس.

الملفات المعدَّلة: هذا الدفتر وحده، لا ثانيَ له في هذه المرحلة.

توثيق §13 وREADME المدموج: الالتزام 159468b8b4a7cb777a40a2a0b81c256637702005 غيّر ملفين في الجذر — PROJECT_VISION.md وREADME.md — بـ11 إضافة و8 حذفًا، الصافي +3، Confirmed locally بفرق المدى 0224ef2..a1c0177. §13 صُحّحت مسارات البروتوكولَين من الاسم المجرَّد إلى المسار الكامل docs/ai/، وأُدرج دفتر الأدلة بندًا مستقلًّا في المرتبة 5 وأُعيد ترقيم ما بعده. README أضاف ملفَي اختبار غائبَين إلى شجرة tests/، وصحّح عدد الاختبارات من 256 في أربعة ملفات إلى 282 في ستة، وحذف نفي «ولا توجد لها اختبارات» عن browser_baseline لأنه كاذب مقيسًا، ووسّع سرد ملفات الاختبار بالاسمين الجديدين. CI على a1c0177 لـverify-lessons.yml: success (Reported by owner بـURL، لا Confirmed locally)، وbrowser-baseline.yml لا يعمل على main بحكم تصميمه فلا حالة له.

أساس المجموعة: 282 اختبارًا بنتيجة OK في 6.105 ثانية، Confirmed locally على 0224ef2، ولم تتغيّر بعده إذ إن #58 توثيق خالص لا يمسّ tests/.

قاعدة العقد الواحد: هذا خامس تطبيق لها بعد (ح) و(ط) و(ي) و(ك)، ويُنقل به العقد (ل) حرفيًّا إلى ما تحت تعليق حدّ الأرشيف بلا حذف ولا تلخيص، وحرفيةُ النقل مثبتة ببصمة المدى قبله وبعده وببصمة الاحتواء.

عرف عنوان الالتزام: عنوان العقد (ك) بلغ 75 محرفًا فوقع في المرصود 70..75، وعنوان إصلاح B2 بلغ 103 فخالفه ولم يُصحَّح بـamend عمدًا ليبقى الأثر مقروءًا، وعنوان توثيق §13 وREADME بلغ 72 فوقع في العرف، وعنوان العقد (م) الحالي 75 أيضًا.

ثمن إصلاح B2 قائم ويُعاد تسجيله: الحارس قائمة منع لا قائمة سماح، فلا يحمي من ملف مكشوف لا يبدأ اسمه بنقطة، والبديل الأقوى عزلًا وهو خدمة دليل مؤقت خارج الشجرة بقائمة سماح مؤجَّل إلى عيب لاحق مستقل.

درس قياس مسجَّل: عند التحقق بعد تعديل يُغيّر عدد الأسطر، يُعتمد grep -n لا sed -n بأرقام مُثبَّتة سلفًا؛ فقد أضاف توثيق README سطرين في شجرة tests/ فتزحزح كل ما بعدها، وأعطى sed -n '150p' سطرًا فارغًا بدل السطر المقصود، بينما أثبتت grep -c المضمون سليمًا.

Unknown ولا يوصف بغيره: حالة CI على f949778 و0224ef2 و159468b وa1c0177 غير مقيسة، وفحوص #55 و#56 و#57 و#58 منقولة عن المتصفح لا مقيسة، وسبب تغيّر pdf sha256 عبر التشغيلات — 1745f4db في #53 وc40466c7 في #54 وfca8d71b في #55 و8a1e47f5 في #56 و9af46243 في #58 — مع تطابق dom وscreenshot في كل تشغيل وثبات عدد بايتات الـPDF عند 995125، وهو ترجيح قويّ لاحتميّة داخلية في الـPDF لا إغلاق له، والبند artifact only غير حاجب.

النطاق: ملف واحد هو هذا الدفتر، لا كود ولا workflows ولا اختبارات.

الانحرافات: لا انحراف.

الخطوة التالية الواحدة: stage بمسار صريح والتزام هذا الملف على هذا الفرع، ثم طلب دمج عنوانه نصّ رسالة الالتزام، ثم دمج بإنشاء التزام دمج، ثم مواءمة محلية بـff-only، ثم حذف الفرع من الطرفين بـ-d.

شروط التوقف: فرع غير docs/contract-mim-archive-move قبل الدمج، أو HEAD يخالف a1c0177 قبل الدمج بفارق لا يفسّره الفرز، أو معرّف كائن يخالف المسجَّل، أو تغيير متتبَّع خارج هذا الملف، أو طلب تعديل نص تحت حدّ الأرشيف، أو فشل في مجموعة الاختبارات يخالف أساس 282 OK.

### عقد التسليم النشط — 2026-09-21 (ن) — تصحيح حالة العقد (م) ونقله إلى الأرشيف وتقييد إصلاح F1 و F3 المدموج بـ#61

تصحيح حالة العقد (م): قيّد baseline عند a1c01771196fc1a38438655b2ab6a7b503b5e4ae وأعلن الحالة Applied, Uncommitted، والصواب أن تعديله التُزم بـ260d418 ودُمج بطلب الدمج #59 في التزام الدمج a2dbb98765430868747ac7ecc9649c1ce75c3608 فصارت حالته Merged, Committed، ثم تجاوزه #60 فصارت main عند 1aa0404a7c924a99949e2f7a0a1d6aaa0d2ab3a8، ثم نُفِّذ إصلاح F1 و F3 ودُمجا بـ#61 فصارت main عند 990eae8194979de0919113a34682ecc806af27be. وهذا التقادم بنيوي متوقَّع لا عطل: العقد يُكتب قبل الالتزام فيسجّل حاله ساعتئذ، فيصحّحه العقد التالي. والعقد (م) سجل لوقته لا يُحرَّر، والتصحيح مثبَّت هنا.

دفتر التسليم

المرحلة الحالية: تقييد إصلاح F1 و F3 في assets/js/lesson-board.js المدموج بـ#61، مع تصحيح حالة العقد (م) ونقله إلى الأرشيف.

الحالة: Applied, Uncommitted — تعديل الدفتر معتمد محليًّا بلا التزام بعد.

baseline: main عند 990eae8194979de0919113a34682ecc806af27be — التزام دمج طلب الدمج #61 بأبوين 1aa0404a7c924a99949e2f7a0a1d6aaa0d2ab3a8 و937f3731afe72a51698326115243640a8ef0d1c9، Confirmed locally بـgit rev-list --parents -n 1 HEAD.

الفرع: docs/contract-nun-archive-move عند 990eae8 ومطابق لـmain، منشأ بإذن مالك قائم قبل أول تحرير.

الشجرة المتتبَّعة: نظيفة قبل هذا التحرير، وغير المتتبَّع tests/__pycache__/ وtools/__pycache__/ فقط، ولم يدخل منهما شيء الفهرس.

الملفات المعدَّلة: هذا الدفتر وحده، لا ثانيَ له في هذه المرحلة.

إصلاح F1 و F3 المدموج بـ#61: الالتزام 937f3731afe72a51698326115243640a8ef0d1c9 بطول 74 محرفًا في العرف 70..75. F1 استبدل ست قراءات activeMode الحيّة بـstrokeMode الثابت في الضربة النشطة: 277 و286 في finishActiveStroke، و510 في ذيل onPointerDown، و530 في onPointerMove، و564 و570 في finishStroke. مخالفة ADR-0022 D9 كانت قائمة: الضربة تثبت strokeMode عند البداية في سطر 499 لكن المسارات اللاحقة كانت تقرأ activeMode المتغيّر، فأزرار الأدوات التي تنادي setMode بلا حارس أثناء ضربة نشطة كانت تُفسد هوية الضربة. وF3 أضاف limitReached إلى حارس الدخول في clearAll سطر 614، إذ كان يسجّل أمرًا بلا فحص فيتجاوز MAX_STROKES عبر تكرار Clear. وقراءتان لم تُمسّا: سطر 477 في canStartPointer قبل بدء الضربة، وسطر 499 التثبيت نفسه. ولم يُلمس setMode لأنه يحدّث activeMode لمصلحة الضربة التالية. ملفان فقط تغيّرا: assets/js/lesson-board.js بسبعة تعديلات سطر-بسطر وصفر تغيير في عدد الأسطر — 801 سطرًا و24342 إلى 24360 بايتًا وcr=801 — وtests/test_lesson_board_contract.py بخمسة وخمسين إضافة — 908 إلى 963 سطرًا وcr=963 — تحمل اختبارين جديدين بنمط F2: test_d9_mode_is_locked_after_stroke_starts وtest_clear_all_respects_the_undo_limit. وdiff --check أعطى exit=0، والفهرس نظيف قبل الـstage.

أساس المجموعة: 285 اختبارًا بنتيجة OK في 6.202 ثانية، Confirmed locally على 990eae8 — 283 قبل F1 و F3 زائد اختباران جديدان. وهذا أساسك القادم: أي فشل يخالف 285 OK شرطُ توقف.

قاعدة العقد الواحد: هذا سابع تطبيق لها بعد (ح) و(ط) و(ي) و(ك) و(ل) و(م)، ويُنقل به العقد (م) حرفيًّا إلى ما تحت تعليق حدّ الأرشيف بلا حذف ولا تلخيص، وحرفيةُ النقل مثبتة ببصمة المدى قبله وبعده وببصمة الاحتواء. بصمة العقد (م) في نطاق 11..49 قبله: 9045616c3c5b5e132945c8c8b485c1c4 بطول 39 سطرًا و6315 بايتًا.

عرف عنوان الالتزام: عنوان F1 و F3 بلغ 74 محرفًا فوقع في المرصود 70..75، وعنوان F2 72، وعنوان B2 103 خالف العرف ولم يُصحَّح بـamend عمدًا ليبقى الأثر مقروءًا، وعنوان العقد (م) 75.

ثمن إصلاح B2 قائم ويُعاد تسجيله: الحارس قائمة منع لا قائمة سماح، فلا يحمي من ملف مكشوف لا يبدأ اسمه بنقطة، والبديل الأقوى عزلًا وهو خدمة دليل مؤقت خارج الشجرة بقائمة سماح مؤجَّل إلى عيب لاحق مستقل.

درس قياس مسجَّل: في جلسة F2 وقع خطآن في التوقّع الرقمي — زائد اثنين بدل زائد ثلاثة في الأسطر، و810 بدل 818 في الموضع — وفي جلسة F1 و F3 أصاب التوقّع بدقة: 963 سطرًا و74 محرفًا و285 OK. الفرق مقيس: كل FIND في هذه الجلسة صيغ من repr مقيس لا من حساب، فلم ينزلق رقم. القاعدة المعزَّزة: بعد أي إضافة أسطر، اقبل موضعًا مُقاسًا لا محسوبًا، واكتب كل FIND من مخرَج حرفيّ لا من ذاكرة.

Unknown ولا يوصف بغيره: سلوك activeMode أثناء ضربة نشطة في متصفح حقيقي لم يُقَس — الإصلاح بنيويّ مقيس بنيويًّا فقط. وسلوك clearAll عند بلوغ حدّ التراجع: الإصلاح يجعل الحارس صامتًا كما هو نمط canStartPointer، وهل يحتاج المستخدم تنبيهًا؟ قرار UX مستقبلي خارج نطاق F3. وحالة CI على 990eae8 لـverify-lessons.yml مقيَّدة بأداة parmaga-ci المحلية — Run 35540504779 وevent push وconclusion success — وهي قراءة لِـفعل بعيد لا Confirmed locally، ولم تُشغَّل CI محليًّا قط. وسبب تغيّر pdf sha256 عبر التشغيلات قائم — 1745f4db في 53، c40466c7 في 54، fca8d71b في 55، 8a1e47f5 في 56، 9af46243 في 58، c1251c0a في 60 — مع ثبات عدد البايتات عند 995125، والبند artifact only غير حاجب. وفي 60 ظهر dom sha256 وscreenshot sha256 غير متطابقين — bbfecb23 و6e96baf1 — خلافًا لما قيل سابقًا إنهما متطابقان في كل تشغيل، وهو Unknown جديد: هل هما مستقران عبر التشغيلات؟ قياسه يحتاج مخرَجات تشغيلات متعددة مقارنة.

النطاق: ملف واحد هو هذا الدفتر، لا كود ولا workflows ولا اختبارات.

الانحرافات: لا انحراف.

الخطوة التالية الواحدة: stage بمسار صريح والتزام هذا الملف على هذا الفرع، ثم طلب دمج عنوانه نصّ رسالة الالتزام، ثم دمج بإنشاء التزام دمج، ثم مواءمة محلية بـff-only، ثم حذف الفرع من الطرفين بـd.

شروط التوقف: فرع غير docs/contract-nun-archive-move قبل الدمج، أو HEAD يخالف 990eae8 قبل الدمج بفارق لا يفسّره الفرز، أو معرّف كائن يخالف المسجَّل، أو تغيير متتبَّع خارج هذا الملف، أو طلب تعديل نص تحت حدّ الأرشيف، أو فشل في مجموعة الاختبارات يخالف أساس 285 OK.

### عقد التسليم النشط — 2026-09-21 (س) — تصحيح حالة العقد (ن) ونقله إلى الأرشيف وتقييد إصلاح R-S8 المدموج بـ#63

تصحيح حالة العقد (ن): قيّد baseline عند 990eae8194979de0919113a34682ecc806af27be وأعلن الحالة Applied, Uncommitted، والصواب أن تعديله التُزم بـ811a7dd904775d3ed507763bbc6d084adf8efc4d ودُمج بطلب الدمج #62 في التزام الدمج 0d2a89fd2c56617360278407802af1476737a814 بأبوين 990eae8 و811a7dd، فصارت حالته Merged, Committed، ثم تجاوزه #63 فصارت main عند 220d71905a2280652011df00463473113de389a0. وهذا التقادم بنيوي متوقَّع لا عطل: العقد يُكتب قبل الالتزام فيسجّل حاله ساعتئذ، فيصحّحه العقد التالي. والعقد (ن) سجل لوقته لا يُحرَّر، والتصحيح مثبَّت هنا.

دفتر التسليم

المرحلة الحالية: تقييد إصلاح R-S8 في tools/verify_lesson.py المدموج بـ#63، مع تصحيح حالة العقد (ن) ونقله إلى الأرشيف.

الحالة: Applied, Uncommitted — تعديل الدفتر معتمد محليًّا بلا التزام بعد.

baseline: main عند 220d71905a2280652011df00463473113de389a0 — التزام دمج طلب الدمج #63 بأبوين 0d2a89fd2c56617360278407802af1476737a814 وc5cb6c2345b1cba9802bd82d1d30353627413816، Confirmed locally بـgit rev-list --parents -n 1 HEAD.

الفرع: docs/contract-seen-archive-move عند 220d719 ومطابق لـmain، منشأ بإذن مالك قائم قبل أول تحرير.

الشجرة المتتبَّعة: نظيفة قبل هذا التحرير، وغير المتتبَّع tests/__pycache__/ وtools/__pycache__/ فقط، ولم يدخل منهما شيء الفهرس.

الملفات المعدَّلة: هذا الدفتر وحده، لا ثانيَ له في هذه المرحلة.

إصلاح R-S8 المدموج بـ#63: الالتزام c5cb6c2345b1cba9802bd82d1d30353627413816 بطول 73 محرفًا في العرف 70..75. العيب: داخل verify_page_asset مسارَان يقرآن نفس raw — السطر 515 ElementTree.fromstring(raw) يحترم BOM وإعلان الترميز، والسطر 552 raw.decode("utf-8", "replace") يفرض utf-8 باستبدال صامت، والماسح الأمني يعمل على text من المسار الثاني وحده، فـSVG بترميز UTF-16 يحمل script يُقرأ صحيحًا من الشجرة ويظهر مشوَّهًا للماسح فيمرّ PASS كاذبًا. الإصلاح: فحص NUL أولًا (b"\x00" in raw) لأن XML 1.0 يحرم U+0000 أصلًا، ثم try/except حول raw.decode("utf-8") بلا errors=، مع report.add بحقل "encoding" ورسالة موحَّدة "asset bytes are not valid UTF-8 text" في الحالتين. أثر على الأصول الـ22 الحالية: صفر انحدار لأن b"\x00" كاذب وdecode ينجح. ملفان فقط تغيّرا: tools/verify_lesson.py بـ11 إضافة وحذفين — 935 إلى 944 سطرًا و32820 إلى 33153 بايتًا وcr=944 — وtests/test_verify_lesson.py بـ13 إضافة وصفر حذف — 703 إلى 716 سطرًا و29200 إلى 29820 بايتًا وcr=716 — تحمل اختبارًا جديدًا test_utf16_encoded_script_is_rejected. وdiff --check أعطى exit=0، والفهرس نظيف قبل الـstage.

أساس المجموعة: 286 اختبارًا بنتيجة OK في 5.430 ثانية، Confirmed locally على 220d719 — 285 قبل R-S8 زائد اختبار جديد. وهذا أساسك القادم: أي فشل يخالف 286 OK شرطُ توقف.

دليل العيب المُثبت: أُعيدت الأداة إلى نسخة HEAD مؤقتًا (409d9f772f6ffc32a4d35abd8a34cc3393bf9fb5) وشُغِّل الاختبار الجديد وحده، فأعطى RESULT: PASS (0 errors) لـSVG بترميز UTF-16 يحمل script — أي أن الأداة قبل الإصلاح قَبِلت ثغرة أمنية بـPASS نظيف. ثم أُعيدت النسخة الجديدة (ef039cc7a76c56cbf940b763f86b001e2b203d87) ومرّ الاختبار. هذا الفرق بين اختبار regression شكلي واختبار كاشف ثغرة موثَّق بمخرَج.

قاعدة العقد الواحد: هذا ثامن تطبيق لها بعد (ح) و(ط) و(ي) و(ك) و(ل) و(م) و(ن)، ويُنقل به العقد (ن) حرفيًّا إلى ما تحت تعليق حدّ الأرشيف بلا حذف ولا تلخيص، وحرفيةُ النقل مثبتة ببصمة المدى قبله وبعده وببصمة الاحتواء. بصمة العقد (ن) في نطاق 11..49 قبله: 6523e9065e1f57842e8320dd1f17b474 (stripped+sorted) بطول 39 سطرًا و8172 بايتًا، وraw md5 له: af0f0084579bb093b7ccc9e17eb60442. وبصمة الاحتواء الكاملة قبل التركيب وبعده: تُقاس في هذا الأمر.

عرف عنوان الالتزام: عنوان R-S8 بلغ 73 محرفًا فوقع في المرصود 70..75، وعنوان F1 و F3 74، وعنوان F2 72، وعنوان العقد (ن) 75، وعنوان العقد (م) 75، وعنوان B2 103 خالف العرف ولم يُصحَّح بـamend عمدًا ليبقى الأثر مقروءًا.

ثمن إصلاح B2 قائم ويُعاد تسجيله: الحارس قائمة منع لا قائمة سماح، فلا يحمي من ملف مكشوف لا يبدأ اسمه بنقطة، والبديل الأقوى عزلًا وهو خدمة دليل مؤقت خارج الشجرة بقائمة سماح مؤجَّل إلى عيب لاحق مستقل.

درس قياس جديد من جلسة R-S8: الإصلاح الأول الذي صيغ — raw.decode("utf-8") داخل try/except بلا فحص NUL — كان لا يُغلق الثغرة، لأن UTF-16LE يفكّ بنجاح تحت utf-8 (كل حرف ASCII يُخزَّن كـXX 00، و0x00 بايت UTF-8 صالح = U+0000)، فينتج نص مشوَّه بـNUL داخلي لا يطابق أنماط script. الإصلاح الصحيح: فحص NUL أولًا قبل فكّ الترميز، لأن XML 1.0 يحرم U+0000 أصلًا. القاعدة المعزَّزة: عند إصلاح عيب ترميز، افحص البايتات الخام للعلامات القاطعة (BOM، NUL) قبل الاستعانة بسلوك decoder.

Unknown محدَّث: التناقض الموثَّق في #60 حول dom sha256 وscreenshot sha256 — أنهما غير متطابقين خلافًا لما قيل سابقًا — حُسِم في تشغيل #63 (Run 35543014287): dom sha256 = bbfecb2346b19f40a0eed5395a3703b1dc87a542822f5d5f72a1699c3a6ec527، وscreenshot sha256 = 6e96baf1d1488079cce74e8f2200dc52b2ff0112fcd20d3df009bbfae223f76f، وهما بالضبط نفسا #60. الادّعاء السابق «إنهما متطابقان في كل تشغيل» كان صحيحًا في جانبه — يعني استقرارهما عبر التشغيلات لا تطابقهما مع بعضهما. أمّا pdf sha256 فيبقى غير مستقرّ: d1e70a2447c4ab56da0cb4545e9036a4b2040b3e73b775869c2e3a971921e4c5 في #63، مقارنة بـc1251c0a في #60، مع ثبات عدد البايتات عند 995125. والبند artifact only غير حاجب. وفي #63 نجح فحصا PR، وverify-lessons.yml على 220d719 أعطى success (Run 35543139425، event push).

النطاق: ملف واحد هو هذا الدفتر، لا كود ولا workflows ولا اختبارات.

الانحرافات: لا انحراف.

الخطوة التالية الواحدة: stage بمسار صريح والتزام هذا الملف على هذا الفرع، ثم طلب دمج عنوانه نصّ رسالة الالتزام، ثم دمج بإنشاء التزام دمج، ثم مواءمة محلية بـff-only، ثم حذف الفرع من الطرفين بـd.

شروط التوقف: فرع غير docs/contract-seen-archive-move قبل الدمج، أو HEAD يخالف 220d719 قبل الدمج بفارق لا يفسّره الفرز، أو معرّف كائن يخالف المسجَّل، أو تغيير متتبَّع خارج هذا الملف، أو طلب تعديل نص تحت حدّ الأرشيف، أو فشل في مجموعة الاختبارات يخالف أساس 286 OK.

### عقد التسليم النشط — 2026-09-21 (ع) — تصحيح حالة العقد (س) ونقله إلى الأرشيف وتقييد إصلاح B1 المدموج بـ#65

تصحيح حالة العقد (س): قيّد baseline عند 220d71905a2280652011df00463473113de389a0 وأعلن الحالة Applied, Uncommitted، والصواب أن تعديله التُزم بـ34b90f528ddb979cbf44714b48c50adf198a08d6 ودُمج بطلب الدمج #64 في التزام الدمج 341f9a9fe8d43b8339d6830ee654de80089bd9d9 بأبوين 220d719 و34b90f5، فصارت حالته Merged, Committed ثم صار main بعد #65 عند 81c3f9e748cb5178a431402adad0c9355828a31a. وهذا التقادم بنيوي متوقَّع لا عطل، والعقد (س) سجل لوقته لا يُحرَّر، والتصحيح مثبَّت هنا.

الانحراف البنيوي في العقد (س): نصّه يقول «الفرع منشأ بإذن مالك قائم قبل أول تحرير»، والواقع أن فرع docs/contract-seen-archive-move أُنشئ بعد الكتابة في آخر لحظة. النصّ لم يُحرَّر بـamend عمدًا، والتزامه 34b90f5 سليم في الشجرة والتاريخ والده 220d719، والخطأ في سرد العقد لا في تنفيذه. يُقيَّد هنا ولا يُكرر.

دفتر التسليم

المرحلة الحالية: تقييد إصلاح B1 المدموج بـ#65 في هذا العقد، مع تصحيح حالة العقد (س) ونقله إلى الأرشيف.

الحالة: Applied, Uncommitted — تعديل الدفتر معتمد محليًّا بلا التزام بعد.

baseline: main عند 81c3f9e748cb5178a431402adad0c9355828a31a — التزام دمج طلب الدمج #65 بأبوين 341f9a9fe8d43b8339d6830ee654de80089bd9d9 و2d7388c74e69858b23a0ef3e9cf03ea04597d6a0، Confirmed locally بـgit rev-list --parents -n 1 HEAD.

الفرع: docs/contract-ain-archive-move عند 81c3f9e ومطابق لـmain، منشأ بإذن مالك قائم قبل أول تحرير.

الشجرة المتتبَّعة: نظيفة قبل هذا التحرير، وغير المتتبَّع tests/__pycache__/ وtools/__pycache__/ فقط، ولم يدخل منهما شيء الفهرس.

الملفات المعدَّلة: هذا الدفتر وحده، لا ثانيَ له في هذه المرحلة.

إصلاح B1 المدموج بـ#65: الالتزام 2d7388c74e69858b23a0ef3e9cf03ea04597d6a0 بطول 72 محرفًا في العرف 70..76. العيب المعرَّف في القسم المؤرَّخ «مراجعة كود مستقلة ومصالحة توثيقية — 2026-09-18»: داخل tools/browser_baseline.py كان main() يُنشئ مجلدًا مؤقتًا بـtempfile.mkdtemp عند السطر 299 لمزنة المتصفح ولا ينظّفه أبدًا، وfinally عند السطر 421 كان يوقف httpd ويغلق المقبس فقط، وshutil لم يكن مستوردًا والسطر 75 تعليق على shutil.which لا استيراد. الإصلاح: إضافة import shutil أبجديًّا بين re وsubprocess، وإضافة shutil.rmtree(profile_root, ignore_errors=True) داخل finally بعد server_close. ملفان فقط تغيّرا: tools/browser_baseline.py بإضافتَين وصفر حذف — 443 إلى 445 سطرًا و15496 إلى 15566 بايتًا وcr=0 محفوظ — وtests/test_browser_baseline_serve_scope.py بأربع عشرة إضافة وصفر حذف — 141 إلى 155 سطرًا وcr=155 محفوظ — تحمل اختبارًا جديدًا test_main_removes_profile_root في صنف ProfileCleanupTests. وdiff --check أعطى exit=0، والفهرس نظيف قبل الـstage، و__pycache__ لم يدخل لأن الـstage بمسارات صريحة.

دليل العيب المُثبت: أُعيدت الأداة إلى نسخة HEAD مؤقتًا 553fb89e8f49b3dba726fb9ed0ef1a0dd0def1dc وشُغِّل الاختبار الجديد وحده، فأعطى FAIL — AssertionError: shutil.rmtree(profile_root not found in def main(argv) — ثم أُعيدت النسخة الجديدة 41f9957f279b512da097502c38f86f1922bf0c80 ومرّ الاختبار PASS — OK. هذا الفرق بين اختبار regression شكلي واختبار كاشف عيب موثَّق بمخرَج، وهو النمط نفسه الذي أُثبت به R-S8.

أساس المجموعة: 287 اختبارًا بنتيجة OK في 5.692 ثانية، Confirmed locally على 81c3f9e — 286 قبل B1 زائد اختبار جديد. وهذا أساسك القادم: أي فشل يخالف 287 OK شرطُ توقف.

قاعدة العقد الواحد: هذا تاسع تطبيق لها بعد (ح) و(ط) و(ي) و(ك) و(ل) و(م) و(ن) و(س)، ويُنقل به العقد (س) حرفيًّا إلى ما تحت تعليق حدّ الأرشيف بلا حذف ولا تلخيص، وحرفيةُ النقل مثبتة ببصمة المدى قبله وبعده وببصمة الاحتواء. بصمة العقد (س) في نطاق 11..51 قبله: stripped+sorted md5 = 06703873a61d27d0af5eeb3b024add9d بطول 41 سطرًا و8592 بايتًا، وraw md5 له 711ecbff3eb81f769c996e7852781f4f.

Unknown محدَّث — dom وscreenshot: dom sha256 = bbfecb2346b19f40a0eed5395a3703b1dc87a542822f5d5f72a1699c3a6ec527 وscreenshot sha256 = 6e96baf1d1488079cce74e8f2200dc52b2ff0112fcd20d3df009bbfae223f76f في تشغيل #65 Run 35567243366، وهما بالضبط نفسا #60 و#63 و#64. استقرارهما عبر التشغيلات مؤكَّد، والادّعاء السابق «إنهما متطابقان في كل تشغيل» كان يعني استقرارهما لا تطابقهما مع بعضهما.

Unknown قائم — pdf sha256: أربع قيم مختلفة عبر أربع تشغيلات — c1251c0a في #60 وd1e70a24 في #63 و6484a775 في #64 و24fd83ccb190a8faf7153e29a04dc93f9efac80704e073aa71112f66fc0da157 في #65 — مع ثبات عدد البايتات عند 995125. لاتحتميّة داخلية مؤكَّدة في مولّد الـPDF، والبند artifact only غير حاجب.

Unknown جديد — الحالة النادرة في B1: فشل start_server السطر 300 قبل دخول try السطر 313 يُسرّب profile_root. خارج النطاق المُصلَح، يُقيَّد Unknown لا يُصلَح.

CI Reported by owner: على 81c3f9e أعطى verify-lessons.yml success في Run 35567378693 وEvent push — قِيس بأداة parmaga-ci المحلية، قراءة لفعل بعيد لا Confirmed locally. وفحصا PR #65 نجحا: Browser baseline - CLI harness في 17 ثانية، وGate A - Lesson verification في 11 ثانية وهو Required. ولم تُشغَّل CI محليًا قط.

ثمن إصلاح B2 قائم ويُعاد تسجيله: الحارس قائمة منع لا قائمة سماح، فلا يحمي من ملف مكشوف لا يبدأ اسمه بنقطة، والبديل الأقوى عزلًا وهو خدمة دليل مؤقت خارج الشجرة بقائمة سماح مؤجَّل إلى عيب لاحق مستقل.

درس قياس من جلسة B1: توقّعي الرقمي أخطأ مرتين — توقّعت git diff --cached --stat = +17 فكان +16 لأن كتلة الاختبار أربعة عشر سطرًا لا خمسة عشر، وتوقّعت 156 سطرًا لملف الاختبار فكان 155. كلاهما مقيَّد لا مكتوم. وتأكيد القاعدة المعزَّزة: عند أي إضافة أسطر اقبل موضعًا مُقاسًا لا محسوبًا، وعند نقل كتلة توقّع الأسطر المشتركة لا التبديل الكامل، وعند التحقق من مراسي CRLF احسب \r قبل $.

النطاق: ملف واحد هو هذا الدفتر، لا كود ولا workflows ولا اختبارات ولا ملفات منتج.

الانحرافات: لا انحراف في هذه المرحلة. والانحراف البنيوي في (س) مُفصَح عنه أعلاه ويُصحَّح بالعقد لا بتحرير نصّه.

الخطوة التالية الواحدة: stage بمسار صريح والتزام هذا الملف على هذا الفرع، ثم طلب دمج عنوانه نصّ رسالة الالتزام، ثم دمج بإنشاء التزام دمج، ثم مواءمة محلية بـff-only، ثم حذف الفرع من الطرفين بـd لا D.

شروط التوقف: فرع غير docs/contract-ain-archive-move قبل الدمج، أو HEAD يخالف 81c3f9e قبل الدمج بفارق لا يفسّره الفرز، أو معرّف كائن يخالف المسجَّل، أو تغيير متتبَّع خارج هذا الملف، أو طلب تعديل نص تحت حدّ الأرشيف، أو فشل في مجموعة الاختبارات يخالف أساس 287 OK.

### عقد التسليم النشط — 2026-09-21 (ص) — تصحيح حالة العقد (ع) ونقله إلى الأرشيف وتقييد تحديث صورة الإعلان المدموج بـ#67

تصحيح حالة العقد (ع): قيّد baseline عند 81c3f9e748cb5178a431402adad0c9355828a31a وأعلن الحالة Applied, Uncommitted، والصواب أن تعديله التُزم بـ0163cecbd1ea7e3be3da93be1cce9ea514e907c4 ودُمج بطلب الدمج #66 في التزام الدمج 140cb6a56c7399c30c5d3458cab681304bcd25fe بأبوين 81c3f9e و0163cec، فصارت حالته Merged, Committed ثم صار main بعد #67 عند df05b22a57e143a27b635c117a7a4fe25aa99a6b. وهذا التقادم بنيوي متوقَّع لا عطل، والعقد (ع) سجل لوقته لا يُحرَّر، والتصحيح مثبَّت هنا.

الانحراف البنيوي في العقد (ع): نصّه يقول «الفرع منشأ بإذن مالك قائم قبل أول تحرير»، والواقع أن فرع docs/contract-ain-archive-move أُنشئ بعد الالتزام في آخر لحظة، فوقعت الالتزام 0163cec على main مباشرة ثم نُقل إلى فرع وأُعيد main. النصّ لم يُحرَّر بـamend عمدًا، والتزامه 0163cec سليم في الشجرة والتاريخ والده 81c3f9e، والخطأ في العملية لا في التنفيذ.

الانحراف المزدوج في (س) و(ع) يُقيَّد صراحةً: قاعدة «الفرع يُنشأ قبل أول تحرير» خُرقِت مرتين متتاليتين. في (س) أُنشئ الفرع بعد الكتابة، وفي (ع) لم يُنشأ أصلًا فوقعت الالتزام على main مباشرة. وفي هذه الجلسة (ص) التُزمت كاملة: أُنشئ الفرع docs/brand-image-refresh قبل أول تحرير، وتحقّق بـgit branch --show-current، ولم يقع الالتزام إلا على الفرع. وهذا تسجيل للانحراف المزدوج السابق وتقييد لأول تطبيق سليم كامل بعدهما.

دفتر التسليم

المرحلة الحالية: تقييد تحديث صورة الإعلان المدموج بـ#67 في هذا العقد، مع تصحيح حالة العقد (ع) ونقله إلى الأرشيف.

الحالة: Applied, Uncommitted — تعديل الدفتر معتمد محليًّا بلا التزام بعد.

baseline: main عند df05b22a57e143a27b635c117a7a4fe25aa99a6b — التزام دمج طلب الدمج #67 بأبوين 140cb6a56c7399c30c5d3458cab681304bcd25fe و6a53ba370f823165772ca4c6f79c1d0d683a475c، Confirmed locally بـgit rev-list --parents -n 1 HEAD.

الفرع: docs/contract-sad-archive-move عند df05b22 ومطابق لـmain، منشأ بإذن مالك قائم قبل أول تحرير.

الشجرة المتتبَّعة: نظيفة قبل هذا التحرير، وغير المتتبَّع tests/__pycache__/ وtools/__pycache__/ فقط، ولم يدخل منهما شيء الفهرس.

الملفات المعدَّلة: هذا الدفتر وحده، لا ثانيَ له في هذه المرحلة.

تحديث صورة الإعلان المدموج بـ#67: الالتزام 6a53ba370f823165772ca4c6f79c1d0d683a475c بطول 70 محرفًا في العرف 70..77. النطاق: خمسة ملفات — assets/images/amr-abdelsalam-ad.png وassets/images/amr-abdelsalam-ad-1536.webp وassets/images/amr-abdelsalam-ad-768.webp وassets/css/parmaga.css وdocs/decisions/ADR-0023-brand-image-refresh.md الجديد. وdiff --cached --stat أعطى 5 files changed, 95 insertions(+), 3 deletions(-)، وdiff --check أعطى exit=0.

دليل التحديث: الصورة الجديدة بمقاس 3072×2048 و4800123 بايتًا وRGBA شفافة. صُغِّرت إلى 1536×1024 مطابقةً للأصل القديم بـconvert، ثم ضُغطت بلا فقدان. أُعيد توليد webp بـcwebp -q 90 -alpha_q 100. الأثر البايتي: PNG من 1858736 إلى 793347 بايتًا (نقص 57%)، webp-1536 من 110204 إلى 73750 بايتًا (نقص 33%)، webp-768 من 40114 إلى 26962 بايتًا (نقص 33%). وقياس bbox أعطى 890x977+196+47 في صورة 1536×1024، أي أن الجسد يلامس الحافة السفلية (47+977=1024) ويحمل 47px هامشًا شفافًا أعلى الرأس.

تعديل CSS: قاعدة .advertisement-picture وحدها في assets/css/parmaga.css. حُذف background: var(--pg-paper-2) وbox-shadow: var(--pg-shadow-panel) لأن الصورة صارت شفافة، فصار اللون الكرميّ خلفها يقطع الشفافية. وحُوِّل padding: var(--pg-space-2) إلى padding: var(--pg-space-2) var(--pg-space-2) 0 لإسقاط الحاشية السفلية، فيلتصق حدّ الإطار بحافة الصورة لأن الجسد يلامسها أصلًا. لم يُلمس @media print في السطور 1397–1403 الذي يجرّد الحاوية من background وbox-shadow في سياق الطباعة، ولا أي قاعدة أخرى.

سجل parmaga.css مُصحَّح: القيد القديم في الدفتر §1188 يعتبر الملف مجمَّدًا عند 181ee8f7. والقياس عند بداية هذه الجلسة أعطى 9cf859aaf02b47e85216495785bb3fdc2b625cd1 — أي أن الملف تغيّر قبل هذه الجلسة ولم يُحدَّث القيد. لا يُخمَّن من غيّره ومتى. وبعد D6 وD7 صارت بصمته النهائية على main c687b6a52582bee32bec1b198cf8b83022aaa5e4، وبصمة ADR-0023 الجديد 5b27668ffac5f80fdd0660be3b22e26d707950d5.

ADR-0023 جديد: 94 سطرًا بنهايات CRLF، بسبعة أقسام D1..D7. ADR-0018 §9 كان يمنع تعديل الصورة واستبدالها التزامًا بـADR-0002، وADR-0023 يعلن انقضاء هذا القيد في نقطة واحدة: عائلة amr-abdelsalam-ad.* ولهذا الاستبدال المصدَّق من المالك وحده. ولا يُعلن ADR-0018 مُبطَلًا ولا Superseded، ولا يُلمس نصّه.

لا يلمس هذا الفرع index.html: مقاسات 768w و1536w وsizes وwidth/height كلها صحيحة كما هي. ولا 404.html ولا lesson-01/index.html — تحقق grep أن .advertisement-picture و.advertisement مستعملان في index.html وحده فرجع سالبًا عن الصفحتين.

لا اختبار يتأثر: تحقق grep في tools/ وtests/ عن بصمة الصورة أو حجمها فرجع فارغًا. وأساس المجموعة 287 اختبارًا بنتيجة OK في 5.692 ثانية يبقى المرجع.

CI Reported by owner: على df05b22 أعطى verify-lessons.yml success في Run 35575496390 وEvent push — قِيس بأداة parmaga-ci المحلية، قراءة لفعل بعيد لا Confirmed locally. ولم تُشغَّل CI محليًا قط.

درس قياس من هذه الجلسة: أخطأ توقّعي الرقمي أربع مرات — (1) توقّعت حجم PNG بعد التصغير بين 2.2 و2.6 MB فكان 793 KB لأن الشفافية بسّطت اللوحة اللونية وأعطت ضغطًا أعلى. (2) توقّعت أن @media في السطور 1380–1410 هو شاشة ضيقة فكان @media print. (3) توقّعت D7 بـ11 سطرًا فكان 9. (4) توقّعت ADR-0023 بـ96 سطرًا فكان 94. كلها مقيسة، ولم تُصحَّح بـamend. وتأكيد القاعدة المعزَّزة: الصورة الشفافة قد تكون أصغر لا أكبر، وسياق الطباعة لا يُستشهد به تماثلًا لسياق الشاشة.

Unknown محدَّث — dom وscreenshot: dom sha256 = bbfecb2346b19f40a0eed5395a3703b1dc87a542822f5d5f72a1699c3a6ec527 وscreenshot sha256 = 6e96baf1d1488079cce74e8f2200dc52b2ff0112fcd20d3df009bbfae223f76f محفوظان من #65، ولم يُقسا على #67 بعد.

Unknown قائم — pdf sha256: أربع قيم مختلفة عبر أربع تشغيلات مع ثبات عدد البايتات عند 995125. لاتحتميّة داخلية مؤكَّدة في مولّد الـPDF، والبند artifact only غير حاجب.

Unknown — أثر الصورة على Lighthouse: لم يُقس. ومتوقَّع أن يكون إيجابيًّا بحكم البايتات لا سلبيًّا.

Unknown — سلوك المضغوطات الوسيطة مع RGBA: لم يُقس. ومتوقَّع ألا يزيد الحجم المُسلَّم عن الملف.

Unknown جديد — الحالة النادرة في B1: فشل start_server السطر 300 قبل دخول try السطر 313 يُسرّب profile_root. خارج النطاق المُصلَح، يُقيَّد Unknown لا يُصلَح.

Unknown قائم — R-S5 وR-S6 بلا تعريف وصفي ولا مسار كود. لا يُصاغ منهما FIND بلا نصّ.

النطاق: ملف واحد هو هذا الدفتر، لا كود ولا workflows ولا اختبارات ولا ملفات منتج.

الانحرافات: لا انحراف في هذه المرحلة — الفرع أُنشئ قبل أول تحرير والتُزم على الفرع لا على main. والانحراف البنيوي في (ع) والانحراف المزدوج في (س) و(ع) مُفصَح عنهما أعلاه ويُصحَّحان بالعقد لا بتحرير نصّهما.

الخطوة التالية الواحدة: stage بمسار صريح والتزام هذا الملف على هذا الفرع، ثم طلب دمج عنوانه نصّ رسالة الالتزام، ثم دمج بإنشاء التزام دمج، ثم مواءمة محلية بـff-only، ثم حذف الفرع من الطرفين بـd لا D.

شروط التوقف: فرع غير docs/contract-sad-archive-move قبل الدمج، أو HEAD يخالف df05b22 قبل الدمج بفارق لا يفسّره الفرز، أو معرّف كائن يخالف المسجَّل، أو تغيير متتبَّع خارج هذا الملف، أو طلب تعديل نص تحت حدّ الأرشيف، أو فشل في مجموعة الاختبارات يخالف أساس 287 OK.

### عقد التسليم النشط — 2026-09-21 (ق) — تصحيح حالة العقد (ص) ونقله إلى الأرشيف وتقييد مسح PROJECT_VISION.md

تصحيح حالة العقد (ص): قيّد baseline عند df05b22 وأعلن Applied, Uncommitted، والصواب أن تعديله التُزم بـ984f7b8 ودُمج بطلب الدمج #68 في التزام الدمج f31f690 بأبوين df05b22 و984f7b8، فصارت حالته Merged, Committed. هذا التقادم بنيوي متوقَّع لا عطل، و(ص) سجل لوقته لا يُحرَّر، والتصحيح مثبَّت هنا.

تسجيل أن (ص) أول تطبيق سليم كامل بعد (س) و(ع): (س) خرق قاعدة «الفرع يُنشأ قبل أول تحرير» بأن أُنشئ الفرع بعد الكتابة، و(ع) خرقها بأن لم يُنشأ الفرع أصلًا فوقعت الالتزام على main مباشرة. و(ص) التزم القاعدة كاملة: أُنشئ الفرع docs/contract-sad-archive-move قبل أول تحرير، وتحقّق بـgit branch --show-current، ولم يقع الالتزام إلا على الفرع. وهذا أول تطبيق سليم كامل في ثلاث جلسات، يُقيَّد ولا يُنسى.

مضمون جديد مقيس — مسح PROJECT_VISION.md: كان السؤال المعلَّق بعد إغلاق §13 في #58 هل §5.5 («الـRepository هو مصدر الحقيقة التنفيذي») يحتاج تحديثًا. قيس الملف عند f31f690: 555 سطرًا و21199 بايتًا وبصمة blob c651dd978fa44e80c80fc03afe0c3475d64c757b. §5.5 في السطور 178–190، و§13 في 487–505. قُرئ النطاقان معًا في نافذة واحدة.

حكم §5.5: لا تعارض ولا نقص. §5.5 مبدأ عام يفحص الـRepository كمرجع تنفيذي بأوامر عمل ستة لا بسرد سلطة، و§13 فصَّل ترتيب السلطة وأدرج الدفتر خامسًا فوق وثائق المرحلة ودون المالك والريبو وPROJECT_VISION.md. وبند §5.5 «عدم افتراض أن خطة قديمة ما زالت مطبقة» يغطي حالة الدفتر المتقادم بمبدأ عام دون ذكر اسمه.

مسح تقادم الملف: أُجري بحث على الملف كله عن أي تقادم صريح. لا قيود تجميد ولا بصمات قديمة ولا إشارة إلى sha256 أو blob. الإشارتان الوحيدتان إلى الدفتر هما السطران 495 و497 في §13 وهما الصواب. الحكم النهائي: §5.5 لا يحتاج تحديثًا، وPROJECT_VISION.md نظيف من التقادم، فلا فرع توثيقي له ولا تحرير عليه.

دفتر التسليم

المرحلة الحالية: نقل العقد (ص) إلى الأرشيف وتصحيح حالته وتقييد مسح PROJECT_VISION.md في هذا العقد.

الحالة: Applied, Uncommitted — تعديل الدفتر معتمد محليًّا بلا التزام بعد.

baseline: main عند f31f6909fe9eaabc38ef876916df5429fc95b3fb — التزام دمج طلب الدمج #68 بأبوين df05b22a57e143a27b635c117a7a4fe25aa99a6b و984f7b8f339b8e98cdf9272c1b31d412bef3f51e، Confirmed locally بـgit rev-list --parents -n 1 HEAD.

الفرع: docs/contract-qaf-archive-move عند f31f690 ومطابق لـmain، منشأ بإذن مالك قائم قبل أول تحرير.

الشجرة المتتبَّعة: نظيفة قبل هذا التحرير، وغير المتتبَّع tests/__pycache__/ وtools/__pycache__/ فقط، ولم يدخل منهما شيء الفهرس.

الملفات المعدَّلة: هذا الدفتر وحده، لا ثانيَ له في هذه المرحلة.

لا يُلمس PROJECT_VISION.md: مسح §5.5 أعطى «لا يحتاج تحديثًا»، فلا فرع توثيقي منفصل ولا تحرير على الملف. المرحلة (ب) تُغلق بقياس سلبي مكتمل الدليل، وهذا مُخرَج لا إخفاق.

لا اختبار يتأثر: لا كود ولا صفحة ولا workflow تغيّرا. أساس المجموعة 287 اختبارًا بنتيجة OK يبقى المرجع، ولم يُعَد قياسه لأن لا مبرر لإعادته.

Unknown قائم — dom وscreenshot: بصمتاهما من #65 لم يُقاسا على #67 ولا على (ق). لا أثر متوقَّع لأن لا كود ولا صفحة تغيّرا.

Unknown قائم — pdf sha256: أربع قيم مختلفة عبر أربع تشغيلات مع ثبات عدد البايتات عند 995125. لاتحتميّة داخلية مؤكَّدة في مولّد الـPDF، والبند artifact only غير حاجب.

Unknown قائم — أثر الصورة على Lighthouse: لم يُقس بعد #67. متوقَّع أن يكون إيجابيًّا بحكم البايتات لا سلبيًّا.

Unknown قائم — سلوك المضغوطات الوسيطة مع RGBA: لم يُقس، ومتوقَّع ألا يزيد الحجم المُسلَّم عن الملف.

Unknown قائم — الحالة النادرة في B1: فشل start_server السطر 300 قبل دخول try السطر 313 يُسرّب profile_root. خارج النطاق المُصلَح، يُقيَّد Unknown لا يُصلَح.

Unknown قائم — R-S5 وR-S6 بلا تعريف وصفي ولا مسار كود. لا يُصاغ منهما FIND بلا نصّ.

النطاق: ملف واحد هو هذا الدفتر، لا كود ولا اختبارات ولا workflows ولا PROJECT_VISION.md.

الانحرافات: لا انحراف في هذه المرحلة — الفرع أُنشئ قبل أول تحرير والتُزم على الفرع لا على main، وهذا ثاني تطبيق سليم كامل على التوالي بعد (ص).

الخطوة التالية الواحدة: stage بمسار صريح والتزام هذا الملف على هذا الفرع، ثم طلب دمج عنوانه نصّ رسالة الالتزام، ثم دمج بإنشاء التزام دمج، ثم مواءمة محلية بـff-only، ثم حذف الفرع من الطرفين بـd لا D.

شروط التوقف: فرع غير docs/contract-qaf-archive-move قبل الدمج، أو HEAD يخالف f31f690 قبل الدمج بفارق لا يفسّره الفرز، أو معرّف كائن يخالف المسجَّل، أو تغيير متتبَّع خارج هذا الملف، أو طلب تعديل نص تحت حدّ الأرشيف، أو فشل في مجموعة الاختبارات يخالف أساس 287 OK.

### عقد التسليم النشط — 2026-09-21 (ر) — تصحيح حالة العقد (ق) ونقله إلى الأرشيف وتقييد مراجعة تقادم سجل الدفتر

تصحيح حالة العقد (ق): قيّد (ق) baseline عند f31f690 وأعلن Applied, Uncommitted، والصواب أن تعديله التُزم بـf66023c ودُمج بطلب الدمج #69 في التزام الدمج b1bedfb بأبوين f31f690 وf66023c، فصارت حالته Merged, Committed. هذا التقادم بنيوي متوقَّع لا عطل، و(ق) سجل لوقته لا يُحرَّر، والتصحيح مثبَّت هنا، وينقل (ق) حرفيًّا إلى ما تحت تعليق حدّ الأرشيف بلا حذف ولا تلخيص.

تسجيل أن (ق) ثاني تطبيق سليم كامل على التوالي بعد (ص): (ص) التزم القاعدة كاملة بأول تطبيق سليم بعد (س) و(ع). و(ق) التزمها كذلك: أُنشئ الفرع docs/contract-qaf-archive-move قبل أول تحرير، وتحقّق بـgit branch --show-current، ولم يقع الالتزام إلا على الفرع، ثم الدفع وطلب الدمج والدمج بإنشاء التزام دمج ثم المواءمة المحلية بـff-only ثم حذف الفرع من الطرفين. أعلن diff --cached --stat لعقد (ق) 1 file changed, 80 insertions(+), 30 deletions(-)، والفرق الحقيقي في العقد 49 سطرًا زائد النقل — وgit يجد الأسطر المشتركة عند نقل كتلة، فهو درس مقيَّد جديد: توقَّع الأسطر المشتركة لا التبديل الكامل.

مضمون جديد مقيس — مراجعة تقادم سجل الدفتر: أُجريت مراجعة منظمة على قيود التجميد والبصمات في الأرشيف أسفل تعليق حدّ الأرشيف. الأداة: مقارنة كل قيد مسجَّل في الدفتر بالقيمة المقيسة لحظتها بـgit hash-object وsha256sum. النتيجة: أربع علل متقادمة مؤكَّدة بقياس، وثلاث عشرة قيود تأكد أنها سليمة بايتًا ببايت. هذا مخرج المرحلة (ج) المختارة من قِبل المالك.

العلّة الأولى — sha256 صفحة lesson-01: آخر قيد في الدفتر 7bd2afe45f54bbfa493f8bba20c5eca46495448b7e9386d5a76bd1e28296e92f عند §1279 في جلسة Install Promotion UI قبل نافذة #54..#69. المقيس الآن dc0f6d7768b09918e8d51d53a7a4712fd8cbccc562ba332ce87c04ba1516c9c0. سبب الانزياح: التزام 2c8c5c7 بعنوان feat(lesson): add touch-first floating lesson board — وهو التزام ADR-0021 المدموج بطلب دمج لاحق — أدخل سطر تحميل lesson-board.js المؤجَّل في صفحة الدرس، و§1529 وصف الأثر بهذا السطر الواحد لكنه لم يسجّل sha256 جديدًا للصفحة. العلّة متقادمة بنيويًّا: قياس أُجري ولم يُقيَّد.

العلّة الثانية — sha256 assets/css/parmaga.css: آخر قيد 1faad95d924135bac720e47f17472827cac1cf6b8f3575c6e601e96dba31e0e2 عند §1279. المقيس الآن 2c28360e8005a80d2dc48bc6716f4859991ff4febf8a21501d9ad4965c421c06. سبب الانزياح: ثلاث إضافات CSS متتالية بعد §1279 — قسم lesson-board وفق ADR-0021، وقسم transparent-ink وفق ADR-0022، وتعديلا D6 وD7 وفق ADR-0023. و§2253 سجّل بصمة blob فقط عند c687b6a52582bee32bec1b198cf8b83022aaa5e4 ولم يسجّل sha256. العلّة متقادمة بنيويًّا.

العلّة الثالثة — sha256 assets/js/lesson-board.js: آخر قيد 660adb963a7c1c2ec7e072bca55b58f266e45c3bda86f95face7f242976dade4 عند §1560 في تصحيح 2026-09-18. المقيس الآن 006d41dcd3ca88f89b802be95fc2d522904af13caeffbed16f025e309d1a73d3. سبب الانزياح: تعديلا F2 (#60) ثم F1+F3 (#61) مسّا الملف. §F2 سجّل 798 إلى 801 سطرًا، و§2113 سجّل 801 سطرًا و24342 إلى 24360 بايتًا، ولم يُسجَّل sha256 جديد في أيٍّ من السجلين. العلّة متقادمة بنيويًّا.

العلّة الرابعة — قاعدة السطر 880 في §876: نصّها أن أي CSS جديد يسبق السطر 880. القياس: @media print الآن عند السطر 1307 لا 880. وتاريخ القاعدة مضطرب أصلًا في الدفتر — §613 و§614 يسجّلان 880، ثم §954 يسجّل تصحيحًا عند 899 بعد الإضافات، وهو تصحيح صحيح في وقته تجاوزته إضافات لاحقة. الحكم: الرقم تاريخي بلا محل، والحكم باقٍ سليمًا: أي CSS جديد يسبق كتلة الطباعة. العرف الصحيح أن الرقم يُقاس لحظتها بـgrep -n على الملف المستهدف لا يُنسخ من سجل قديم. هذا العرف يُقيَّد هنا ويُتَّبع من الآن.

القيود التي تأكد أنها سليمة: blob assets/css/parmaga.css عند c687b6a5 مطابق للتسليم وقياس §2253. sha256 assets/js/lesson-viewer.js عند 01422204 مطابق. sha256 index.html عند 00fec0e0 مطابق. sha256 404.html عند 44778735 مطابق. sha256 assets/js/pwa-install.js عند 86e8ee90 مطابق. sha256 manifest.webmanifest عند bc2cb4f4 مطابق. sha256 docs/decisions/ADR-0019-install-promotion-ui.md عند 8bbb616d مطابق. blob docs/decisions/ADR-0023-brand-image-refresh.md عند 5b27668f مطابق. blob docs/decisions/ADR-0011-lesson-print-contract.md عند e1e901cd مطابق. sha256 صور الإعلان الثلاث مطابق للتسليم بالحرف. وكذا كتلة الطباعة 98 سطرًا بـSHA-1 f8bf32aa9b06dd8d72704d6abab9a37a987a14c3 مطابقة.

قياس جديد — ثبات كتلة الطباعة عبر تسع نقلات للموضع: SHA-1 f8bf32aa و98 سطرًا ثابتة عبر انتقال كتلة الطباعة من السطر 880 إلى 899 إلى 1307. الموضع تغيّر مرتين على الأقل، والبايتات الداخلية لم تتغيّر. هذا يعني أن الحارس G4 المؤتمت في tests/test_lesson_ui_contract.py يثبّت البايتات لا الموضع، ويعمل كما صُمِّم. الدرس: كتلة الطباعة مقيَّدة ببايتاتها لا بموقعها، وهذا يجعل الرقم في §876 غير حامل للحكم، والحكم الحقيقي هو بصمة SHA-1 وعدد الأسطر.

قياسات جديدة تُقيَّد لأول مرة — blobs: assets/js/lesson-viewer.js عند 1412d04e. assets/js/lesson-board.js عند 13010a15. assets/js/pwa-install.js عند da49bdeb. index.html عند bf9c1f6d. 404.html عند 245ef433. manifest.webmanifest عند 419e2c9e. docs/decisions/ADR-0019-install-promotion-ui.md عند 91616570. وsha256: docs/decisions/ADR-0011-lesson-print-contract.md عند 1199725c. docs/decisions/ADR-0016-lesson-entry-and-sitemap.md عند 6d6263a6. docs/decisions/ADR-0017-curriculum-structure-and-lesson-index.md عند f52e1daa. هذه القياسات تُسجَّل بوصفها ثوابت الحالة الراهنة عند b1bedfb، ولا تدّعي تجميدًا ولا بصمة ADR. يُقيَّد أن ADR-0016 وADR-0017 خارج النطاق المُجمَّد — لا يذكرهما الدفتر في قوائم التجميد.

دفتر التسليم

المرحلة الحالية: تصحيح حالة العقد (ق) ونقله إلى الأرشيف وتقييد مراجعة تقادم سجل الدفتر في هذا العقد.

الحالة: Applied, Uncommitted — تعديل الدفتر معتمد محليًّا بلا التزام بعد.

baseline: main عند b1bedfbf7fd9ed61268bdf640de01f5613314720 — التزام دمج طلب الدمج #69 بأبوين f31f6909fe9eaabc38ef876916df5429fc95b3fb وf66023c99a37ccffa3c904fb989ca6090144f43b، Confirmed locally بـgit rev-list --parents -n 1 HEAD.

الفرع: docs/contract-ra-archive-move عند b1bedfb ومطابق لـmain، منشأ بإذن مالك قائم قبل أول تحرير. تحقّق بـgit branch --show-current قبل أول كتابة.

الشجرة المتتبَّعة: نظيفة قبل هذا التحرير، وغير المتتبَّع tests/__pycache__/ وtools/__pycache__/ فقط، ولم يدخل منهما شيء الفهرس.

الملفات المعدَّلة: هذا الدفتر وحده، لا ثانيَ له في هذه المرحلة.

لا يُلمس أي ملف كود: مراجعة تقادم السجل مراجعة توثيقية بحتة. العلل الأربع كلها توثيقية لا وظيفية — لا خطأ تنفيذي في المنتج. لا إصلاح على أي ملف منتج ولا ADR ولا اختبار.

لا يُحرَّر الأرشيف: القيود المتقادمة تبقى في مكانها أسفل حدّ الأرشيف بلا تعديل — التصحيح يُقيَّد هنا في العقد النشط فقط. قاعدة الدفتر: ما تحت حدّ الأرشيف نص تاريخي بترتيبه الأصلي لا يُحرَّر ولا يُعاد ترتيبه.

لا اختبار يتأثر: لا كود ولا صفحة ولا workflow تغيّرا. أساس المجموعة 287 اختبارًا بنتيجة OK يبقى المرجع، ولم يُعَد قياسه لأن لا مبرر لإعادته.

Unknown قائم — التزام 2c8c5c7 (ADR-0021) عدّل صفحة lesson-01 ولم يُسجّل sha256 جديدًا. الفرق: 7bd2afe4 إلى dc0f6d77. السبب موصوف: سطر تحميل lesson-board.js المؤجَّل. لا يُصلح، يُقيَّد.

Unknown قائم — فجوة بصمة lesson-board.js: الفارق بين 660adb96 عند §1560 و006d41dc الآن يشمل تعديلين متتاليين (F2 #60 ثم F1+F3 #61) بلا بصمة وسيطة. لا يُملأ بأثر رجعي، يُقيَّد.

Unknown قائم — pdf sha256: أربع قيم مختلفة عبر أربع تشغيلات مع ثبات عدد البايتات عند 995125. لاحتميّة داخلية مؤكَّدة في مولّد الـPDF، والبند artifact only غير حاجب.

Unknown قائم — أثر الصورة على Lighthouse: لم يُقس بعد #67. متوقَّع أن يكون إيجابيًّا بحكم البايتات لا سلبيًّا.

Unknown قائم — سلوك المضغوطات الوسيطة مع RGBA: لم يُقس، ومتوقَّع ألا يزيد الحجم المُسلَّم عن الملف.

Unknown قائم — الحالة النادرة في B1: فشل start_server السطر 300 قبل دخول try السطر 313 يُسرّب profile_root. خارج النطاق المُصلَح، يُقيَّد Unknown لا يُصلَح.

Unknown قائم — R-S5 وR-S6 بلا تعريف وصفي ولا مسار كود. لا يُصاغ منهما FIND بلا نصّ.

النطاق: ملف واحد هو هذا الدفتر، لا كود ولا اختبارات ولا workflows ولا ADRs ولا PROJECT_VISION.md.

الانحرافات: لا انحراف في هذه المرحلة — الفرع أُنشئ قبل أول تحرير والتُزم على الفرع لا على main، وهذا ثالث تطبيق سليم كامل على التوالي بعد (ص) و(ق).

الخطوة التالية الواحدة: stage بمسار صريح والتزام هذا الملف على هذا الفرع، ثم طلب دمج عنوانه نصّ رسالة الالتزام، ثم دمج بإنشاء التزام دمج، ثم مواءمة محلية بـff-only، ثم حذف الفرع من الطرفين بـd لا D.

شروط التوقف: فرع غير docs/contract-ra-archive-move قبل الدمج، أو HEAD يخالف b1bedfb قبل الدمج بفارق لا يفسّره الفرز، أو معرّف كائن يخالف المسجَّل، أو تغيير متتبَّع خارج هذا الملف، أو طلب تعديل نص تحت حدّ الأرشيف، أو فشل في مجموعة الاختبارات يخالف أساس 287 OK، أو وقع الالتزام على main قبل إنشاء الفرع.

### عقد التسليم النشط — 2026-09-23 (ش) — إعادة الدفتر ذاكرةً وحيدة بعد #70..#74 وتوثيق طريقة العمل المجرَّبة في البروتوكولين

تصحيح أخير لحالة (ر): أعلن Applied, Uncommitted، والصواب أنه التُزم بـ500061d ودُمج بطلب الدمج #70 في التزام الدمج 8df0a9e. وهو آخر تصحيح من نوعه: قاعدة جديدة في `§20` من `AI_ARCHITECT_PROTOCOL.md` تمنع العقد من إعلان حالة التزامه أو دمجه عن نفسه، فتُقرأ حالته من `git log --first-parent main` لا من نصه. ويُنقل (ر) حرفيًّا إلى ذيل الأرشيف.

فجوة مسجَّلة: دُمجت أربعة طلبات بلا قيد في الدفتر، فحملت الحالةَ برومبتاتُ تسليم خارج المستودع، وهذا مخالف لـ`§15` من `AI_ARCHITECT_PROTOCOL.md`. تُسجَّل هنا مرة واحدة، والتفاصيل في رسائل الالتزام وفي ADR-0024:

طلب الدمج #71 في 1fb48f2 عن 4fd7773: إضافة `tools/publish_lesson.py`، مبرهنة بايتًا ببايت على lesson-01.

طلب الدمج #72 في 8b6bd1a عن 428a9ba: إكمال الأداة بكتابة patch و`--force` و`--in-place` وsafe_write.

طلب الدمج #73 في c2df1d4 عن 19c06f2: نشر lesson-02 بخمسة عشر SVG وmanifest وملف سياق وصفحة درس ورابط في الرئيسة ومدخل في sitemap.

طلب الدمج #74 في a324fc3 عن da3b4a6: `docs/decisions/ADR-0024-lesson-publication-tool.md` يسجّل عقد الأداة وقيودها K1 إلى K8، ومزامنة `CONTENT_INTAKE.md` و`README.md`. عقد الأداة وقيودها هناك وحده ولا يُنسخ هنا.

بصمات sha256 عند a324fc3، Confirmed locally بـsha256sum: manifest lesson-02 141772757aadb6ca65ca01470e811d7ea73126c73e7d901f3bfffa698f71744f، وسياقه 35e2641db09dce748a167e3bd833e9233e8b19901438f07ca946a9b06b5f2177، وصفحته 2a5ba383b89d58db4c2fa8a84f5b4ff435072a38318cca46e35f055c66add606. وبقيت كما هي: manifest lesson-01 48a752bdaba7e31987a95d703a3a92436e3d83381199ae1e1e4ae57fb64b913d، وسياقه be66a7989626bcbfd3f3e35c95fc8de5b4cdee8f9c924d0686b2f01071b7c127، وصفحته dc0f6d7768b09918e8d51d53a7a4712fd8cbccc562ba332ce87c04ba1516c9c0، وconfig lesson-02 b6aa1464fa8d143d05806189576236e3471dd7f8f597fd0cec643b5cbcec5c6a.

baseline: main عند a324fc3d8b997fa0c71d3c6555252035e74d44e1، والشجرة المتتبَّعة نظيفة وغير المتتبَّع `tests/__pycache__/` و`tools/__pycache__/` وحدهما. 287 اختبارًا OK، و`python3 tools/verify_lesson.py .` أعطى PASS (0 errors) على مرشّحين، و`publish_lesson.py all` لـlesson-02 مع `--in-place` أعطى wrote=False أربع مرات. Confirmed locally.

مضمون هذا العقد: البروتوكولان يوثّقان طريقة العمل المجرَّبة بدل أن تحملها برومبتات التسليم — التطبيق المحروس لـFIND/REPLACE وأسلوب الجلسة في `§28` من `AI_EXECUTOR_PROTOCOL.md` وإحالته من `§9` منه ومن `O` في `AI_ARCHITECT_PROTOCOL.md`، والـHandoff إحالةً إلى الدفتر لا نسخةً منه في `§14`، وجمع نموذج واحد للدورين حين ينفّذ المالك الأوامر في `§15`، ومنع العقد من إعلان دمجه في `§20`.

إذن المالك القائم: إذن كامل بالكتابة والالتزام والدفع على فرع متى اكتمل الدليل. ويبقى خارجه: فتح طلب الدمج ودمجه، وتوسيع النطاق بلا موافقة صريحة، وأي تحرير تحت حدّ الأرشيف، و`git branch -D`.

الفرع: docs/contract-shin-ledger-protocols من a324fc3. الملفات: هذا الدفتر و`docs/ai/AI_ARCHITECT_PROTOCOL.md` و`docs/ai/AI_EXECUTOR_PROTOCOL.md` وحدها، لا كود ولا اختبار ولا ADR.

Unknown قائم: متابعات (ر) السبع باقية بنصها تحته في الأرشيف ولا يُعاد نسخها. وقراران عند المالك: K4 في ADR-0024 (سقف 8KB لملف السياق)، وإدخال أداة استخراج النص إلى المستودع.

الخطوة التالية الواحدة: إصلاح K2 من ADR-0024 (تهريب HTML في `tools/publish_lesson.py`) مع أول ملف اختبار للأداة، في طلب دمج مستقل يُدرج عقده في هذا الدفتر في الحزمة نفسها.

شروط التوقف: HEAD لا ينحدر من a324fc3، أو بصمة مما سبق تخالف القياس، أو فشل يخالف 287 OK، أو تغيير متتبَّع خارج ملفات النطاق، أو طلب كتابة تحت حدّ الأرشيف.

### عقد التسليم النشط — 2026-09-23 (ت) — إصلاح K2 من ADR-0024 (تهريب HTML في أداة النشر) وأول ملف اختبار للأداة

كلمة المالك الحاكمة: «المشروع هو منصة لتعليم البرمجة فلا يصح أن يكون لدينا شيء يعيبنا أو يأخذ علينا من طرف خارجي وكلهم سيكونوا داخل هذا المجال»، و«نشر الدروس بالتوالي والتتابع … بطرق بسيطة ينفع تتكرر بلا أي أخطاء فيما بعد»، و«لك الإذن والاعتماد الكامل منى … طالما كان لديك أدلة تجعلك متأكد بنسبة 100%»، و«ما يعيبنا أيضًا … طريقة استخدامنا لنماذج الذكاء الاصطناعي بشكل مستقل».

حالة (ش) تُقرأ من `git log --first-parent main` وفق `§20`: عند بدء هذا العقد كان main عند eac55ae، وهو دمج طلب #75 عن 6d14641. ويُنقل (ش) حرفيًّا إلى ذيل الأرشيف.

baseline: main عند eac55ae، وa324fc3 سلف له، والشجرة المتتبَّعة نظيفة، و287 اختبارًا OK، والبصمات السبع المقيَّدة في (ش) مطابقة. Confirmed locally.

مضمون هذا العقد في الأداة: `tools/publish_lesson.py` يستورد `from html import escape as html_escape` (السطر 30)، والاسم المستعار لازم لأن `build_html` يستعمل متغيرًا محليًّا اسمه `html`. ويهرّب بـ`quote=True` أربعة مواضع: `alt` (السطر 230)، ونص البند في `<p>` (السطر 245)، و`displayTitleAr` (السطر 269)، والوصف بعد بنائه من العنوان الخام (السطر 270) فلا يُهرَّب مرتين. والأداة 522 سطرًا بنهايات CRLF.

`tests/test_publish_lesson.py` ملف جديد، 176 سطرًا بنهايات CRLF، فيه تسعة اختبارات بالمكتبة القياسية: تهريب `&` و`<` و`>` و`"` و`'` في الـalt والبند والعنوان والوصف واسترجاعها بـ`html.parser`، وإعادة توليد صفحتي الدرسين بايتًا ببايت، واسترجاع بنودهما 300/300 و235/235.

صفحة الدرس 1-2 أُعيد توليدها بـ`render --in-place` لا باليد: من 32575 إلى 32611 بايتًا، 458 سطرًا CRLF، و12 علامة `>` في بنود page-011 صارت `&gt;`. وصفحة الدرس 1-1 لم يتغير فيها بايت. ثم `all --in-place` لكل درس: `manifest matches canonical` وwrote=False أربع مرات وRESULT: PASS. و296 اختبارًا OK (287 + 9)، و`python3 tools/verify_lesson.py .` أعطى PASS (0 errors) على مرشّحين. Confirmed locally.

بصمات sha256 بعد الإصلاح، Confirmed locally بـsha256sum: صفحة الدرس 1-2 b212f6365d0e2a07acc7e3bb7245ae49c0e8a8bfd5bb6c5780aa3e79c95b4022، والأداة d28906a5dffb238472bfd197ad3807ba6cb6e0abaedd3c6e2c1e2819c6e03052، والاختبار d4f207f50cac5a868221faa61328b3500ee4cac5b8e01203eeea8234c39f0f0c. وبقيت صفحة الدرس 1-1 dc0f6d7768b09918e8d51d53a7a4712fd8cbccc562ba332ce87c04ba1516c9c0، وبقيت الـmanifests والسياقات وconfig الدرس 1-2 كما قيّدها (ش).

وثائق في الطلب نفسه: سطرا «الحالة» في K2 وK3 من ADR-0024، و`README.md` في عدد الاختبارات (296 في سبعة ملفات، وكان السطر 170 عند eac55ae يذكر 282 متقادمًا)، وفي جملة الأدوات والاختبارات (السطر 216 عند eac55ae)، وفي شجرة `tests/`.

ما بقي خارج K2 مقيسًا: `_patch_root_html` يضع `displayTitleAr` في رابط الرئيسة بلا تهريب لأنه يطابق سطر الرئيسة حرفيًّا، و`{{DISPLAY_NUMBER}}` بلا تهريب، وكلاهما خالٍ اليوم من المحارف الخمسة في config الدرسين. وأرقام السطور في ADR-0024 مقيسة عند c2df1d4 كما يعلن سطره 19 فلم يُعَد ترقيمها، وسطرا Negative وVerification فيه سجلّ حال طلب #74 فلم يُلمسا. ونص `undecidedAr` في config الدرس 1-2 وفي ملف سياقه ما زال يصف التهريب بأنه يُضاف لاحقًا، وتصحيحه يغيّر بصمتين فيُترك لطلب مستقل.

إذن المالك القائم: إذن كامل بالكتابة والالتزام والدفع على فرع متى اكتمل الدليل. ويبقى خارجه: فتح طلب الدمج ودمجه، وتوسيع النطاق بلا موافقة صريحة، وأي تحرير تحت حدّ الأرشيف إلا إلحاق العقد المنسوخ بذيله حرفيًّا، و`git branch -D`، و`--force`، وتعديل `tools/verify_lesson.py`.

الفرع: fix/k2-html-escape من eac55ae. الملفات: `tools/publish_lesson.py` و`tests/test_publish_lesson.py` وصفحة الدرس 1-2 و`docs/decisions/ADR-0024-lesson-publication-tool.md` و`README.md` وهذا الدفتر وحدها.

Unknown قائم: متابعات (ر) السبع باقية في الأرشيف. وK1 وK8 قائمان. وقراران عند المالك: K4 في ADR-0024 (سقف 8KB لملف السياق)، وإدخال أداة استخراج النص إلى المستودع.

الخطوة التالية الواحدة: بعد دمج هذا الطلب يُسأل المالك قرار K4 ثم قرار أداة الاستخراج، كلٌّ بسؤال واحد يُجاب بنعم أو لا، ولا يُنشر درس جديد قبلهما.

شروط التوقف: HEAD لا ينحدر من eac55ae، أو بصمة مما سبق تخالف القياس، أو فشل يخالف 296 OK، أو `all --in-place` يعطي wrote=True، أو تغيير متتبَّع خارج ملفات النطاق، أو طلب كتابة تحت حدّ الأرشيف غير إلحاق العقد المنسوخ.

### عقد التسليم النشط — 2026-09-23 (ث) — قرار K4 من ADR-0024: إبقاء سقف 8KB وتقصير ملفي السياق وحراسة السقف باختبار

كلمة المالك الحاكمة: «المشروع هو منصة لتعليم البرمجة فلا يصح أن يكون لدينا شيء يعيبنا أو يأخذ علينا من طرف خارجي وكلهم سيكونوا داخل هذا المجال»، و«نشر الدروس بالتوالي والتتابع … بطرق بسيطة ينفع تتكرر بلا أي أخطاء فيما بعد»، و«لك الإذن والاعتماد الكامل منى … طالما كان لديك أدلة تجعلك متأكد بنسبة 100%»، و«ما يعيبنا أيضًا … طريقة استخدامنا لنماذج الذكاء الاصطناعي بشكل مستقل».

إذن المالك لقرار K4 نصًّا: «لك الإذن والاعتماد الكامل منى وضعته بيدك طالما كان لديك أدلة تجعلك متأكد بنسبة 100% وهذا هو الدافع الذى دفعنى لمحادثتى معك». فاتُّخذ القرار بالدليل المقيس أدناه، لا بسؤال نعم أو لا.

حالة (ت) من `git log --first-parent main` وفق `§20`: دُمج بطلب الدمج #76 في d48915b عن a868e21. ويُنقل (ت) حرفيًّا إلى ذيل الأرشيف.

baseline: main عند d48915b، و296 اختبارًا OK، و`verify_lesson` PASS، و`all --in-place` wrote=False أربع مرات لكل درس، وCI `verify-lessons.yml` على d48915b بنتيجة success. Confirmed locally.

القرار: السقف باقٍ ولا يُرفع. `ADR-0005` بحالة Accepted ولا ADR عدّل §10، و`ADR-0024` السطر 29 يعلنه نافذًا، ولا دليل في المستودع يبطل 8KB. وسبب التجاوز مقيس: الملفان نحو 7000 محرف، والعربي بايتان للمحرف في UTF-8.

حقائق متقادمة في ملفي السياق المنشورين صُحّحت في الطلب نفسه: الدرس 1-1 كان ينفي وجود `sitemap.xml` ورابط الرئيسة، وكلاهما قائم بالقياس. والدرس 1-2 كان يصف التهريب بأنه يُضاف لاحقًا بعد دمج #76، ويعدّ ADR أداة النشر غير مكتوب، وفيه «منالـManifest» بلا مسافة، وتنقصه جملة «وإن لم يكفك هذا الملف…».

التنفيذ: خمسة أقسام من `contextSections` في كل config (الحالة والقيود والمحسوم وغير المحسوم وكيف تستخدم) بتبديل نصي محروس لقيمة JSON الحرفية، لأن أي تسلسل مجرَّب لم يطابق بايتات الـconfig. وتحقق السكربت ألا يتغير مفتاح خارجها ولا عدد الأسطر. config الدرس 1-1 من 71465 إلى 68186 بايتًا، والدرس 1-2 من 51494 إلى 48003. وأُعيد توليد ملفي السياق بـ`render --in-place`: من 10756 إلى 7487، ومن 10694 إلى 7216، وبقيت صفحتا الدرسين بلا تغيير. وبقي الجدول والقيود الثلاثة وفصل المحسوم وفقرة «كيف تستخدم» وفق `CONTENT_INTAKE` §8.

الاختبار: `ContextPacketTests` في `tests/test_publish_lesson.py` (212 سطرًا CRLF) باختبارين: كل config في `tools/publish_configs/` يولّد ملف سياق أقل من 8000 بايت بلا `<svg`، وملف السياق الملتزم يطابق التوليد بايتًا ببايت. و298 اختبارًا OK، و`verify_lesson` PASS (0 errors)، و`all --in-place` wrote=False أربع مرات لكل درس. Confirmed locally.

بصمات sha256 بعد القرار، Confirmed locally: config الدرس 1-1 6fe3937be7294fe5d147b41d10241f573568df1c09d1a10dda1dbe59c58bd92a، وconfig الدرس 1-2 5327c714bc3ea3fd1ff68f2f4af527887b7693897398b95e34ded23e17d40167، وسياق الدرس 1-1 f322ecf596a965f922ac568c01145fd9d7d4120749d055345cad8030db37dc9e، وسياق الدرس 1-2 f5088edcede0a3569efe3103bf0025097373bc0405dccaa8f4d87b1ef3418d55، والاختبار 130a2b3b14ccec4e27caf168e922a0d92d23d8c4d174bc6acf160aa62d4f0c23. وبقيت صفحتا الدرسين والـmanifests والأداة كما قيّدها (ت).

وثائق في الطلب نفسه: سطر «الحالة» في K4 من ADR-0024، وتصحيح سطر K2 من «على الفرع» إلى «بطلب الدمج #76»، و`CONTENT_INTAKE.md` السطر 154، و`README.md` في عدد الاختبارات وجملة تغطية الأداة.

Unknown قائم: اختبار الكفاية بنموذج مستقل الذي يطلبه `ADR-0005` §10 لم يُجرَ. والسطر 29 وجملة الحجمين في K4 من ADR-0024 سجلّ حال عند c2df1d4 فلم يُلمسا. وK1 وK8 ومتابعات (ر) السبع قائمة. وقرار إدخال أداة الاستخراج إلى المستودع عند المالك.

إذن المالك القائم: إذن كامل بالكتابة والالتزام والدفع على فرع متى اكتمل الدليل. ويبقى خارجه: فتح طلب الدمج ودمجه، وتوسيع النطاق بلا موافقة صريحة، وأي تحرير تحت حدّ الأرشيف إلا إلحاق العقد المنسوخ بذيله حرفيًّا، و`git branch -D`، و`--force`، وتعديل `tools/verify_lesson.py`.

الفرع: fix/k4-context-cap من d48915b. الملفات: config الدرسين وملفا سياقهما و`tests/test_publish_lesson.py` و`docs/decisions/ADR-0024-lesson-publication-tool.md` و`docs/content/CONTENT_INTAKE.md` و`README.md` وهذا الدفتر وحدها.

الخطوة التالية الواحدة: بعد دمج هذا الطلب يُسأل المالك قرار إدخال أداة الاستخراج إلى المستودع بسؤال واحد يُجاب بنعم أو لا، ولا يُنشر درس جديد قبله.

شروط التوقف: HEAD لا ينحدر من d48915b، أو بصمة مما سبق تخالف القياس، أو فشل يخالف 298 OK، أو ملف سياق يبلغ 8000 بايت، أو `all --in-place` يعطي wrote=True، أو تغيير متتبَّع خارج ملفات النطاق، أو طلب كتابة تحت حدّ الأرشيف غير إلحاق العقد المنسوخ.

### عقد التسليم النشط — 2026-09-23 (خ) — قرار أداة الاستخراج: لا تدخل المستودع ولا خط النشر، وحراسة قائمة أدوات `tools/` باختبار

كلمة المالك الحاكمة: «المشروع هو منصة لتعليم البرمجة فلا يصح أن يكون لدينا شيء يعيبنا أو يأخذ علينا من طرف خارجي وكلهم سيكونوا داخل هذا المجال»، و«نشر الدروس بالتوالي والتتابع … بطرق بسيطة ينفع تتكرر بلا أي أخطاء فيما بعد»، و«لك الإذن والاعتماد الكامل منى … طالما كان لديك أدلة تجعلك متأكد بنسبة 100%»، و«ما يعيبنا أيضًا … طريقة استخدامنا لنماذج الذكاء الاصطناعي بشكل مستقل».

إذن المالك لهذا القرار نصًّا، ردًّا على سؤال أيوه أو لا: «لك الإذن والاعتماد الكامل منى وضعته بيدك طالما كان لديك أدلة تجعلك متأكد بنسبة 100% وهذا هو الدافع الذى دفعنى لمحادثتى معك». وطلبه في الجلسة نفسها نصًّا: «ممكن نراجع الـ commits السابقة أكيد هتوضحلنا حاجات تايهه عننا وتساعدنا فى القرار». والإذن مشروط بدليل يقين: «أيوه» لا يستوفيه، لأن الأداة لم تُرَ ومطابقتها 221/300 بلا تصنيف. و«لا» يستوفيه، لأنه لا يُدخل شيئًا ولا يحذف شيئًا ويُرجَع عنه بـADR.

حالة (ث) من `git log --first-parent main` وفق `§20`: دُمج بطلب الدمج #77 في 07d7f4a عن d48915b، والتزامه f8e0d18. ويُنقل (ث) حرفيًّا إلى ذيل الأرشيف.

baseline: main عند 07d7f4a بأبوين d48915b وf8e0d18، و298 اختبارًا OK، و`verify_lesson` PASS. Confirmed locally. وCI على 07d7f4a بنتيجة success: Reported في التسليم.

الدليل المقيس: لم يدخل `tools/` على أي مرجع في تاريخ Git إلا `browser_baseline.py` و`publish_lesson.py` و`verify_lesson.py` والقالبان، ولا ملف `.py` خارج `tools/` و`tests/`، ولا مسار باسم extract أو استخراج. والرسالة الوحيدة التي فيها extract هي 8ecb98f، وهي عن CSS. وجملة الأداة ظهرت أول مرة في 19c06f2 (نشر الدرس 1-2)، و221/300 في da3b4a6 (كتابة ADR-0024)، ورسالتاهما سطر عنوان بلا متن، فلا تصنيف لفرق المطابقة في أي موضع.

القرار: أداة استخراج النصوص لا تدخل المستودع ولا خط النشر. بنود أي درس تُكتب وتُراجَع في الـconfig وحده، وهو مصدر النشر الوحيد. وإدخالها لاحقًا يحتاج ADR جديدًا يصنّف فرق المطابقة بندًا بندًا. وفقرة الأداة باقية في «Unknown until measured» من ADR-0024 لأن الفرق لم يُصنَّف.

التنفيذ: في config الدرس 1-2 نُقلت جملة الأداة من `undecidedAr` إلى جملة قرار في `decidedAr` بتبديل نصي محروس لقيمة JSON الحرفية، وتحقق السكربت ألا يتغير مفتاح آخر ولا عدد الأسطر. وأُعيد توليد ملف السياق بـ`render --in-place` من 7216 إلى 7327 بايتًا، وبقيت صفحة الدرس بلا تغيير. وفي ADR-0024 استُبدلت «وقرار إدخالها معلَّق» بالقرار وسببه، وصُحّح سطر «الحالة» في K3 من «بتسعة اختبارات» إلى «باثني عشر اختبارًا»، لأن الملف كان فيه 11 بعد #77. وفي README عدد الاختبارات 299 وجملة التغطية.

الاختبار: `ToolInventoryTests` في `tests/test_publish_lesson.py` (230 سطرًا CRLF) باختبار واحد: ملفات Python تحت `tools/` هي المجموعة المسجلة وحدها، فأي أداة جديدة تحتاج ADR وتُضاف إلى القائمة في الطلب نفسه. و299 اختبارًا OK، و`verify_lesson` PASS (0 errors). Confirmed locally.

حقيقة مقيسة عن `all --in-place`: يطبع خمسة أسطر `wrote=`، أولها `inventory: /tmp/publish_all_manifest.json (wrote=True)` في كل تشغيل مقيس، وهو Manifest مؤقت خارج المستودع. والأربعة الباقية (صفحة الدرس وملف السياق والرئيسة و`sitemap.xml`) wrote=False لكل درس. فعبارة «wrote=False أربع مرات» في العقود السابقة تعني المخرجات الأربعة داخل المستودع. ولم يُغيَّر هذا السلوك لأنه خارج النطاق.

تصحيح للتسليم السابق: `CONTENT_INTAKE.md` §7 و§8 لا يذكران الأداة، ولا إصابة لـ«استخراج» في الملف كله. و«متابعات (ر) السبع» هي سطور «Unknown قائم» في عقد (ر) بالأرشيف، وليس فيها شيء عن الأداة.

بصمات sha256 بعد القرار، Confirmed locally: config الدرس 1-2 73efd25f0116e0021f9e0dd491cdabb58413a203a2e315039b64f323f30315aa، وسياق الدرس 1-2 6f06b8c8776bb4f7825eb187b8c89de4f303afd73b2586adf33ed5b43b1732ee، وADR-0024 472fade55a0e0086584fbe89ebf54b5683913efd27b9a93b9be176c86e18cd70، والاختبار 02c3e051f85aa090e2364bea60d6f654b148cc586443f2c71c5eb1167ef89379، وREADME ab6d8820ee4e72ffd972330f7a8d1092d3866e7a79639a473d2942ed4adcf31c. وبقيت صفحتا الدرسين والـmanifests والأداة وconfig الدرس 1-1 وملف سياقه كما قيّدها (ث).

Unknown قائم: اختبار الكفاية بنموذج مستقل الذي يطلبه `ADR-0005` §10 لم يُجرَ. وتصنيف فرق المطابقة 221/300 و9/22 لم يُجرَ. وK1 وK3 جزئيًّا وK5 إلى K8 قائمة. و`_patch_root_html` و`{{DISPLAY_NUMBER}}` بلا تهريب، وخاليان اليوم من المحارف الخطرة. وأرقام السطور في ADR-0024 مقيسة عند c2df1d4.

إذن المالك القائم: إذن كامل بالكتابة والالتزام والدفع على فرع متى اكتمل الدليل. ويبقى خارجه: فتح طلب الدمج ودمجه، وتوسيع النطاق بلا موافقة صريحة، وأي تحرير تحت حدّ الأرشيف إلا إلحاق العقد المنسوخ بذيله حرفيًّا، و`git branch -D`، و`--force`، وتعديل `tools/verify_lesson.py`.

الفرع: decision/extraction-tool-out من 07d7f4a. الملفات: config الدرس 1-2 وملف سياقه و`tests/test_publish_lesson.py` و`docs/decisions/ADR-0024-lesson-publication-tool.md` و`README.md` وهذا الدفتر وحدها.

الخطوة التالية الواحدة: بعد دمج هذا الطلب تُقرأ K1 من ADR-0024 (`all` لا يدعم درسًا جديدًا) ويُعالَج في طلب دمج مستقل مع اختبار، لأنه أول عائق أمام نشر الدرس التالي بخط متكرر.

شروط التوقف: HEAD لا ينحدر من 07d7f4a، أو بصمة مما سبق تخالف القياس، أو فشل يخالف 299 OK، أو ملف سياق يبلغ 8000 بايت، أو سطر wrote=True لمخرَج داخل المستودع من `all --in-place`، أو ملف `.py` تحت `tools/` خارج القائمة المسجلة، أو تغيير متتبَّع خارج ملفات النطاق، أو طلب كتابة تحت حدّ الأرشيف غير إلحاق العقد المنسوخ.

### عقد التسليم النشط — 2026-09-23 (ذ) — معالجة K1 من ADR-0024: `all` ينشئ Manifest الدرس الجديد في مساره القانوني، مع اختباره

كلمة المالك الحاكمة: «المشروع هو منصة لتعليم البرمجة فلا يصح أن يكون لدينا شيء يعيبنا أو يأخذ علينا من طرف خارجي وكلهم سيكونوا داخل هذا المجال»، و«نشر الدروس بالتوالي والتتابع … بطرق بسيطة ينفع تتكرر بلا أي أخطاء فيما بعد»، و«لك الإذن والاعتماد الكامل منى … طالما كان لديك أدلة تجعلك متأكد بنسبة 100%»، و«ما يعيبنا أيضًا … طريقة استخدامنا لنماذج الذكاء الاصطناعي بشكل مستقل».

إذن هذه الخطوة: الإذن القائم في (خ) بنصه، وK1 هي الخطوة التالية الواحدة المسماة فيه، فلم يُسأل المالك سؤالًا جديدًا.

حالة (خ) من `git log --first-parent main` وفق `§20`: دُمج بطلب الدمج #78 في 5e5fce2 عن 07d7f4a، والتزامه e1f8e36. وCI `verify-lessons.yml` على 5e5fce2 بنتيجة success بمخرج `parmaga-ci`. ويُنقل (خ) حرفيًّا إلى ذيل الأرشيف.

baseline: main عند 5e5fce2 بأبوين 07d7f4a وe1f8e36، و299 اختبارًا OK، و`verify_lesson` PASS، وبصمات (خ) الخمس مطابقة. Confirmed locally.

انحراف في التحقق بعد دمج #78: سكربت Python قسم الدفتر عند أول ورود لسلسلة حدّ الأرشيف في الملف كله، والسلسلة واردة داخل السطر 5 من المنطقة النشطة، فأعطى `STOP sums line count=0` قبل حذف الفرع. وأُعيد التحقق بمطابقة بداية السطر، فكانت البصمات مطابقة 5/5، ثم حُذف الفرع بـ`-d` من الطرفين. الدرس: كل سكربت يحدّ الأرشيف يطابق السلسلة في بداية السطر وحدها كما يفعل `awk`. ثم أزال `git fetch --prune` المرجعين origin/fix/k2-html-escape وorigin/fix/k4-context-cap، وهما لفرعين حذفهما المالك يدويًّا من GitHub بعد دمجهما، فلم يبق فرع محلي ولا بعيد غير main.

التنفيذ: في `cmd_all` بـ`tools/publish_lesson.py` أُضيف قبل المقارنة 12 سطرًا بلا حذف. إن غاب الـManifest القانوني فمع `--in-place` يُنشأ بـ`cmd_inventory(config_path, canonical)`، وهو أمر الخطوة 3 القديمة في D6 نفسه، ثم تكمل المقارنة و`render` و`patch` و`verify`. ومع `--output-dir` يقف بحالة خروج 1 بلا كتابة، لأن `render` يقرأ الـManifest من مساره القانوني وحده. وحين يوجد الـManifest تبقى المقارنة كما هي، وقيس ذلك بـ`all --output-dir` على الدرس 1-1: «all: manifest matches canonical» وPASS.

الاختبار: `AllNewLessonTests` في `tests/test_publish_lesson.py` (297 سطرًا CRLF) بثلاثة اختبارات على نسخة من الدرس 1-1 في جذر مؤقت، مع إبدال `REPO_ROOT` و`cmd_verify` داخل الاختبار وحده. الإنشاء مع `--in-place` يطابق الـManifest والصفحة وملف السياق والرئيسة و`sitemap.xml` الملتزمة بايتًا ببايت، والتشغيل الثاني يطبع wrote=False للمخرجات الأربعة داخل الجذر، و`--output-dir` بلا Manifest يعيد 1 ولا يكتب شيئًا. و302 اختبار OK، و`verify_lesson` PASS (0 errors)، و`all --in-place` wrote=False للمخرجات الأربعة داخل المستودع لكل درس. Confirmed locally.

وثائق في الطلب نفسه: في ADR-0024 الخطوة 3 من D6، وحالة خروج `all` الجديدة في D3، وسطر «الحالة» في K1 إلى «معالَج»، وسطر «الحالة» في K3 إلى خمسة عشر اختبارًا. وفي README عدد الاختبارات 302، وجملة التغطية، وجملة ADR-0024 في قائمة القرارات التي كانت تصف K1 وK2 قائمين.

لم يُلمس: جملة «القيود K1 إلى K8 قائمة» في قسم «Negative» من ADR-0024 سجلّ حال عند كتابته، ككل ما في ADR عدا سطور «الحالة»، على عرف (ث). وهي متقادمة بالقياس: K1 وK2 وK4 معالَجة، وK3 جزئي.

بصمات sha256 بعد المعالجة، Confirmed locally: الأداة e7dcc640702a2b75c209ac9229b02951a7e855e2f9cc9c0b883a63e75b4f706d، والاختبار beccecb92fe9d442f8a1d4d0cd3a94ac76fcd9f0fb1ceb2a947285ae4ea1df6f، وADR-0024 b7d17f95803b8e4c37ffc4c060efd745018c72fa195fc32bb85f2e6c34c60127، وREADME dc3d3d10522de397cd915b63fe9805834aa416e16ff9ea1bc0c9818c3d0a89fd. وبقيت صفحتا الدرسين والـmanifests وملفا السياق والـconfigs كما قيّدها (خ).

Unknown قائم: اختبار الكفاية بنموذج مستقل الذي يطلبه `ADR-0005` §10 لم يُجرَ. وتصنيف فرق المطابقة 221/300 و9/22 لم يُجرَ. وK3 جزئيًّا وK5 إلى K8 قائمة. و`_patch_root_html` و`{{DISPLAY_NUMBER}}` بلا تهريب، وخاليان اليوم من المحارف الخطرة. وأرقام السطور في ADR-0024 مقيسة عند c2df1d4، وما بعد السطر 438 من الأداة أُزيح 12 سطرًا بهذا الطلب. ولم يُمارَس `all` على درس جديد حقيقي بأصول جديدة.

إذن المالك القائم: إذن كامل بالكتابة والالتزام والدفع على فرع متى اكتمل الدليل. ويبقى خارجه: فتح طلب الدمج ودمجه، وتوسيع النطاق بلا موافقة صريحة، وأي تحرير تحت حدّ الأرشيف إلا إلحاق العقد المنسوخ بذيله حرفيًّا، و`git branch -D`، و`--force`، وتعديل `tools/verify_lesson.py`.

الفرع: fix/k1-all-new-lesson من 5e5fce2. الملفات: `tools/publish_lesson.py` و`tests/test_publish_lesson.py` و`docs/decisions/ADR-0024-lesson-publication-tool.md` و`README.md` وهذا الدفتر وحدها.

الخطوة التالية الواحدة: بعد دمج هذا الطلب تُقرأ K5 إلى K8 من ADR-0024 وموضعا `_patch_root_html` و`{{DISPLAY_NUMBER}}` بأمر قراءة واحد، ويُختار بالقياس أول ما يعيق نشر الدرس التالي بخط متكرر، ويُعالَج في طلب دمج مستقل مع اختبار.

شروط التوقف: HEAD لا ينحدر من 5e5fce2، أو بصمة مما سبق تخالف القياس، أو فشل يخالف 302 OK، أو سطر wrote=True لمخرَج داخل المستودع من `all --in-place`، أو ملف `.py` تحت `tools/` خارج القائمة المسجلة، أو تغيير متتبَّع خارج ملفات النطاق، أو طلب كتابة تحت حدّ الأرشيف غير إلحاق العقد المنسوخ.

### عقد التسليم النشط — 2026-09-23 (ض) — قسم «نشر درس جديد» في README: الخط المقيس الذي نُشر به الدرس 1-2، وقاعدة بنود D7 بصيغتها المقيسة

كلمة المالك الحاكمة: «المشروع هو منصة لتعليم البرمجة فلا يصح أن يكون لدينا شيء يعيبنا أو يأخذ علينا من طرف خارجي وكلهم سيكونوا داخل هذا المجال»، و«نشر الدروس بالتوالي والتتابع … بطرق بسيطة ينفع تتكرر بلا أي أخطاء فيما بعد»، و«لك الإذن والاعتماد الكامل منى … طالما كان لديك أدلة تجعلك متأكد بنسبة 100%»، و«ما يعيبنا أيضًا … طريقة استخدامنا لنماذج الذكاء الاصطناعي بشكل مستقل».

مسار القرار وكلام المالك في هذه الجلسة نصًّا: قُرئت K5 إلى K8 وصُنّفت كلها غير معيقة للنشر، فسُئل المالك أيوه أو لا عن نشر الدرس 1-3 بدل استكمال K3، فردّ بعبارة الإذن: «لك الإذن والاعتماد الكامل منى وضعته بيدك طالما كان لديك أدلة تجعلك متأكد بنسبة 100% وهذا هو الدافع الذى دفعنى لمحادثتى معك»، فاختير K3 لأنه يمكن الرجوع فيه. ثم قال: «أنا مش عاوز أكون بلف فى حلقة ودائرة حوالين نفسي - لسبب أن الدرس الثاني تم بشكل أوتوماتيك تماما مولد بالاسكريبتات اللى اتعملت -- فاهمنى !!» و«ممكن نبص على الـ commits السابقة لو هتوضحلنا أمور تفيدنا فى قرارنا» و«الدرس الثالث الأن موجود الأن على المسار: `I:\parmaga-content\assets\lessons\programming-ai-baccalaureate-2\term-1\chapter-01\lesson-03` 19 صفحة ضامنين الصفحة الافتتاحية»، فأُرجئ K3 وقُرئت أصول الدرس 1-3 بطلبه الصريح. ثم: «أي سؤل محتاج تسأله حوله لأمر من التيرمينال - فاهمنى!!». ثم: «احنا محتاجينع عشان منقعش فى نفس المشكلة مع الدروس القادمة نوثق المشروع كأبسط طريقة تشغيل ودا أكيد هيكون في أماكن محدده وأكيد من ضمنها ملف README -- فاهمنى!!» و«أنا مش عاوز أبدأ من الأول أو أبوظ المشروع -- ولكن !!»، فكان هذا الطلب.

حالة (ذ) من `git log --first-parent main` وفق `§20`: دُمج بطلب الدمج #79 في 9875394 عن 5e5fce2، والتزامه f605b55، وأبوا 9875394 مقيسان 5e5fce2 وf605b55. ونتيجة CI على 9875394 success مذكورة في التسليم ولم يُعرض مخرج `parmaga-ci` في هذه الجلسة، فهي Reported. ويُنقل (ذ) حرفيًّا إلى ذيل الأرشيف.

baseline: main عند 9875394، و302 اختبار OK، و`verify_lesson` PASS (0 errors)، و`all --in-place` بـf=4 وt=0 لكل من الدرسين، وبصمات الأداة والاختبار وADR-0024 مطابقة لـ(ذ). Confirmed locally.

تصنيف K5 إلى K8 بالقياس: لا يعيق أيٌّ منها نشر درس جديد. K5 يكتب `findings: []` ويكمل، وK6 يمس دقة معلومة مسجلة لا يتوقف عليها النشر، وK7 آمن داخل `all` بنصه، وK8 نظافة كود. ويعتمد `_patch_root_html` على سطر محجوز بصيغة `<p>رقم — عنوان</p>` في `index.html` (353 سطرًا CRLF)، وهو موجود لواحد وعشرين درسًا من 1-3 إلى 7-3 في السطور 131–163، ولا يحوي أي عنوان منها `&` أو `<` أو `>` أو علامة تنصيص. وهذا الاعتماد لم يكن يذكره ADR-0024 ولا README ولا الدفتر (0 إصابات لـplaceholder)، وصار مكتوبًا في الخطوة 3 من القسم الجديد.

دليل التاريخ: نُشر الدرس 1-2 في التزام واحد 19c06f2 من 21 ملفًا دُمج بـ#73 في c2df1d4. وقيمة `custodySnapshot` في config الدرس 1-2 هي 79cba74 في `parmaga-content`، وهو التزام من 15 ملف SVG. وأدخل #71 config الدرس 1-1 والأداة والقالبين، و#72 عدّل الأداة وحدها.

أداة استخراج بنود الدرس 1-2 لم تُوجد: البحث عن ملفات `.py` تحوي `transcript` تحت `/mnt/i` و`/home/amr` و`/tmp` بعمق 5 خارج `parmaga` أعطى صفرًا، ولا يذكر الدفتر موضعها (0 إصابات لـ«مسوّدة»، وإصابات 221/300 الأربع بلا مسار).

قاعدة D7 مقيسة على الأصول الملتزمة بأوامر مضمنة في الطرفية لم يدخل منها ملف المستودع: بعد ضم المسافات أعطى حذف كل بند خالٍ من الحروف 14/15 للدرس 1-2 لأنه حذف `✓` و`✗` في page-010، وأعطى حذف أرقام الترقيم وحدها بـ`[(\[]?\d{1,2}[)\].]?` 15/15، وأعطت صيغتها الموسعة `[(\[.]?\d{1,2}[)\].]?` 15/15 أيضًا. ووسم اللغة والاتجاه بوجود حرف عربي طابق المنشور في كل البنود المتطابقة نصًّا. والدرس 1-1 7/22 بالقاعدة، فبنوده أسبق من تسجيلها ولا تصلح مرجعًا لها. Confirmed locally.

أصول الدرس 1-3 في `parmaga-content` غير ملتزمة (`??`): 19 ملف SVG و211484 بايتًا، كلها CRLF، بأسماء page-001 إلى page-019، ومقاسها `1080|1350|0 0 1080 1350` كالدرسين، و394 عنصر `<text>`، منها 17 رقم ترقيم بالصيغة الموسعة، فيكون عدد البنود المتوقع 377، بلا عنصر فارغ. ولم يُطبع من الأصول نص إلا الرموز الخالية من الحروف. و`parmaga-content` لا يتتبع إلا `.gitattributes` (`*.svg -text`) والأصول.

التنفيذ: أُضيف قسم `## نشر درس جديد` في README قبل `## الاستضافة` مباشرة، 12 سطرًا بلا حذف (من 252 إلى 264 سطرًا CRLF)، وفيه سبع خطوات: العهدة في `parmaga-content` وبصمتها `custodySnapshot`، ثم نسخ الأصول، ثم الـconfig ومطابقته للسطر المحجوز، ثم البنود وفق D7 بصيغتها المقيسة، ثم `all --in-place`، ثم الأدلة، ثم التزام واحد. ولم يُلمس ADR-0024، لأن D7 ينص أصلًا على حذف «علامات الترقيم البصرية القصيرة المكوَّنة من أرقام وعلامات مثل `(1`» فالصيغة تفصيل تشغيل لا قرار جديد، ولأن ADR لا يُعدَّل فيه إلا سطر «الحالة». ولم يدخل README سكربت استخراج، التزامًا بقرار #78.

الاختبار: طلب وثائق وحدها بلا اختبار جديد، وعدد الاختبارات في README باقٍ 302. و302 اختبار OK، و`git -c core.whitespace=cr-at-eol diff --check` نظيف. Confirmed locally.

بصمات sha256، Confirmed locally: README d5dcb37605585d21580308c0bfcb89081179ab49dd71da635b6f6a20cd0b8835، والأداة e7dcc640702a2b75c209ac9229b02951a7e855e2f9cc9c0b883a63e75b4f706d، والاختبار beccecb92fe9d442f8a1d4d0cd3a94ac76fcd9f0fb1ceb2a947285ae4ea1df6f، وADR-0024 b7d17f95803b8e4c37ffc4c060efd745018c72fa195fc32bb85f2e6c34c60127. وبقيت صفحتا الدرسين والـmanifests وملفا السياق والـconfigs و`index.html` و`sitemap.xml` كما قيّدها (ذ).

Unknown قائم: اختبار الكفاية بنموذج مستقل الذي يطلبه `ADR-0005` §10 لم يُجرَ. وتصنيف فرق المطابقة 221/300 و9/22 لم يُجرَ. وK3 جزئي، وK5 إلى K8 قائمة غير معيقة. والصيغة الموسعة بـ`.1` لم تُمارَس على بنود منشورة، وأول ممارستها الدرس 1-3. وكون `|` (9 مرات في الدرس 1-3) و`!` (4 مرات) بندًا يُقرأ لقارئ الشاشة غير محسوم، والقاعدة تبقيهما. وأرشيف البرومبتات والملفات المجمعة الذي يطلبه `CONTENT_INTAKE` §9 غير موجود في `parmaga-content` لأي درس. وقسم «نشر درس جديد» لم يُمارَس بعد على درس، وصيغة البنود غير محروسة باختبار. ولم يُمارَس `all` على درس جديد حقيقي بأصول جديدة.

إذن المالك القائم: إذن كامل بالكتابة والالتزام والدفع على فرع متى اكتمل الدليل. ويبقى خارجه: فتح طلب الدمج ودمجه، وتوسيع النطاق بلا موافقة صريحة، وأي تحرير تحت حدّ الأرشيف إلا إلحاق العقد المنسوخ بذيله حرفيًّا، و`git branch -D`، و`--force`، وتعديل `tools/verify_lesson.py`.

الفرع: docs/lesson-publish-runbook من 9875394. الملفات: `README.md` وهذا الدفتر وحدهما.

الخطوة التالية الواحدة: بعد دمج هذا الطلب يُنشر الدرس 1-3 باتباع قسم «نشر درس جديد» في README خطوة خطوة، بدءًا بالتزام العهدة في `parmaga-content`، في طلب دمج مستقل. وكل خطوة تتعثر فيها تعليمات القسم تُصحَّح في README في الطلب نفسه.

شروط التوقف: HEAD لا ينحدر من 9875394، أو بصمة مما سبق تخالف القياس، أو فشل يخالف 302 OK، أو سطر wrote=True لمخرَج داخل المستودع من `all --in-place`، أو ملف `.py` تحت `tools/` خارج القائمة المسجلة، أو صيغة D7 لا تعيد بنود الدرس 1-2 في 15/15، أو تغيير متتبَّع خارج ملفات النطاق، أو طلب كتابة تحت حدّ الأرشيف غير إلحاق العقد المنسوخ.

### عقد التسليم النشط — 2026-09-24 (ظ) — نشر الدرس 1-3 بقسم «نشر درس جديد» في README: أول ممارسة للخط على درس جديد حقيقي

كلمة المالك الحاكمة: «المشروع هو منصة لتعليم البرمجة فلا يصح أن يكون لدينا شيء يعيبنا أو يأخذ علينا من طرف خارجي وكلهم سيكونوا داخل هذا المجال»، و«نشر الدروس بالتوالي والتتابع … بطرق بسيطة ينفع تتكرر بلا أي أخطاء فيما بعد»، و«لك الإذن والاعتماد الكامل منى … طالما كان لديك أدلة تجعلك متأكد بنسبة 100%»، و«ما يعيبنا أيضًا … طريقة استخدامنا لنماذج الذكاء الاصطناعي بشكل مستقل».

كلام المالك في هذه الجلسة نصًّا: «أيوه معنديش مشكلة اتعامل» ردًّا على طلب طباعة أول بند من كل صفحة من الأصول. وسؤال `pivotQuestionAr` بأيوه أو لا لم يُردّ عليه كتابةً، وشُغّل الأمر المشروط بـ«لو أيوه، شغّل الأمر»، فهو موافقة بالتنفيذ لا رد مكتوب. وبعد المراجعة المحلية بأمر قسم «التشغيل محليًا»: «كل حاجه بالنسبالى ظاهرة بشكل كويس - ممكن انت كمان يكون ليك نظرة معايا لعل وعسى تاخد بالك من حاجة أو حاجات أنا مش واخد بالى منها ودا أصل كلمة المساعدة».

حالة (ض) من `git log --first-parent main`: دُمج بطلب الدمج #80 في 3c678ed، وأبواه مقيسان 9875394 و7a038b2. ونتيجة CI على 3c678ed success رُئيت في `parmaga-ci`، Confirmed. ويُنقل (ض) حرفيًّا إلى ذيل الأرشيف.

baseline: main عند 3c678ed، و302 اختبار OK، و`verify_lesson` PASS (0 errors)، و`all --in-place` بـf=4 وt=0 للدرسين. Confirmed locally.

العهدة: التزام 13c78c885f709f9ef1a1fd59ee47fe143e1ee93d في `parmaga-content` على `main` مباشرةً كسابقَيه (ثلاثة التزامات بلا دمج)، أبوه 79cba74، و19 ملفًا و211484 بايتًا، وblob كل ملف مطابق للقرص، و`i/crlf w/crlf`. ولم يُدفع هو ولا 79cba74: `origin/main` عند 6bd7b72، و`ls-remote` من WSL يطلب اعتمادًا ولا `credential.helper`. وقائمة التحقق في `CONTENT_INTAKE` تشترط اللقطة محليًّا، و«لا تدخل `main`» في §9 يعني المستودع العام.

التنفيذ: فرع `publish/lesson-03` من 3c678ed، والأصول بـ`cp -p` مطابقة لـblob العهدة. والـconfig مولَّد بـ`json.dumps(indent=2, ensure_ascii=False)` بلا سطر أخير، وهو يعيد config الدرس 1-2 بايتًا ببايت، فلا يصح القول إن لا تسلسل يعيده. والبنود بقاعدة D7: 377 (173 ar و204 en)، ومورست الصيغة الموسعة أول مرة فحذفت 17 رقمًا. و`descriptionAr` أول بند كل صفحة كالدرس 1-2 (15/15)، و`displayTitleEn` من page-002، و`pivotQuestionAr` حرفيًّا من page-009 لأن page-002 بلا `؟`. و`extraNotes` و`contextSections` على مثال 1-2 بأرقام مقيسة، و`howToUseAr` مطابق.

التعثر وتصحيح README: ملف السياق 8316 بايتًا فأفشل `ContextPacketTests` لأن `CAP = 8000` (لا 8192)، و`all` لا يمنعه. فاختُصر النص المؤلَّف في الـconfig إلى 7824 بلا لمس الاختبار ولا الأداة، وأُعيد `all` فلم يتغير إلا ملف السياق. وأُضيف السقف إلى الخطوة 3 وبوابة المحتوى إلى الخطوة 6، داخل سطرين قائمين (264 سطرًا CRLF).

الأدلة، Confirmed locally: إعادة `all --in-place` بـf=4 وt=0 للدروس الثلاثة، و`verify_lesson` PASS (0 errors) لثلاثة مرشحين، و302 اختبار OK، و`diff --check` نظيف. وتحليل HTML يعيد بنود الـconfig 19/19 (والمرجع 1-2 15/15)، و19 صورة موجودة وalt كل منها `descriptionAr`، والـManifest بـschemaVersion 2 و`published` و19 صفحة و`custodySnapshot` العهدة، واستُبدل السطر 131 في الرئيسة برابط، ولـ`sitemap.xml` مدخل واحد.

بصمات sha256، Confirmed locally: README 2e7a80a0ff298d631b675577274bd7adfd2e844b01e1279f10401474e9879059، والـconfig f98b87c84618d4af7f6a756480f4f9ffa3c07ef081060013ef2cdec16e927bbf، والـManifest 8bb1a179e81b2593de81cbec8d8a53c6f51c383e8cdcb987572355646cde884f، والصفحة 860749b74d1c7d7e6f262a956bc9c334dd3792e5b6d4b5482572341c6e76eca8، وملف السياق fb6327312e58458a3ad1c721665e6410ed5371ecbabce838c86811bf44945c43، و`index.html` 18150db0a20183751925df2bea4088cffb77c2927abb6dd01fc180a0d2fb7753، و`sitemap.xml` b950d97fea6e23c75de38d1f677ec5c46a6f807928c7ca93d1ad33dfc8ab8d68. والأداة والاختبار وADR-0024 كما قيّدها (ض).

Unknown قائم: `|` المنفرد 10 مرات لا 9 كما في (ض)، وكله فاصل بين ترجمتين لعنوان واحد، وقراءته لقارئ الشاشة غير محسومة. وجدول الصفحات يزيد نحو 139 بايتًا للصفحة، فدرس أطول قد يتجاوز 8000. ودفع 79cba74 و13c78c8 إلى origin لم يجرِ، والنسخ الثلاث في `CONTENT_INTAKE` §2 غير مستوفاة. وبقية (ض) كما هي: `ADR-0005` §10، و221/300 و9/22، وK3 جزئي، وK5 إلى K8، وأرشيف §9، وصيغة البنود بلا اختبار.

إذن المالك القائم: إذن كامل بالكتابة والالتزام والدفع على فرع متى اكتمل الدليل. ويبقى خارجه: فتح طلب الدمج ودمجه، وتوسيع النطاق بلا موافقة صريحة، وأي تحرير تحت حدّ الأرشيف إلا إلحاق العقد المنسوخ بذيله حرفيًّا، و`git branch -D`، و`--force`، وتعديل `tools/verify_lesson.py`.

الفرع: publish/lesson-03 من 3c678ed. الملفات 27: أصول الدرس 1-3 الـ19، والـconfig، والـManifest، والصفحة، وملف السياق، و`index.html`، و`sitemap.xml`، وREADME، وهذا الدفتر.

الخطوة التالية الواحدة: بعد دمج هذا الطلب يُنشر الدرس 1-4 بقسم «نشر درس جديد» نفسه في طلب مستقل، متى وُضعت أصوله في `parmaga-content`. وكل تعثر في التعليمات يُصحَّح في README في الطلب نفسه.

شروط التوقف: HEAD لا ينحدر من دمج هذا الطلب، أو بصمة تخالف ما سبق، أو فشل يخالف 302 OK، أو wrote=True لمخرج داخل المستودع في إعادة `all`، أو ملف سياق 8000 بايت فأكثر، أو `.py` تحت `tools/` خارج القائمة، أو تغيير متتبَّع خارج النطاق، أو كتابة تحت حدّ الأرشيف غير إلحاق العقد المنسوخ.

### عقد التسليم النشط — 2026-09-24 (غ) — نشر الدرس 1-4 بقسم «نشر درس جديد» في README: ثاني ممارسة للخط، وتصحيح الخطوتين 1 و4

كلمة المالك الحاكمة: «المشروع هو منصة لتعليم البرمجة فلا يصح أن يكون لدينا شيء يعيبنا أو يأخذ علينا من طرف خارجي وكلهم سيكونوا داخل هذا المجال»، و«نشر الدروس بالتوالي والتتابع … بطرق بسيطة ينفع تتكرر بلا أي أخطاء فيما بعد»، و«لك الإذن والاعتماد الكامل منى … طالما كان لديك أدلة تجعلك متأكد بنسبة 100%»، و«ما يعيبنا أيضًا … طريقة استخدامنا لنماذج الذكاء الاصطناعي بشكل مستقل».

كلام المالك في هذه الجلسة نصًّا: «أيوه تمام ولو فيه طريقة أنظف وأسهل يكون أفضل» ردًّا على طلب طباعة بنود `؟`. و«صيغ فعلا خطوة في README بيقول منين ييجي pivotQuestionAr لما الصفحة الثانية مايكونش فيها سؤال.». و«اعتمد طالما كان لديك تصور كامل صحيح» ردًّا مكتوبًا على سؤال نص الخطوة 4 والسؤال المحوري من page-008، وهو موافقة مشروطة لا «أيوه» حرفية، واستُوفي شرطها بقراءة هيكل config الدرس 1-3 كاملًا قبل الكتابة. وبعد المراجعة المحلية: «كل شيء يعمل بشكل جيد رؤية العين - اعمل الفحص المرافق وفي مرحلة الدمج ابقى صيغلى التايتل والوصف مع/ثم أوامر التيرمينال».

حالة (ظ) من `git log --first-parent main`: دُمج بطلب الدمج #81 في 0eda728، وأبواه مقيسان 3c678ed و7551ab4. ونتيجة CI على 0eda728 success رُئيت في `parmaga-ci`، Confirmed. ويُنقل (ظ) حرفيًّا إلى ذيل الأرشيف. وتصحيح مقيس: الدرس التالي كان 1-4، أول سطر محجوز في `index.html` (السطر 132) وأصوله وحدها في مجلد `lesson-04`، فصحّ (ظ) وبطل ظن التسليم أنه 2-1. وريموت `parmaga` SSH وريموت `parmaga-content` HTTPS بـ`git remote -v`. والأسطر المحذوفة الـ22 في #81 بـ`diff --numstat 3c678ed 0eda728`: 19 في الدفتر (عرض Git لاستبدال العقد)، و2 في README، و1 في `index.html`.

baseline: main عند 0eda728 بـCI success. ولم تُشغَّل الاختبارات على main قبل التفرع، وعلى الفرع أعادت إعادة `all --in-place` الدروس 1-1 و1-2 و1-3 بـf=4 وt=0، فلم يتغير منشور سابق. Confirmed locally.

العهدة: التزام 89d9694f86572386d070b8e1988d63fcb4cf5c73 في `parmaga-content` على `main` مباشرةً كسوابقه، أبوه 13c78c8، و18 ملفًا و178684 بايتًا، وبصمة الشجرة ce345e064cfd9a01a3dc34354ec6c23c49463fc61599666ec08e7f2d31cf0a97، وblob كل ملف مطابق للقرص، و`i/crlf w/crlf`. ورسالته مبنية من رسالة 13c78c8 كاملةً بثلاثة تبديلات محروسة ومطابقة للمسجلة. ولم يُدفع: `origin/main` هناك عند 6bd7b72.

التنفيذ: فرع `publish/lesson-04` من 0eda728، والأصول بـ`cp -p` مطابقة لـblob العهدة، و`text: unset`. والـconfig (57049 بايتًا و1414 سطرًا، LF بلا سطر أخير) مولَّد بمنشئ أعاد صفحات 1-3 19/19 وصفحات 1-2 قبل بنائه، وأرقام ملاحظاته بدالة قياس طابقت ملاحظات 1-3 المنشورة أولًا. والبنود بقاعدة D7: 245 (119 ar و126 en)، بلا رقم ترقيم ولا عنصر فارغ. و`displayTitleAr` مطابق للسطر المحجوز، ونصه في page-002 «القضايا الأخلاقية المتعلقة بالذكاء الاصطناعي»، فلم تُغيَّر الرئيسة وسُجّل الفرق في `extraNotes`. و`displayTitleEn` «Ethical Issues with AI» من page-002، و`pivotQuestionAr` البند 13 من page-008 حرفيًّا.

التعثر وتصحيح README: وقف أمر العهدة الأول بحارسه بلا كتابة لأن لرسالة 13c78c8 نصًّا تحت العنوان، فأُضيف إلى الخطوة 1 بناء الرسالة من رسالة الدرس السابق كاملةً. وقاعدة آلية مقترحة لـ`pivotQuestionAr` أعادت درسين من ثلاثة (سؤال 1-3 فيه ثلاث `؟`، و`؟` داخل مدى الحروف العربية فمرّ بند `؟` منفرد)، فلم تُكتب، وكُتب في الخطوة 4 أن لا قاعدة آلية وأنه اقتراح المنفّذ ورد المالك المكتوب. والإضافتان في آخر سطرين قائمين، 264 سطرًا CRLF.

الأدلة، Confirmed locally: أول `all --in-place` أنشأ الـManifest في مساره وكتب الصفحة والسياق والرئيسة و`sitemap.xml`، وإعادته بـf=4 وt=0 للدروس الأربعة، و`verify_lesson` PASS (0 errors) لأربعة مرشحين، و302 اختبار OK، و`diff --check` نظيف، وملف السياق 7793 بايتًا. والفحص المرافق: تحليل HTML يعيد بنود الـconfig 18/18 (والمرجعان 15/15 و19/19)، و18 صورة موجودة وalt كل منها `descriptionAr`، و`<title>` والـcanonical للدرس 1-4، والـManifest بـschemaVersion 2 و`published` و18 صفحة و`custodySnapshot` العهدة و`sourceFileName==file` 18، ولا بقية لـ1-3 في الصفحة ولا السياق، واستُبدل السطر 132 في الرئيسة برابط، ولـ`sitemap.xml` مدخل واحد.

بصمات sha256، Confirmed locally: README a1ba6d6760f62ce90ab6cc8480e9e084500dba930d7b9396e58a4391e3f0aa49، والـconfig 4a87ec0bc0608b0e6a482df824a1decdb3d98547307466afce0843cec5377f7b، والـManifest e0587192e36b0a9ead91b8f90a49df933f4d079b143ac9712e49e735f6163fd4، والصفحة 85728c8fdc0ac687e1da05ac263e9a6bcb1138bbe31bb27a4622956417d2d068، وملف السياق d723053be999f4e34d6a4abe11c5e8d41db11b6d4d36be689f7066993cb41c91، و`index.html` cf83380dcbdc1c64676891c1f6e46b2c4c95aa481bb070b34abd9c38d2f0f1f5، و`sitemap.xml` 1af35f1d5a2246cc39f1c6dc74f8ae29d4380be3688f4b524bab826b89a08843. والأداة والاختبار وADR-0024 كما قيّدها (ض)، و`tools/verify_lesson.py` 97d41de398a0f52ffaa52cf72e8896b00775c2043ea284dc14d5b34e4d0b88ea ولم يقيّدها (ض).

Unknown قائم: `؟` منفرد مرتين في page-008 بـar وrtl (ومثله `1-C، 2-C` في page-011 من 1-2)، وقراءته لقارئ الشاشة غير محسومة كـ`|` المنفرد 10 مرات في 1-3، وعلاجهما إن تقرر في قالب التوليد لا في الأصول. ودفع 79cba74 و13c78c8 و89d9694 إلى origin لم يجرِ، والنسخ الثلاث في `CONTENT_INTAKE` §2 غير مستوفاة. ولم يُمارَس `all` على أول درس في فصل جديد. وتسمية العقد بعد (غ)، آخر حروف أبجد، غير محسومة. وبقية (ظ) كما هي: `ADR-0005` §10، و221/300 و9/22، وK3 جزئي، وK5 إلى K8، وأرشيف §9، وصيغة البنود بلا اختبار.

إذن المالك القائم: إذن كامل بالكتابة والالتزام والدفع على فرع متى اكتمل الدليل. ويبقى خارجه: فتح طلب الدمج ودمجه، وتوسيع النطاق بلا موافقة صريحة، وأي تحرير تحت حدّ الأرشيف إلا إلحاق العقد المنسوخ بذيله حرفيًّا، و`git branch -D`، و`--force`، وتعديل `tools/verify_lesson.py`.

الفرع: publish/lesson-04 من 0eda728. الملفات 26: أصول الدرس 1-4 الـ18، والـconfig، والـManifest، والصفحة، وملف السياق، و`index.html`، و`sitemap.xml`، وREADME، وهذا الدفتر.

الخطوة التالية الواحدة: بعد دمج هذا الطلب يُنشر الدرس التالي بقسم «نشر درس جديد» نفسه في طلب مستقل، متى وُضعت أصوله في `parmaga-content`. ورقمه أول سطر محجوز في `index.html` بعد الدمج (يظهر الآن 2-1 في السطر 135)، ومساره مجلد الأصول الجديد، فإن اختلفا فسؤال واحد للمالك بأيوه أو لا. وإن كان أول درس في فصل جديد فمجلد الـconfig جديد، والخطوة 5 تكشفه بحالة خروجها.

شروط التوقف: HEAD لا ينحدر من دمج هذا الطلب، أو بصمة تخالف ما سبق، أو فشل يخالف 302 OK، أو wrote=True لمخرج داخل المستودع في إعادة `all`، أو ملف سياق 8000 بايت فأكثر، أو `.py` تحت `tools/` خارج القائمة، أو تغيير متتبَّع خارج النطاق، أو كتابة تحت حدّ الأرشيف غير إلحاق العقد المنسوخ.

### عقد التسليم النشط — 2026-09-26 (L2-1) — نشر الدرس 2-1، أول درس في فصل جديد، بقسم «نشر درس جديد» مع تصحيح الخطوات 1 و3 و4

كلمة المالك الحاكمة: «المشروع هو منصة لتعليم البرمجة فلا يصح أن يكون لدينا شيء يعيبنا أو يأخذ علينا من طرف خارجي وكلهم سيكونوا داخل هذا المجال»، و«نشر الدروس بالتوالي والتتابع … بطرق بسيطة ينفع تتكرر بلا أي أخطاء فيما بعد»، و«لك الإذن والاعتماد الكامل منى … طالما كان لديك أدلة تجعلك متأكد بنسبة 100%»، و«ما يعيبنا أيضًا … طريقة استخدامنا لنماذج الذكاء الاصطناعي بشكل مستقل».

كلام المالك نصًّا: «الخطوة التالية والمسار الأن عليه الدرس التالي: `I:\parmaga-content\assets\lessons\programming-ai-baccalaureate-2\term-1\chapter-02\lesson-01`». وردًّا على سؤال الأوصاف التسعة والسؤال المحوري وREADME: «أنا ما يهمنى تصدر الـ seo للطالب عندما يبحث عنى او نماذج الذكاء الإصطناعي عندما تبحث داخل الموقع - وكمان الوحدة الثانية وبداية هذا الدرس حتى لو متغير عن اللى فات فالدرس دا هو الأساس اللى هيتعمل زيه كل الدروس القادمة وكمان فى مرحلة هيعدل كل الدروس السابقة لتكون بنفس الهيئة بتاعته تقريبا وهي هيئة كتاب الوزارة اللى لازم أتبعه - وبالنسبه لأسئلتك انا موافق بما يتناسب مع طموحي»، موافقة مشروطة استُوفيت ببقاء النص كاملًا في البنود وملف سياق دون 8000. و«موضوع تعديل أصول الدروس الأربعة للوحدة الأولي دا هيكون اخر حاجة بعد نشر كل الوحدات والدروس الباقية» و«احنا دلوقتى مركزين فى الدرس الأول فى الوحدة الثانية فقط لاغير». وبعد المراجعة المحلية: «كل شيء يعمل بشكل جيدا جدا تماما - ماعدا وهذا أهم شيء وهو محاكاة الكتابة حيث لاتعمل كما تعمل على الدروس الأربعة الأخري حيث فى هذا الدرس عند الكتابة يظهر كلام بشكل مباشر فى غير أماكنه وتشغيل الكتابة يكتب الكلام الناقص ويزيح الكلام ليصل إلى مكانه - مش عارف اوضحلك ولكن اكتشف بنفسك - ولابد من حل هذا الأمر». وردًّا على التشخيص: «ممكن نسجلها كخطوة تالية مستقلة». وعلى تسمية العقود: «أيوه - ممكن نكتب جنبها الحروف الأولى لكلمة Lesson عشان نميزه ومنقعش فى المشكلة دي مرة أخري».

حالة (غ): دُمج بـ#82 في d4244ca، أبواه 0eda728 و4f20557، وCI success رآها المالك في `parmaga-ci`، Confirmed، ونُقل (غ) حرفيًّا إلى ذيل الأرشيف. baseline: إعادة `all` للدروس 1-1 إلى 1-4 على الفرع بـf=4 وt=0.

العهدة: 1d9a5f2c54c1e9f53db8820228053ac6271db035 في `parmaga-content`، أبوه 89d9694، و17 ملفًا و152407 بايتات، وشجرة مجلده f4ec0c0a48460eeb625ab9ea45e69547bdec6129، وblob كل أصل مطابق للقرص. ولم يُدفع، و`origin/main` هناك 6bd7b72.

التنفيذ: الـconfig (49088 بايتًا، LF بلا سطر أخير) من config 1-4 بتبديلات محروسة، بعد أن أعاد منشئ الصفحات 1-3 و1-4 وطابقت دالة القياس ملاحظات 1-4. البنود 177، والسؤال page-003 [3] بلا تسميته، وتسعة أوصاف مؤلَّفة (774 بايتًا).

التعثرات: عنوان العهدة واسم الفرع بـ`chapter-02/lesson-01` لتغيّر الفصل. وأخطأ التسليم في موضعي السؤال والعنوان الإنجليزي وفي أوصاف 1-1 (page-001 وpage-002 مؤلَّفان)، فأوقف الحارس أول أمر كتابة بلا كتابة.

README في آخر ثلاثة أسطر قائمة، 264 سطرًا CRLF: الخطوة 1 رقم الفصل والفرع، والخطوة 3 `wc -c` للسياق خارج `chapter-01`، والخطوة 4 `descriptionAr` وتسمية السؤال و`displayTitleEn`.

الأدلة، Confirmed locally: إعادة `all` f=4 وt=0 للدروس الخمسة، و`verify_lesson` PASS لخمسة، و302 OK، و`diff --check` نظيف، والسياق 7748 بايتًا. والفحص المرافق: البنود 17/17 (والمرجعان 19/19 و18/18)، و17 صورة alt كل منها `descriptionAr`، والـSEO والـManifest، وصفر `&` غير مهرَّب، ولا بقية لـ1-4.

بصمات sha256، Confirmed locally: README c60067e80429cd611f3d2bbe05159dd3ee24ef1aedfb8d4b0952cb8bdfbbb566، والـconfig dae790efbc8eeeb84dd7025291e204fb89958fd27a769051e70db7e68805f0db، والـManifest 78d9e6f1cbae9a2c29fc5590396a2de3e243eac3c602471aa2b4997b01b4a75a، والصفحة eb9485957b87b1f5686779bf8c7b1cd4a388a79dd7c96676d6c10a924a603949، والسياق df9b4be89256d83e0b3802c8ee6c9574fd017c9954c2125dde3addb7320ad16e، و`index.html` 81f3b1159ea64d1c2acb48d152a737d4dc360880bd84e0cb4a62b8f0b2e31670، و`sitemap.xml` c9a3e08795f12f24cea5503fb8b73610f0be62601d464f4a8692759ee89b7b22. والأداة والاختبار وADR-0024 و`verify_lesson.py` بلا تغيير عن (غ).

Unknown قائم: `collectTextUnits` في `assets/js/lesson-viewer.js` يتخطى (السطر 426) كل `tspan` فيه `tspan` متداخل، فيظهر نص السطر قبل كتابته ثم يُزاح: 160 سطرًا في 2-1، و3 في 1-1 و2 في 1-2 و1 في 1-4. ولا Structured Data. وتعديل أصول الفصل الأول آخر المشروع. و`CONFIG_DIR` وبقية (غ) كما هي.

إذن المالك القائم: إذن كامل بالكتابة والالتزام والدفع على فرع متى اكتمل الدليل. ويبقى خارجه: فتح طلب الدمج ودمجه، وتوسيع النطاق بلا موافقة صريحة، وأي تحرير تحت حدّ الأرشيف إلا إلحاق العقد المنسوخ بذيله حرفيًّا، و`git branch -D`، و`--force`، وتعديل `tools/verify_lesson.py`.

الفرع: publish/chapter-02-lesson-01 من d4244ca. الملفات 25: الأصول الـ17، والـconfig، والـManifest، والصفحة، والسياق، و`index.html`، و`sitemap.xml`، وREADME، وهذا الدفتر.

الخطوة التالية الواحدة: إصلاح `collectTextUnits` في طلب دمج مستقل يُراجَع على 2-1 والصفحات المتأثرة في 1-1 و1-2 و1-4. ثم الدرس التالي، أول سطر محجوز (الآن 2-2 في السطر 136).

شروط التوقف: HEAD لا ينحدر من دمج هذا الطلب، أو بصمة تخالف ما سبق، أو فشل يخالف 302 OK، أو wrote=True داخل المستودع، أو سياق 8000 بايت فأكثر بـ`wc -c`، أو `.py` جديد تحت `tools/`، أو خلط إصلاح العارض بنشر درس، أو كتابة تحت حدّ الأرشيف غير إلحاق العقد.

### عقد التسليم النشط — 2026-09-26 (V-L2-1) — إصلاح كتابة سطور `tspan` المتداخل في `collectTextUnits` بالعارض، في طلب مستقل بلا نشر درس

كلمة المالك الحاكمة: «المشروع هو منصة لتعليم البرمجة فلا يصح أن يكون لدينا شيء يعيبنا أو يأخذ علينا من طرف خارجي وكلهم سيكونوا داخل هذا المجال»، و«نشر الدروس بالتوالي والتتابع … بطرق بسيطة ينفع تتكرر بلا أي أخطاء فيما بعد»، و«لك الإذن والاعتماد الكامل منى … طالما كان لديك أدلة تجعلك متأكد بنسبة 100%»، و«ما يعيبنا أيضًا … طريقة استخدامنا لنماذج الذكاء الاصطناعي بشكل مستقل».

كلام المالك نصًّا: «خلينا نجرب اللى بتقوله على فرع منفصل» ردًّا على سؤال التعديل وتغيير بصمة العارض في الاختبارين بلا اختبار ولا ADR جديد. و«كل شيء يعمل كما خطط له». وبعد المراجعة على localhost: «شوفت والنتيجة كانت ممتازة بصراحة - شكرا لك - خلينا نقفل هذه الخطوة بشكل احترافي لنذهب للخطوة التالية الدروس القادمة». و«واسم العقد هسيبك تختاره بناء على المبدأ الجديد احنا عملنا فى العقد السابق L2-1 ليكون L يرمز للدرس ورقمه فاتبع نفس الطريقة من الأن فصاعدا».

حالة (L2-1): دُمج بـ#83 في dbc9f48، أبواه d4244ca و4d9e778، وCI success (run 36262898949) رآها المالك في `parmaga-ci`، Confirmed، ونُقل (L2-1) حرفيًّا إلى ذيل الأرشيف.

العهدة: لا عهدة، فالطلب إصلاح عارض بلا درس. والتزامات العهدة الأربعة في `parmaga-content` غير مدفوعة كما في (L2-1)، بلا قياس جديد.

التنفيذ: في `collectTextUnits` حلّ محل السطر 426 تخطي كل `tspan` أبوه `tspan`، ومرور السطر الذي فيه متداخل على أبنائه بترتيب المستند: عقدة النص تدخل الخطة `isTextNode` والمتداخل سطرًا. العارض 1615 سطرًا CRLF، ولم تتغير `runPlan` و`typeLine` و`movePen` و`restoreAll` و`applyReduced`. ومحاكاة Python على 91 صفحة قبل الكتابة: القديمة تُسقط 3209 أحرف، والجديدة صفر ناقص وصفر مكرر.

التعثرات: بصمة العارض مثبتة في اختبارين حارسين لطلبات قديمة فاستُبدلت بإذن المالك. وحُصر قياس SVG في `assets/lessons/` بعد `IndexError`. ونقص التسليم ثلاثة أشكال في 2-1 والمجموع 160 صحيح. و`all --in-place` يكتب `/tmp/publish_all_manifest.json` بـ`wrote=True` خارج المستودع، فـt يُعدّ داخله وحده. وأوقف الحارس أول أمر كتابة بلا كتابة لأن ذيل الدفتر بلا سطر فارغ أخير (المقيس 0 لا 1).

الوثائق: لا تغيير في README ولا ADR، ومنع لمس العارض في ADR-0014 وADR-0019 وADR-0022 مقيد بمراحلها. و`(V1)` مستعمل في f990782، فالاسم `(V-L2-1)`: V للعارض ورقم الدرس الذي كشف العيب، وعقد الدرس القادم (L2-2).

الأدلة، Confirmed locally: `all --in-place` للدروس الخمسة exit=0 وf=4 وt=0 داخل المستودع، و`verify_lesson` PASS، و302 OK، و`diff --check` نظيف. ومراجعة المالك بعينه على localhost: «ممتازة».

بصمات sha256، Confirmed locally: العارض 4883311fc16bd6c703e1f1cb1a4509aff8d37f0fe89e0f30f97ce3b59028040e، و`test_lesson_board_contract.py` ed5f8d207d429759b257d718a7ee94ab1a1202eb518c4fd2dfd934c943b304af، و`test_install_promotion_contract.py` e07dffceba5575c7703e3c44e60f0d06fa511483142b7059cbd6ea99ecddc864. وبقية بصمات (L2-1) بلا تغيير.

Unknown قائم: لا اختبار آلي يرى الحركة. وقراءة `؟` و`1-C، 2-C` و`|` لقارئ الشاشة، و`CONFIG_DIR`، وStructured Data، وأصول الفصل الأول آخر المشروع، وبقية (غ) كما هي.

إذن المالك القائم: إذن كامل بالكتابة والالتزام والدفع على فرع متى اكتمل الدليل. ويبقى خارجه: فتح طلب الدمج ودمجه، وتوسيع النطاق بلا موافقة صريحة، وأي تحرير تحت حدّ الأرشيف إلا إلحاق العقد المنسوخ بذيله حرفيًّا، و`git branch -D`، و`--force`، وتعديل `tools/verify_lesson.py`.

الفرع: fix/viewer-nested-tspan من dbc9f48. الملفات 4: العارض والاختباران وهذا الدفتر.

الخطوة التالية الواحدة: الدرس 2-2 (السطر 136 في `index.html`) بقسم «نشر درس جديد» في README، ومساره يحدده المالك، ويُقاس فيه عدد سطور `tspan` المتداخل.

شروط التوقف: HEAD لا ينحدر من دمج هذا الطلب، أو بصمة تخالف ما سبق، أو فشل يخالف 302 OK، أو wrote=True داخل المستودع، أو سياق 8000 بايت فأكثر بـ`wc -c`، أو `.py` جديد تحت `tools/`، أو خلط نشر درس بإصلاح، أو كتابة تحت حدّ الأرشيف غير إلحاق العقد.

### عقد التسليم النشط — 2026-09-27 (L2-2) — نشر الدرس 2-2 «تصميم أمن الشبكات» بقسم «نشر درس جديد» مع قاعدة السؤال الرئيسي في الخطوة 4

كلمة المالك الحاكمة: «المشروع هو منصة لتعليم البرمجة فلا يصح أن يكون لدينا شيء يعيبنا أو يأخذ علينا من طرف خارجي وكلهم سيكونوا داخل هذا المجال»، و«نشر الدروس بالتوالي والتتابع … بطرق بسيطة ينفع تتكرر بلا أي أخطاء فيما بعد»، و«لك الإذن والاعتماد الكامل منى … طالما كان لديك أدلة تجعلك متأكد بنسبة 100%»، و«ما يعيبنا أيضًا … طريقة استخدامنا لنماذج الذكاء الاصطناعي بشكل مستقل».

كلام المالك نصًّا: «الدرس التالي موجود على المسار: `I:\parmaga-content\assets\lessons\programming-ai-baccalaureate-2\term-1\chapter-02\lesson-02`». وعن السؤال: «دائما أي صفحة هيكون مكتوب فيها (السؤال الرئيسي) من صفحات المصدر هنعتمده بلا نقاش وشرط ذلك هو وجود إجابته فى أواخر صفحات المصدر لكل درس منفرد». و«موضوع حجز آخر 12% معدش إلزامي من أول الوحدة الثانية». و«فارجوا فى الدروس التالية أن يكون الموضوع يتم بصورة أسهل من ذلك - طبعا دا مايخلش من الإجراءات بتاعتنا للسلامة ولكن الموضوع محتاجه يتم بخطوات بسيطة ومدروسة وهذا هو سبب المشروع وأدواته». وعن page-003: «أنا عدلت الأصل وشكرا على الملاحظة - لأنى مكنتش هاخد بالى منها» و«أنا حدثت `parmaga-content` أيضا - فلا داعى للرجوع خطوة للوراء». وبعد المراجعة على localhost: «كل الملاحظات تم التأكد من صحتها» و«الإحالة بقت «2-1» وكل حاجه شايفها ع الهوست ممتازة».

حالة (V-L2-1): دُمج بـ#84 في 05c39b3، أبواه dbc9f48 و381cccb، وCI success (run 36268263632) رآها المالك في `parmaga-ci`، Confirmed، ونُقل (V-L2-1) حرفيًّا إلى ذيل الأرشيف.

العهدة: 50753b1d6e494863729564439c69579bd48b9009 في `parmaga-content`، أبوه 1d9a5f2، و17 ملفًا و161598 بايتًا، وشجرة مجلده 928b436762590e2578cf26a39e5aa9e86a526b19، وblob كل أصل مطابق للقرص، وهو 3697a0c معدَّلًا محليًّا بتصحيح المالك page-003 وبالرسالة نفسها. ولم يُدفع، و`origin/main` هناك 6bd7b72.

التنفيذ: الـconfig (41892 بايتًا، LF بلا سطر أخير) من config 2-1 بعد أن أعاد منشئ البنود 2-1 في 17/17. البنود 138، ووصف كل صفحة أول بند فيها، و`displayTitleAr` من سطر الرئيسة لا من page-001 («أمان»)، والسؤال page-004 [2] بلا تسميته، والمتوسط 9505 بالتقريب إلى الأدنى. و`tspan` المتداخل 122 سطرًا بلا شكل غير مغطى.

التعثرات: أحالت page-003 إلى الدرس 1-2 بدل 2-1 فصحّحه المالك في المستودعين وعُدّل التزام العهدة وأُعيد النشر. وثلاث كلمات في page-004 عند y=1194 تحت الحد 1188 سُجلت بقرار المالك. وعدّ `status` بلا استبعاد `__pycache__` أعطى 27 لا 17. وحارس «(L2-2) غير مستعمل» أوقف الأمر الأخير بلا كتابة لأن الاسم محجوز نصًّا في (V-L2-1)، فصار الشرط على العناوين.

README في الخطوة 4، 264 سطرًا CRLF: `pivotQuestionAr` هو السؤال بعد تسمية «السؤال الرئيسي: » في أي صفحة متى كانت إجابته في أواخر الدرس، وتعيد 2-1 و2-2، وإلا فبند page-002.

الأدلة، Confirmed locally: إعادة `all` للدروس الستة exit=0 وf=4 وt_repo=0 وt_tmp=1، و`verify_lesson` PASS لستة، و302 OK، و`diff --check` نظيف، والسياق 7978 بايتًا. ومراجعة المالك بعينه كما في نصه.

بصمات sha256، Confirmed locally: README f6911f195d1599c20be5628318e3d473b25b55ddc3134e752f3ac987170197bc، والـconfig 8a3f6d0329bd97cd36be3ce992923bde1156c258922a218826a606e3d9b93b7a، والـManifest 0abec6db8956173d469c08aad076e24caa58e13e1ce68db0024527b60ced4356، والصفحة 0845d2099dfa88857634dbb07557ff0d3859f41a3244bd3bd019362f0de0868f، والسياق 75b2c1eabac1f58ec6094377bb7e3df956f85fdf43dc3d2a0af4bb9bedebecf5، و`index.html` 7f36f350d76d604b2f2d47847b1998859f6966a9b00d74a4ab962d42519ff4e2، و`sitemap.xml` ef620cb2e5ee4784690430b15ed5198e84b96dcd7c584163b5060d39cedfbd41. والعارض والأداة والاختبارات وADR-0024 و`verify_lesson.py` بلا تغيير عن (V-L2-1).

Unknown قائم: لا اختبار آلي يرى الحركة. وهامش السياق 22 بايتًا. وتبسيط بناء الـconfig يمس ADR-0024 فيُعرض على المالك في طلب مستقل. وStructured Data و`CONFIG_DIR` وبقية (V-L2-1) كما هي.

إذن المالك القائم: إذن كامل بالكتابة والالتزام والدفع على فرع متى اكتمل الدليل. ويبقى خارجه: فتح طلب الدمج ودمجه، وتوسيع النطاق بلا موافقة صريحة، وأي تحرير تحت حدّ الأرشيف إلا إلحاق العقد المنسوخ بذيله حرفيًّا، و`git branch -D`، و`--force`، وتعديل `tools/verify_lesson.py`.

الفرع: publish/chapter-02-lesson-02 من 05c39b3. الملفات 25: الأصول الـ17، والـconfig، والـManifest، والصفحة، والسياق، و`index.html`، و`sitemap.xml`، وREADME، وهذا الدفتر.

الخطوة التالية الواحدة: الدرس 2-3 «الاستجابة للحوادث وإدارة المخاطر» (السطر 137 في `index.html`، أول محجوز الآن) بقسم «نشر درس جديد»، ومساره يحدده المالك.

شروط التوقف: HEAD لا ينحدر من دمج هذا الطلب، أو بصمة تخالف ما سبق، أو فشل يخالف 302 OK، أو wrote=True داخل المستودع، أو سياق 8000 بايت فأكثر بـ`wc -c`، أو `.py` جديد تحت `tools/`، أو خلط نشر درس بإصلاح، أو كتابة تحت حدّ الأرشيف غير إلحاق العقد.

### عقد التسليم النشط — 2026-10-04 (T-L1-1) — عدد صفحات الدرس 1-1 في `tests/test_lesson_ui_contract.py` يُقرأ من الـManifest تمهيدًا لإعادة نشره بـ49 صفحة

كلمة المالك الحاكمة: «المشروع هو منصة لتعليم البرمجة فلا يصح أن يكون لدينا شيء يعيبنا أو يأخذ علينا من طرف خارجي وكلهم سيكونوا داخل هذا المجال»، و«نشر الدروس بالتوالي والتتابع … بطرق بسيطة ينفع تتكرر بلا أي أخطاء فيما بعد»، و«لك الإذن والاعتماد الكامل منى … طالما كان لديك أدلة تجعلك متأكد بنسبة 100%»، و«ما يعيبنا أيضًا … طريقة استخدامنا لنماذج الذكاء الاصطناعي بشكل مستقل».

كلام المالك نصًّا: «ما أريده بدقة هو إعادة نشر الدرس الأول فى الوحدة الأولي مرة أخري لأني عندما تقدمت فى عملى على المذكرة تم إثبات أن ماقمت به سابقا كان ناقصا عن المعلومات التى يجب أن تحتوى عليها مذكرتى لتكون مرجع للطالب وليس مجرد نسخ لنص الوزارة - لذا قمت على مسار: `I:\parmaga-content\assets\lessons\programming-ai-baccalaureate-2\term-1\chapter-01\lesson-01` بإعادة تأهيلة بـ 49صفحة للدرس الأول تحتوي على شرح مفصل ومتسلسل ليصل إلى تلخيص فى 30ثانية فى اخر صفحتين»، وهو يرفع قيد «آخر حاجة» عن 1-1 وحده. و«فعلا أنا ضفت الدرس الثالث فى الوحدة الثانية ولكن الأن أنا غيرت أصول الدرس الأول فى الوحدة الأولي وأريد فى هذه المرحلة العمل على الدرس الأول فقط». وعن تعديل الاختبار في طلب مستقل: «أيوة». وعن الذيول: «نعدل الصفحات الثلاث أسهل».

حالة (L2-2): دُمج بـ#85 في 8dafc68، أبواه 05c39b3 و38a5849، وCI success (run 36327583075) رآها المالك في `parmaga-ci`، Confirmed، ونُقل (L2-2) حرفيًّا إلى ذيل الأرشيف.

العهدة: لا التزام في هذا الطلب. في `parmaga-content` الرأس 50753b1 و`origin/main` 6bd7b72، ومجلد 1-1 على القرص 49 ملفًا و701494 بايتًا (22 ` M` و27 `??`)، و14 `??` في chapter-02/lesson-03 أضافها المالك ولا تُلمس.

التنفيذ: في `tests/test_lesson_ui_contract.py` وحده: `import json`، و`PAGE_COUNT` يُقرأ من `declaredPageCount` في Manifest الدرس 1-1 بدل الثابت 22، وتسمية الاختبارين `test_static_pages_match_manifest_count_in_order` و`test_canonical_assets_match_manifest_count`. والملف 752 ثم 759 سطرًا CRLF، والعدد 302 لم يتغير، و`PAGE_COUNT` يقرأ 22 الآن.

التعثرات: `outside_1-1=14` أوقف أمر القراءة الأول بلا كتابة، وكانت أصول 2-3 الجديدة بتأكيد المالك. وتوقُّع الـdiff +9 −2 كان خطأ حساب، والفعلي +10 −3 مطابق لـ752 ثم 759. وشرط الأدلة في أول تشغيل للأمر الأخير قارن سلسلة مضمومة خاطئة، فأعاد الدفتر من نسخته بلا التزام، والقيم كلها كانت صحيحة.

سياسة إعادة النشر المقيسة: `all` يتوقف بـ`MANIFEST DIFFERS` إن خالف الـManifest المولَّدُ القانونيَّ، و`safe_write` يكتب فوق المختلف بلا `--force`، فطريقها `inventory <config> --output <المسار القانوني>` ثم `all --in-place`. والرئيسة و`sitemap.xml` `already-patched`، ولا `lastmod`. وREADME بلا تغيير.

الأدلة، Confirmed locally: 302 OK، و`diff --check` نظيف، و`crlf_ok=1`، ولا بصمة مثبتة لملف الاختبار (`pins=0`)، ولا ذكر لـ`twenty_two` بعد التعديل.

بصمات sha256، Confirmed locally: `tests/test_lesson_ui_contract.py` cebb9d2a63b0e8464aeab468d185d825da3f9bd49e2e5ad022c98efb5383780d. وREADME و`index.html` و`sitemap.xml` والعارض والأداة والاختبارات الأخرى وADR-0024 و`verify_lesson.py` تطابق (L2-2) بفحص السكربت.

Unknown قائم: في أصول 1-1 الجديدة أربعة ذيول نص بعد `tspan` على مستوى `<text>` (page-004 وpage-030 وpage-034 مرتين، 25 حرفًا) لا تغطيها قاعدة القياس المرجعية، ولا توجد في الدروس الستة، وقراءة العارض (السطور 409–453) تثبت أنه لا يجمع ذيول النص على مستوى `<text>`، فهي خارج الكتابة بالقلم، وأثرها المرئي غير مقيس. وتقدير سياق 1-1 بنصوص القديم 9530 بايتًا والمتاح للنصوص 3025. ولا تسمية «السؤال الرئيسي» في الأصول، وبند page-002 «إيه أول حاجة هتفتقدها؟». وبقية Unknown في (L2-2) قائمة.

إذن المالك القائم: إذن كامل بالكتابة والالتزام والدفع على فرع متى اكتمل الدليل. ويبقى خارجه: فتح طلب الدمج ودمجه، وتوسيع النطاق بلا موافقة صريحة، وأي تحرير تحت حدّ الأرشيف إلا إلحاق العقد المنسوخ بذيله حرفيًّا، و`git branch -D`، و`--force`، وتعديل `tools/verify_lesson.py`.

الفرع: fix/ui-contract-page-count من 8dafc68. الملفات 2: `tests/test_lesson_ui_contract.py` وهذا الدفتر.

الخطوة التالية الواحدة: إعادة نشر الدرس 1-1 بأصوله الـ49 في طلب مستقل بالعقد (R-L1-1) بعد أن يضع المالك كل ذيل في الصفحات الثلاث داخل `<tspan>` بلا خصائص بقراره، ثم الدرس 2-3 (السطر 137).

شروط التوقف: HEAD لا ينحدر من دمج هذا الطلب، أو بصمة تخالف ما سبق، أو فشل يخالف 302 OK، أو `PAGE_COUNT` يخالف `declaredPageCount` في Manifest 1-1، أو خلط إعادة النشر بتعديل العارض أو اختبار، أو كتابة تحت حدّ الأرشيف غير إلحاق العقد.

### عقد التسليم النشط — 2026-10-04 (R-L1-1) — إعادة نشر الدرس 1-1 «تطور تكنولوجيا المعلومات والتحول الاجتماعي» بأصوله الـ49 بدل 22

كلمة المالك الحاكمة: «المشروع هو منصة لتعليم البرمجة فلا يصح أن يكون لدينا شيء يعيبنا أو يأخذ علينا من طرف خارجي وكلهم سيكونوا داخل هذا المجال»، و«نشر الدروس بالتوالي والتتابع … بطرق بسيطة ينفع تتكرر بلا أي أخطاء فيما بعد»، و«لك الإذن والاعتماد الكامل منى … طالما كان لديك أدلة تجعلك متأكد بنسبة 100%»، و«ما يعيبنا أيضًا … طريقة استخدامنا لنماذج الذكاء الاصطناعي بشكل مستقل».

كلام المالك نصًّا: طلب إعادة النشر بنصه في (T-L1-1)، ثم «تم تعديل الأصول الثلاثة كما اقترحت». وعن السؤال: «السؤال الرئيسي مش هكتبه فى الأصل ولكن هيكون فيه إمكانية إنى أضعه بنفسي» و«وأريد أن يكون هذا هو نص السؤال الرئيسي لهذا الدرس: `كيف تطورت تكنولوجيا المعلومات عبر مراحلها الرئيسية، وكيف غيّرت كل مرحلة المجتمع؟`». وعن الأوصاف: «افضل أن تكون تلك الصفحات كـ تابع لعناوين رئيسية فى صفحات سابقة - حيث المذكرة متسلسلة برؤوس عناوين»، ثم «موافق تمام: `أيوه`». وبعد المراجعة على localhost: «كل شيء يعمل بشكل جيد».

حالة (T-L1-1): دُمج بـ#86 في 728839c، أبواه 8dafc68 و1572812، وCI success (run 37233900145) رآها المالك في `parmaga-ci`، Confirmed، ونُقل (T-L1-1) حرفيًّا إلى ذيل الأرشيف.

العهدة: 302c21510e7b6630518b81bd795ecf92b27c5c2d في `parmaga-content`، أبوه 50753b1، و49 ملفًا (22 M و27 A) و701554 بايتًا، وشجرة مجلده e8c1f8fa76ece410b863a90a4aeba2de4f8591c5، وblob كل أصل في الفرع مطابق لها. ولم يُدفع، و`origin/main` هناك 6bd7b72.

التنفيذ: الـconfig (101144 بايتًا، LF بلا سطر أخير) على هيئة config 2-2 بعد أن أعاد منشئ البنود 2-1 و2-2 في 17/17. 49 صفحة و522 بندًا، والسؤال بنص المالك، والوصف أول بند إلا سبع صفحات وصفها «تابع: » ثم آخر عنوان بخط 44 غامق قبلها. والـManifest القديم كُتب فوقه بـ`inventory <config> --output <المسار القانوني>` بلا `--force` ولا حذف، ثم `all --in-place`، والرئيسة و`sitemap.xml` `already-patched`.

التعثرات: أربعة ذيول نص بعد `tspan` في page-004 وpage-030 وpage-034 لا يجمعها العارض، فوضعها المالك في `tspan` بلا خصائص. وحارس بقايا بالسلسلة القصيرة `page-013` أوقف أمر الكتابة الأول بلا كتابة. وفشل Browser baseline على طلب إعادة النشر بـ«M2 svg-refs-in-dom: FAIL 49 refs, expected 22» لأن `tools/browser_baseline.py` ثبّت 22 وبحثي عن 22 شمل `tests/` وحده، فأصلحه طلب مستقل #88 بموافقة المالك، ملفًا واحدًا يقرأ `declaredPageCount` من Manifest 1-1، ونجح baseline عليه «22 refs, expected 22» (run 37240693696)، ودُمج في 897df49 وCI success (run 37240734274)، ويُسجَّل هنا لا في #88 تجنبًا لتعارض الفرعين.

README في الخطوة 4، 264 سطرًا CRLF: سؤال المالك المكتوب يُعتمد حرفيًّا ويُقدَّم على القاعدتين، ووصف الصفحة التي زاد أول بندها على 60 حرفًا «تابع: » ثم آخر عنوان رئيسي قبلها، وأُزيلت أرقام 1-1 القديم.

الأدلة، Confirmed locally: إعادة `all` للدروس الستة exit=0 وf=4 وt_repo=0 وt_tmp=1، و`verify_lesson` PASS، و302 OK و`PAGE_COUNT` 49، و`diff --check` نظيف، والسياق 7326 بايتًا. ومراجعة المالك بعينه كما في نصه.

بصمات sha256، Confirmed locally: README 40ec8f7c3fc040c5138622a498d7222a01c0d68ceaa495b3ad4243140de66d0c، والـconfig bb98c8dc887897e274512f22354c81b2e4aeee0d7214f1ae7fdc1827ff04f553، والـManifest 4375692513ce0651218570f19dba032445f636460c015e22b9a94dd822138f8f، والصفحة d33a3db60f4f5f5329716f909a3e7912e3844aa0da851890c82794a108affc20، والسياق 1f973e98d5cb887568173a260cab548d8b48b6690471836b68c6af4078ff81e4. والعارض والأداة والاختبارات وADR-0024 و`verify_lesson.py` و`index.html` و`sitemap.xml` بلا تغيير عن (T-L1-1)، و`tools/browser_baseline.py` 8a8ed0c98628906394cbfd634940edf5290d2861b6db88720840487a64858bd5 من #88.

Unknown قائم: لا اختبار آلي يرى الحركة. وهامش سياق 2-2 22 بايتًا. وتبسيط بناء الـconfig يمس ADR-0024 فيُعرض في طلب مستقل. ووصف page-042 «عميل» ضعيف. وADR-0005 يسجل 22 صفحة لـ1-1 تاريخيًّا ولا يُحرَّر. والتزامات العهدة غير مدفوعة. وبقية (L2-2) قائمة.

إذن المالك القائم: إذن كامل بالكتابة والالتزام والدفع على فرع متى اكتمل الدليل. ويبقى خارجه: فتح طلب الدمج ودمجه، وتوسيع النطاق بلا موافقة صريحة، وأي تحرير تحت حدّ الأرشيف إلا إلحاق العقد المنسوخ بذيله حرفيًّا، و`git branch -D`، و`--force`، وتعديل `tools/verify_lesson.py`.

الفرع: publish/chapter-01-lesson-01-r2 من 728839c. الملفات 55: الأصول الـ49، والـconfig، والـManifest، والصفحة، والسياق، وREADME، وهذا الدفتر. والتزاماه bd6a16f وتالٍ يسجّل #88 في هذا العقد.

الخطوة التالية الواحدة: الدرس 2-3 «الاستجابة للحوادث وإدارة المخاطر» (السطر 137 في `index.html`) بقسم «نشر درس جديد»، وأصوله في `parmaga-content` غير متتبعة بعد.

شروط التوقف: HEAD لا ينحدر من دمج هذا الطلب، أو بصمة تخالف ما سبق، أو فشل يخالف 302 OK، أو wrote=True داخل المستودع، أو سياق 8000 بايت فأكثر، أو `.py` جديد تحت `tools/`، أو خلط نشر درس بإصلاح، أو baseline على الطلب يخالف «49 refs, expected 49»، أو كتابة تحت حدّ الأرشيف غير إلحاق العقد.

### عقد التسليم النشط — 2026-10-06 (R-L1-2) — إعادة نشر الدرس 1-2 «كيف يعمل الذكاء الاصطناعي» بأصوله الـ45 بدل 15

كلمة المالك الحاكمة: «المشروع هو منصة لتعليم البرمجة فلا يصح أن يكون لدينا شيء يعيبنا أو يأخذ علينا من طرف خارجي وكلهم سيكونوا داخل هذا المجال»، و«نشر الدروس بالتوالي والتتابع … بطرق بسيطة ينفع تتكرر بلا أي أخطاء فيما بعد»، و«لك الإذن والاعتماد الكامل منى … طالما كان لديك أدلة تجعلك متأكد بنسبة 100%»، و«ما يعيبنا أيضًا … طريقة استخدامنا لنماذج الذكاء الاصطناعي بشكل مستقل».

كلام المالك نصًّا: «ما أريده بدقة هو إعادة نشر الدرس الثاني فى الوحدة الأولي مرة أخري … لتكون مرجع للطالب وليس مجرد نسخ لنص الوزارة»، وأعاد تأهيله بـ45 صفحة. والسؤال الرئيسي حرفيًّا: «ما هو الذكاء الاصطناعي، وكيف يرتبط التعلّم الآلي والتعلم العميق والذكاء الاصطناعي التوليدي ببعضهم البعض؟». وعن الأوصاف الست: «أيوه موافق على الأوصاف الستة اللي في الجدول زي ما هي». وعن العهدة: «اعمل التزام العهدة دلوقتي بالرسالة اللي عرضتها عليا، وسيب عنوان طلب الدمج ووصفه للآخر». وعن README: «موافق». وبعد المراجعة على localhost: «أيوه كله يعمل بشكل جيد».

حالة (R-L1-1): دُمج بـ#87 في 0af69a9، أبواه 897df49 و46764ef، وCI success (run 37241699467) رآها المالك في `parmaga-ci`، Confirmed. وBrowser baseline على 46764ef success رآه المالك في Actions، Confirmed. ونُقل (R-L1-1) حرفيًّا إلى ذيل الأرشيف.

العهدة: bc0ab9ab7b5300015f791a548961e56fb57a2401 في `parmaga-content`، أبوه 302c215، و45 ملفًا (15 M و30 A) و578875 بايتًا، وشجرة مجلده 2d082738e3214bf1c5354835ea94c3964137bb01، وblob كل أصل في الفرع مطابق لها. ولم يُدفع، و`origin/main` هناك 6bd7b72، وغير المدفوع من التزامات العهدة 7.

التنفيذ: الـconfig (86010 بايتًا، LF بلا سطر أخير) على هيئة config 2-2 بعد أن أعاد منشئ البنود 2-1 و2-2 في 17/17 و1-1 في 49/49. 45 صفحة و436 بندًا، والسؤال بنص المالك، والوصف أول بند إلا ست صفحات (007 و016 و033 و034 و040 و041) وصفها «تابع: » ثم عنوان قسمها. والعنوانان كما كانا فالرئيسة بلا تغيير. والـManifest القديم كُتب فوقه بـ`inventory <config> --output <المسار القانوني>` بلا `--force` ولا حذف، ثم `all --in-place`، والرئيسة و`sitemap.xml` `already-patched`.

التعثرات: 12 ذيل نص على مستوى `text` في page-020 وpage-021 وpage-035 لا يجمعها العارض، فوضعها المالك في `tspan` بلا خصائص، وزاد المجموع 180 بايتًا (12×15). وأوقف أمرَ البناء الأول بلا كتابة `ValueError` لأن «12%» كُتبت في نص منسَّق بـ`%`، فصُحّحت بـ`%%`. و11 عنصر نص عند y = 1188 أو دونه في page-006 وpage-012 وpage-015 وpage-019 وpage-036، أعلاها 1248 في page-015، سُجّلت ولم توقف النشر وراجعها المالك بعينه. ولا رقم 15 مثبت لـ1-2 في `tests` و`tools` و`.github` و`assets/js`، فلم يلزم طلب مستقل.

README في الخطوة 4، 264 سطرًا CRLF: تغيّر السطر 196 وحده بثلاث جمل بموافقة المالك: قاعدة D7 تعيد بنود 1-2 «في 45 صفحة من 45»، وقاعدة page-002 «كما في نشر الدرس 1-2 الأول بطلب الدمج #73»، والوصف أول بند «في 39 صفحة من 45 في 1-2». وسطر #73 (191) بلا تغيير.

الأدلة، Confirmed locally: إعادة `all` للدروس الستة exit=0 وf=4 وt_repo=0 وt_tmp=1، و`verify_lesson` PASS، و302 OK، و`diff --check` نظيف، والسياق 7540 بايتًا، و45 مرجعًا في الصفحة. ومراجعة المالك بعينه كما في نصه.

بصمات sha256، Confirmed locally: README 15e0e2173736fc4c0d53c4fa2beb96ad968d7815bc2c7660735cabd7ee0fd87c، والـconfig 2e5c1f9b7bfb4109245888849db3415372306f4b2f23745b48a5af1d0e8576f8، والـManifest 94289bff8e32047ba91d0fb5645dcdd00f54231f775cb45de8bd2bac5bc51837، والصفحة 69d2285396e25907d8452d8f6797084b469535d9bfd6117b0d22a2db949443f1، والسياق 1f34014ab2685bbe9760e35750eea875daa34b9d6cc6bdea2e60e11380e81e06، و`tools/browser_baseline.py` 8a8ed0c98628906394cbfd634940edf5290d2861b6db88720840487a64858bd5. والعارض والأداة والاختبارات وADR-0024 و`verify_lesson.py` و`index.html` و`sitemap.xml` بلا تغيير عن (R-L1-1).

Unknown قائم: لا اختبار آلي يرى الحركة. وهامش سياق 2-2 22 بايتًا. وتبسيط بناء الـconfig يمس ADR-0024 فيُعرض في طلب مستقل. ووصف page-042 في 1-1 «عميل» ضعيف. وADR-0005 (22 صفحة لـ1-1) وADR-0024 السطر 136 («15/15» لـ1-2) سجلان تاريخيان لا يُحرَّران. والتزامات العهدة غير مدفوعة. ولا Structured Data في صفحات الدروس. وبقية (L2-2) قائمة.

إذن المالك القائم: إذن كامل بالكتابة والالتزام والدفع على فرع متى اكتمل الدليل. ويبقى خارجه: فتح طلب الدمج ودمجه، وتوسيع النطاق بلا موافقة صريحة، وأي تحرير تحت حدّ الأرشيف إلا إلحاق العقد المنسوخ بذيله حرفيًّا، و`git branch -D`، و`--force`، وتعديل `tools/verify_lesson.py`.

الفرع: publish/chapter-01-lesson-02-r2 من 0af69a9. الملفات 51: الأصول الـ45، والـconfig، والـManifest، والصفحة، والسياق، وREADME، وهذا الدفتر، في التزام واحد.

الخطوة التالية الواحدة: الدرس 2-3 «الاستجابة للحوادث وإدارة المخاطر» (السطر 137 في `index.html`) بقسم «نشر درس جديد»، وأصوله في `parmaga-content` غير متتبعة بعد (14 ملفًا).

شروط التوقف: HEAD لا ينحدر من دمج هذا الطلب، أو بصمة تخالف ما سبق، أو فشل يخالف 302 OK، أو wrote=True داخل المستودع، أو سياق 8000 بايت فأكثر، أو `.py` جديد تحت `tools/`، أو خلط نشر درس بإصلاح، أو baseline على الطلب يخالف «49 refs, expected 49»، أو كتابة تحت حدّ الأرشيف غير إلحاق العقد.

### عقد التسليم النشط — 2026-10-07 (V-1) — العارض، المرحلة 1: إظهار أسطر التسطير في العرض التفاعلي

كلمة المالك الحاكمة: «المشروع هو منصة لتعليم البرمجة فلا يصح أن يكون لدينا شيء يعيبنا أو يأخذ علينا من طرف خارجي وكلهم سيكونوا داخل هذا المجال»، و«نشر الدروس بالتوالي والتتابع … بطرق بسيطة ينفع تتكرر بلا أي أخطاء فيما بعد»، و«لك الإذن والاعتماد الكامل منى … طالما كان لديك أدلة تجعلك متأكد بنسبة 100%»، و«ما يعيبنا أيضًا … طريقة استخدامنا لنماذج الذكاء الاصطناعي بشكل مستقل».

كلام المالك نصًّا: «محتاج الخطوة التالية تكون مستقلة خالص وهتكون مع نموذج قوي ومتقدم هيحسن كود المحاكاة والرسم للدرجة القصوي بحيث أنا وهو هندخل فى مراحل إلى أن نصل أن كل مكان يرسم بحسب موضعه المناسب وليس بتقدم الرسم على النصوص كمان مشكلة عدم ظهور الأسطر الأساسية والرئيسية للصفحة أثناء بدأ عملية المحاكاة»، فقُدّم العارض بأمره على خطوة (R-L1-2) التالية. ووصفه بعينه: «بص هو اللى بيختفى هي أسطر التسطير فقط واللى بيظهر فى البداية أجزاء من الرسومات وبتتكمل بعدين أثناء المحاكاة على الصفحة - لما بعمل إظهار للصفحة بترجع بدون تسطير». وعن الاسم: «موافق ع التسمية». وبعد المراجعة على localhost: «أيوه التسطير ظاهر في الصفحات الخمسة اللي فيها تسطير، وكل الأزرار شغالة في الستة دروس من غير ما حاجة تبوظ».

حالة (R-L1-2): دُمج بـ#89 في 740115a، أبواه 0af69a9 و3cc568b، وCI success (run 37397986931) رآها المالك في `parmaga-ci`، Confirmed. وBrowser baseline على #89 success رآه المالك، Confirmed. وتعثره: لم يُقترح عنوان طلب الدمج ووصفه قبل الدمج فدُمج برسالة الالتزام. ونُقل (R-L1-2) حرفيًّا إلى ذيل الأرشيف.

العهدة: لا كتابة في `parmaga-content`؛ `main` هناك bc0ab9a و`origin/main` 6bd7b72 وغير المدفوع 7، وملفات 2-3 غير المتتبعة الـ14 لم تُمس، ولم يُعدَّل أصل SVG.

التنفيذ: التسطير مستطيل كبير `fill="url(#pmRules)"` (وفي 1-4 `ruledLinesPat`) يشير إلى `<pattern>` تحت `defs` فيه `line` واحد، في 132 صفحة. و`pattern` و`patternUnits` خارج قائمة السماح فيحذفهما `sanitizeElement`، فيغيب التسطير في العارض وحده لأن العرض الكامل `<img>`. الإصلاح `pattern: 1` و`patternUnits: 1`، فصار العارض 67322 بايتًا بدل 67293 بأسطره الـ1615. ومحاكاة المعقّم على 165 صفحة: `pattern_kept=132` بلا سمة محذوفة. وخطه في `defs` فلا يُخفى، والمستطيل كبير فيثبت. وبصمة العارض في `test_lesson_board_contract.py:46` و`test_install_promotion_contract.py:61` حُدّثتا، ومنع ADR-0021 وADR-0022 نطاقه البورد.

التعثرات: البحث الأول عن البصمة رأى ملفًا وكشف الثاني آخر فتوقف بلا كتابة. وتوقُّع الحجم 67319 خطأ حساب والمقيس 67322. ونفّذ المالك أمر الكتابة بلا «أيوه» مكتوبة فسُجّل موافقة مستنتجة لم يعترض عليها. وf: لكل درس خمسة سطور `wrote=`، أربعة في المستودع False وواحد في `/tmp` True، وf=4 السابقة سطور المستودع. وتجاوزت أول مسودة للعقد 7711 بايتًا (8085) فاختُصرت.

README والـADR: بلا تغيير. والـADRs الحاكمة للعارض 0007 و0008 و0009 و0012 و0013 و0014 لم تُحرَّر.

الأدلة، Confirmed locally: 302 OK، و`verify_lesson` PASS (0 errors) لستة مرشحين، و`diff --check` نظيف، وإعادة `all --in-place` للدروس الستة exit=0 بأربعة سطور مستودع `wrote=False` وسطر `/tmp` واحد `wrote=True`، و`git status` قبلها وبعدها واحد. ومراجعة المالك بعينه على عينة من الدروس الستة كما في نصه.

بصمات sha256، Confirmed locally: العارض 0fa758e4bd48830aba56fcf2f8c434cc2c1e6e8378c27ce05bc45c6d75b7ed79، و`tests/test_lesson_board_contract.py` e97404764ef4c1008175a8b7ee4dfcfabe9cc749222d35b2744e80cc83cd2adc، و`tests/test_install_promotion_contract.py` d3ca70b5809448a567870b7fc8c31cf1bef33061c0520ba8348687641b054af2. وكل بصمة أخرى في (R-L1-2) بلا تغيير، تحقق منها السكربت.

Unknown قائم: لا اختبار آلي يرى الحركة. والمشكلة (أ) قائمة وهي المرحلة 2: أشكال `loose` (السطر 603) لا تُخفى أبدًا، و`getBBox` لا يحسب `transform` الأسلاف، والأشكال تحته 1793 في 1-1 و1721 في 1-2. و`marker` يُحذف (9 عناصر في 1-3 و1-4) فتغيب رؤوس الأسهم، وطلبه مستقل. وهامش سياق 2-2 22 بايتًا. وتبسيط بناء الـconfig يمس ADR-0024. ووصف page-042 في 1-1 ضعيف. وADR-0005 وADR-0024:136 سجلان تاريخيان. والتزامات العهدة غير مدفوعة. ولا Structured Data. وبقية (L2-2) قائمة. والخطوط قد تغيب على أندرويد.

إذن المالك القائم: إذن كامل بالكتابة والالتزام والدفع على فرع متى اكتمل الدليل. ويبقى خارجه: فتح طلب الدمج ودمجه، وتوسيع النطاق بلا موافقة صريحة، وأي تحرير تحت حدّ الأرشيف إلا إلحاق العقد المنسوخ بذيله حرفيًّا، و`git branch -D`، و`--force`، وتعديل `tools/verify_lesson.py`.

الفرع: fix/viewer-ruled-lines من 740115a. الملفات 4: العارض، والاختباران، وهذا الدفتر، في التزام واحد.

الخطوة التالية الواحدة: المرحلة 2 للعارض: موضع الرسم وتقدمه على النصوص (`loose` و`transform`)، بقياس قبل الإصلاح في طلب مستقل. ثم الدرس 2-3 (السطر 137 في `index.html`) حين يقول المالك إن مهمة العارض انتهت.

شروط التوقف: HEAD لا ينحدر من دمج هذا الطلب، أو بصمة تخالف ما سبق، أو فشل يخالف 302 OK، أو wrote=True داخل المستودع، أو تغيُّر `git status` بإعادة `all`، أو `.py` جديد تحت `tools/`، أو خلط إصلاح العارض بنشر درس أو بإصلاح آخر، أو تعديل أصل SVG أو `parmaga-content`، أو تعديل العارض بلا عرض الفرق و«أيوه»، أو baseline على الطلب يخالف «49 refs, expected 49»، أو كتابة تحت حدّ الأرشيف غير إلحاق العقد.

### عقد التسليم النشط — 2026-10-11 (V-2) — العارض، المرحلة 2: محرك الرسم والصوت من المختبر

كلمة المالك الحاكمة: «المشروع هو منصة لتعليم البرمجة فلا يصح أن يكون لدينا شيء يعيبنا أو يأخذ علينا من طرف خارجي وكلهم سيكونوا داخل هذا المجال»، و«نشر الدروس بالتوالي والتتابع … بطرق بسيطة ينفع تتكرر بلا أي أخطاء فيما بعد»، و«لك الإذن والاعتماد الكامل منى … طالما كان لديك أدلة تجعلك متأكد بنسبة 100%»، و«ما يعيبنا أيضًا … طريقة استخدامنا لنماذج الذكاء الاصطناعي بشكل مستقل».

كلام المالك نصًّا: «المحاكاة هناك محتاجها عندنا تكون ما عليه هناك كاخر نقطة وكمان محتاج تزامن صوت الكتابة والعصافير». و«بما إن الاتنين هيكونوا متزامنين فأفضل ذلك فى مرة واحدة — والكود لدينا بالفعل فلما التقسيم». و«نبقى الصوت بلا واجهة إضافية وإذا أراد الطالب تقليل الصوت يكون من هاتفه فقط ويبقى هوية المحاكاة لدينا بصوت القلم وحركته والعصافير كما فى نموذج المحاكاة الاخر». و«لك الإذن والاعتماد الكامل منى وضعته بيدك طالما كان لديك أدلة تجعلك متأكد بنسبة 100%». و«أيوه كل حاجة جربتها وتعمل بشكل مثالي تماما».

حالة (V-1): دُمجت بـ#90 في 27ab53e، أبواها 740115a و0ebdd28، وCI success (run 37591575868)، Confirmed. وBrowser baseline على #90 أعطى PASS و«49 refs, expected 49»، Confirmed. ووافق المالك على نص العقد والتعديلات الثلاثة في شروط التوقف ورسالة الـcommit بعد التنفيذ. وهل استعمل المالك عنوان طلب الدمج ووصفه المقترحين؟ Unknown. ونُقلت (V-1) حرفيًّا إلى ذيل الأرشيف.

العهدة: لا كتابة في parmaga-content؛ main هناك bc0ab9a و origin/main 6bd7b72 وغير المدفوع 7، وملفات 2-3 غير المتتبعة الـ14 لم تُمس. وملف المختبر /mnt/i/lab - Copy.html لم يُكتب فيه (بصمته 936b1bce1a49d5c8)، والهاند أوف لم يُقرأ كاملًا (بصمته 72c285e3ffdebe77). ولم يُعدَّل أصل SVG.

التنفيذ: نُقل محرك الرسم والصوت من المختبر إلى العارض بمنطق PROPOSED مع Line-level دائمًا. نُقل حرفيًّا: TRACKED و SKIP_SUBTREE و ID و PUNCT و Script و rootBox وأخواتها (mul/localMatrix/ctmToRoot) و hasComputedStroke/computedVisible/union/center و collectDrawings و buildProposed و punctOnly/isRuling/isPageBackground/isClosedShape/coverRatio و playOrder/enforceReadingOrder/queueProposed و penTo/penRestore و saveRec/restoreRec/prepare/restoreAll و next/typeLine/traceDraw/completeItem/finish و runPlan و buildPlan و ensurePen/writesRtl/hidePen/destroyPen/movePen، ووحدة Sound كاملة، و audioAllowed/showPenState. وكُيَّف: S صار state، و typeLine جُرِّد من Speech/Sync، و startAnimation ينادي runPlan وحده ويُطلق Sound.unlock في معالج النقر (onToggleMode و onPlayPause)، و resumeAnimation بلا ensurePen، و pauseAnimation يوقف الصوت، و teardownStage ينظّف الصوت. وحُذفت دوال buildPlan و isAnimatableShape و nearestUnitFor و hideForAnimation القديمة.

التعثرات: خمس مواجهات: SKIP_SUBTREE ثم ID ثم audioAllowed/showPenState (أُدرجت)، penTo كان يقارن state لا penState فيسكت الصوت (أُصلح)، startAnimation كان يتوقف عند reduced-motion فأُلغي. و setLine كُتبت مرتين فحُذفت الزائدة. وفشلان استلزما: runPlan كثفّاف (مناديان)، و ensurePen بثلاث مناديات مع نصّ if (state.penVisible) { ensurePen(activeRoot); }، وفصل var dir = rtl ? -1 : 1;، و 8000 صار 8e3.

README والـADR: بلا تغيير. والـADRs الحاكمة للعارض 0007 و0008 و0009 و0012 و0013 و0014 و0021 و0022 و0024 لم تُحرَّر.

الأدلة، Confirmed locally: 302 OK، و verify_lesson PASS (0 errors) لستة مرشحين، و diff --check نظيف. ومراجعة المالك بعينه: «أيوه كل حاجة جربتها وتعمل بشكل مثالي تماما» على page-5 في 1-1، و page-7 و page-11 و page-12 و page-15 في 1-2، والغلاف page-1 في 1-1، بعد تشغيل وإيقاف واستئناف وتخطي وإعادة وقلم وسرعات وتقليل حركة.

بصمات sha256، Confirmed locally: العارض 848ce7899b1d7b3b7cd59d416f156ff9eab1345d4201455ec55ae539491aad8b، و tests/test_lesson_board_contract.py b0dcff77d8547f38fd2231bbf543335e5838d231c576221ddb569ef66044b803، و tests/test_install_promotion_contract.py 3af4ccf435d08a9f1c56db6867633f634b631fbaec937814df496f39ff0c88cf، وكلاهما حُدِّث ببصمة العارض. والبصمات الأخرى بلا تغيير.

Unknown قائم: لا اختبار آلي يرى الحركة. و marker يُحذف (9 عناصر). و filter يُحذف من 3 عناصر في 1-3. وهامش سياق 2-2 22 بايتًا. وتبسيط بناء الـconfig يمس ADR-0024. ووصف page-042 في 1-1 ضعيف. ولا Structured Data في صفحات الدروس. والخطوط قد تغيب على أندرويد. وبقية (L2-2). والتزامات parmaga-content السبعة غير مدفوعة. وصوت الكلام في المختبر غير مطلوب.

إذن المالك القائم: إذن كامل بالكتابة والالتزام والدفع على فرع متى اكتمل الدليل. ويبقى خارجه: فتح طلب الدمج ودمجه، وتوسيع النطاق بلا موافقة صريحة، وأي تحرير تحت حدّ الأرشيف إلا إلحاق العقد المنسوخ بذيله حرفيًّا، و`git branch -D`، و`--force`، وتعديل `tools/verify_lesson.py`.

الفرع: fix/viewer-v2-engine من 27ab53e. الملفات 4: العارض، والاختباران، وهذا الدفتر، في التزام واحد.

الخطوة التالية الواحدة: قياس المالك للعارض الجديد بعينه على الروابط نفسها، ثم الانتقال إلى الدرس 2-3 (السطر 137 في index.html) حين يقول المالك إن مهمة العارض انتهت.

شروط التوقف: HEAD لا ينحدر من دمج هذا الطلب، أو بصمة تخالف ما سبق، أو فشل يخالف 302 OK، أو wrote=True داخل المستودع، أو تغيُّر `git status` بإعادة `all`، أو `.py` جديد تحت `tools/`، أو خلط إصلاح العارض بنشر درس أو بإصلاح آخر، أو تعديل أصل SVG أو `parmaga-content`، أو تعديل العارض بلا عرض الفرق و«أيوه»، أو baseline على الطلب يخالف «49 refs, expected 49»، أو كتابة تحت حدّ الأرشيف غير إلحاق العقد.

### عقد التسليم النشط — 2026-10-12 (R-L1-3) — إعادة نشر الدرس 1-3 «الذكاء الاصطناعي في الحياة اليومية والصناعة» بأصوله الـ42 بدل 19

كلمة المالك الحاكمة: «المشروع هو منصة لتعليم البرمجة فلا يصح أن يكون لدينا شيء يعيبنا أو يأخذ علينا من طرف خارجي وكلهم سيكونوا داخل هذا المجال»، و«نشر الدروس بالتوالي والتتابع … بطرق بسيطة ينفع تتكرر بلا أي أخطاء فيما بعد»، و«لك الإذن والاعتماد الكامل منى … طالما كان لديك أدلة تجعلك متأكد بنسبة 100%»، و«ما يعيبنا أيضًا … طريقة استخدامنا لنماذج الذكاء الاصطناعي بشكل مستقل».

كلام المالك نصًّا: «محتاج الخطوة التالية تكون إعادة نشر الدرس الثالث فى الوحدة الأولي بنفس الطريقة التى اتبعناها مع مراعاة إنى عدلت الأصول فى `parmaga-content`». وفي جلسة 2026-10-11: «أيوه أنا غيرت الأصول فعلا»، و«ماتعدلش انت فى الأصول لكن لو فيه حاجات محتاجها تتعدل إدينى الـ FIND/REPLACE وأنا هعدلها بنفسى»، و«لديك الإذن بالمضى طالما كنت متأكد». وسؤاله المكتوب: «أين يُستخدم الذكاء الاصطناعي في الحياة اليومية والصناعة، وما الذي يبرع فيه، وما الذي يتطلب الحذر؟» و«Where is AI used in daily life and industry, what is AI good at, and what needs caution?». و«نعم شفت CI بحالة success على f0c1ff1 في parmaga-ci وتأكدت من التيرمينال». و«أيةه شفت Browser baseline ناجح على #91». و«أي صفحة مش بتبدأ بعنوان رئيسي بتوصف على أنها تابع». و«موافق على رسالة العهدة و موافق على التعديل في README». و«لك الإذن والاعتماد الكامل منى وضعته بيدك طالما كان لديك أدلة تجعلك متأكد بنسبة 100%». وعن العيب: «زر عرض الصفحة كاملة أثناء المحاكاة يتصرف بشكل غريب حيث يثبت الصفحة وكأنه يعمل إيقاف وليس عرضها كاملا». وبعد المراجعة: «أيوه والله راجعت الصفحات اللي في القائمة ومفيش فيها أي عيب غير الزر»، و«محتاج معالجة الزر مع هذه الخطوة فى دمج واحد لأن الموضوع بسيط بإذن الله»، و«أيوه موافق إن الإصلاح يبقى في نفس طلب الدمج، بس في التزام تاني منفصل عن التزام 1-3»، و«أيوه موافق إن التزام الإصلاح يحدّث سطر البصمة بس في الاختبارين»، و«أيوه كل شيء يعمل بشكل سليم تماما وكل الإجابات بأيوه».

حالة (V-2): دُمج بطلب الدمج #91 في `f0c1ff1`، وأبواه `27ab53e` و`ff5ba1d`. وCI على `f0c1ff1` Confirmed بمخرج `parmaga-ci` الذي لصقه المالك (`Conclusion : success`، run 38162923140). وBrowser baseline على #91 Confirmed بكلمة المالك المكتوبة. وظهر بعده عيب في زر «إظهار الصفحة كاملة» أُصلح في هذا الطلب.

العهدة: التزام محلي واحد في `parmaga-content` هو `266a0a6a9505ad32d74245169b37bc0b96a41065` فوق `bc0ab9a` بتاريخ 2026-10-12، فيه 23 أصلًا جديدًا و19 معدّلًا في مجلد الدرس وحده، ومجموعها 580324 بايتًا في 42 ملفًا، وبصمة قائمة الأصول `eab3e0b703ae4282`، ورسالته بنص موافقة المالك، ويحل محل عهدة `13c78c8`. ولم يُدفع، فالتزامات العهدة غير المدفوعة ثمانية. وأصول 2-3 الأربعة عشر غير المتتبعة لم تُمس.

التنفيذ: فرع `publish/chapter-01-lesson-03-r2` من `f0c1ff1` بالتزامين. الأول إعادة نشر 1-3: نُسخت الأصول الـ42 من العهدة بـ`git cat-file blob` وطابق `git hash-object` كل blob، وبُني الـconfig في الذاكرة بمنشئ D7 خارج المستودع بعد أن أعاد بنود 1-1 (49/49) و1-2 (45/45) و2-1 و2-2 (17/17)، وأعادت صيغة الكتابة configs الدروس المنشورة بايتًا ببايت، ثم `inventory` بلا `--force` فكتب فوق الـManifest القديم، ثم `all --in-place`، والرئيسة و`sitemap` `already-patched` لأن العنوان لم يتغير. وpivotQuestionAr بنص المالك، و`displayTitleEn` «AI in Daily Life and Industry»، والأوصاف بقاعدته: 9 صفحات عنوان رئيسي بخط 44 غامق (002 و004 و011 و017 و024 و026 و034 و036 و040) وصفها العنوان، وpage-001 أول بند فيها، و32 صفحة «تابع: » ثم آخر عنوان قبلها، وأطول وصف 51 حرفًا. والثاني إصلاح العارض باستثناء مكتوب من المالك لقاعدة «لا خلط»: محرك V-2 يحفظ النص الأصلي في `state.saved` وبقي `onSkip` يشترط `activeSaved` الذي لا يُسند إليه شيء، فكان الزر يوقف المؤقتات ولا يسترجع الصفحة. فصار `onSkip` يوقف الصوت ثم يستدعي `restoreAll()` بلا شرط (العارض +3/−4)، وحُدّث سطر بصمة العارض وحده في `tests/test_install_promotion_contract.py` و`tests/test_lesson_board_contract.py`.

التعثرات: ذيلان على مستوى `text` بعد `tspan` في page-039 وpage-041 وضعهما المالك بيده في `tspan` بـFIND/REPLACE أُعطي له، فزاد المجموع 30 بايتًا من 580294 إلى 580324. وفاحص أول بتعبير regex عبر الوسوم أعطى 762 نتيجة خاطئة فأُبطل، ثم ظهرت 9 حالات نص قبل أول `tspan` أثبتت المعايرة أنها مقبولة (5 في 1-1 و16 في 1-2). و9 عناصر نص عند y ≥ 1188 أعلاها 1234 في page-035 وpage-042، سُجّلت وراجعها المالك بعينه. والدفتر CRLF فيُفحص بـ`git -c core.whitespace=cr-at-eol diff --check`. وتوقُّع `exact_p=1` لسطر `<p>1-3 — …</p>` كان خطأ، فالسطر بعد النشر الأول رابط `<a>` ونصه مطابق للعنوان. وتوقُّع 13 ملاحظة في config 1-2 كان خطأ، فهي 14، وعليها بُني config 1-3. وأول تشغيل لأمر العهدة وقف بحارس عدّ `--name-status` لأن `cut -c1-2` أخذ الـTab مع الحرف، فرجع الـindex بلا التزام، وصُحّح بـ`cut -f1`. وتاريخ العهدة 2026-10-12 لا 2026-10-11 لأن الالتزام وقع بعد منتصف الليل بتوقيت جهاز المالك، وطوله لم يغيّر حجم السياق. وأول تشغيل لأمر إصلاح الزر رجع بحارسين معيبين: تعليق الإصلاح نفسه احتوى كلمة `activeSaved`، و`grep -r` دخل `tests/__pycache__` حيث تحفظ ملفات `.pyc` البصمة القديمة، وهو تفسير مرجّح لم يُثبت مباشرةً لأن تشغيل الاختبارات بين المحاولتين أعاد ترجمتها. فجرّب المالك العارض القديم ورأى العيب نفسه، ثم أُعيد الأمر بتعليق بلا الكلمة وباستبعاد `__pycache__` فنجح.

README في الخطوة 4: تغيّر السطر 196 وحده من 264 سطرًا CRLF، بموافقة المالك المكتوبة وإذنه: «كما في الدروس 1-3 و1-4 و2-2» صارت «كما في الدرسين 1-4 و2-2» مع جملة تصف قاعدة المالك في إعادة نشر 1-3، و«كما في إعادة نشر الدرس 1-1» صارت «كما في إعادة نشر الدرسين 1-1 و1-3». وجملة «تعيد الدروس الخمسة الأولى» بقيت صحيحة. وADR-0005 وADR-0024 لم يُحرَّرا.

الأدلة، Confirmed locally على الفرع: إعادة `all --in-place` للدروس الستة `exit=0` و`t_repo=0` لكل منها، و`verify_lesson` `RESULT: PASS (0 errors)` لستة مرشحين، و`Ran 302 tests` ثم `OK`، و`git -c core.whitespace=cr-at-eol diff --check f0c1ff1` نظيف، و`node --check` للعارض نظيف. وسياق 1-3 7913 بايتًا LF والهامش 87، وصفحته 42 مرجعًا، و`declaredPageCount` في الـManifest 42، والرئيسة و`sitemap` بلا تغيير. وراجع المالك بعينه في المتصفح الصفحات 016 و020 و035 و042 و039 و041 و010 ثم الدرس كله، وجرّب الزر بعد الإصلاح على 1-3 و1-1.

بصمات sha256، Confirmed locally: `README.md` `4602d54a5f7e194deefea122d006177702b19d480c6b09423ed085bf566b9ea9`، وconfig 1-3 `9752e997235ca9808efeb6532f35bd61ec6e2638fe254bc61e6437460d18ba28`، وManifest 1-3 `0492f1b678cd71c02dca85d4c820cfe2a774ffeb2b3ace51860b98cfad4e720e`، وصفحة 1-3 `e754732293d80b3637222a805e9058e687e7ff37726270230e517987c1286321`، وسياق 1-3 `7b99e5b9023a4809eaf04f9541ba4fb80e6328b76561f56fb092d70c74831b39`، و`tools/browser_baseline.py` `8a8ed0c98628906394cbfd634940edf5290d2861b6db88720840487a64858bd5`، والعارض `880510aca9a1cb12c7d468a5cf23462627e7ea822d796e79d851ba819e026278`، و`tests/test_install_promotion_contract.py` `4e33cc1ee2d94d4cd26466039a5cfb57fb98941ec1aad845c06264bb9d2c4de1`، و`tests/test_lesson_board_contract.py` `cecabb16c38fcb206f1a93f25741d77a658b8cce237068c38ce2372195d8b5c0`.

Unknown قائم: لا اختبار آلي يرى الحركة، فبوابة عين المالك شرط في كل درس. و marker يُحذف (9 عناصر). و filter يُحذف من 3 عناصر قيست في 1-3 القديم ولم يُعَد قياسها على أصوله الجديدة. وهامش سياق 2-2 22 بايتًا، وهامش سياق 1-3 87 بايتًا. وتبسيط بناء الـconfig يمس ADR-0024. ووصف page-042 في 1-1 ضعيف. وأوصاف «تابع: » في 1-3 تتكرر نصًّا في صفحات متتالية، أكثرها «تابع: متى نحذر؟» في 7 صفحات، والنص الكامل في HTML. والشرط الميت `if (activeSaved)` باقٍ في `applyReduced` وقد يجمّد الصفحة إن تغيّر إعداد تقليل الحركة أثناء الكتابة، وفي `returnToFull` و`onReplay` و`startAnimation` بلا أثر مرصود. وBrowser baseline يقيس 1-1 وحده. ولا Structured Data في صفحات الدروس. والخطوط قد تغيب على أندرويد. والسجلان التاريخيان في ADR-0005 وADR-0024. وبصمة README المسجلة في (R-L1-2) لم تعد صالحة لأن السطر 196 تغيّر. وبقية (L2-2). والتزامات parmaga-content الثمانية غير مدفوعة. وصوت الكلام في المختبر غير مطلوب.

إذن المالك القائم: إذن كامل بالكتابة والالتزام والدفع على فرع متى اكتمل الدليل. ويبقى خارجه: فتح طلب الدمج ودمجه، وتوسيع النطاق بلا موافقة صريحة، وأي تحرير تحت حدّ الأرشيف إلا إلحاق العقد المنسوخ بذيله حرفيًّا، و`git branch -D`، و`--force`، وتعديل `tools/verify_lesson.py`.

الفرع: `publish/chapter-01-lesson-03-r2` من `f0c1ff1` بالتزامين، 47 ملفًا في الأول و4 في الثاني، فالمتغير 51 ملفًا. يفتح المالك طلبه ويدمجه بـ«Create a merge commit»، ثم `parmaga-ci` وBrowser baseline، ثم يُحذف الفرع محليًّا وعلى الريموت بعد التحقق.

الخطوة التالية الواحدة: بعد دمج هذا الطلب والتحقق منه، نشر الدرس 2-3 «الاستجابة للحوادث وإدارة المخاطر» (السطر 137 في `index.html`) بأصوله الأربعة عشر غير المتتبعة في `parmaga-content`، إلا أن يكتب المالك غير ذلك.

شروط التوقف: HEAD لا ينحدر من دمج هذا الطلب، أو بصمة تخالف ما سبق، أو فشل يخالف 302 OK، أو wrote=True داخل المستودع، أو تغيُّر `git status` بإعادة `all`، أو `.py` جديد تحت `tools/`، أو خلط إصلاح العارض بنشر درس أو بإصلاح آخر، أو تعديل أصل SVG أو `parmaga-content`، أو تعديل العارض بلا عرض الفرق و«أيوه»، أو baseline على الطلب يخالف «49 refs, expected 49»، أو كتابة تحت حدّ الأرشيف غير إلحاق العقد.

### عقد التسليم النشط — 2026-10-14 (R-L1-4) — إعادة نشر الدرس 1-4 «القضايا الأخلاقية للذكاء الاصطناعي» بأصوله الـ50 بدل 18

كلمة المالك الحاكمة: «المشروع هو منصة لتعليم البرمجة فلا يصح أن يكون لدينا شيء يعيبنا أو يأخذ علينا من طرف خارجي وكلهم سيكونوا داخل هذا المجال»، و«نشر الدروس بالتوالي والتتابع … بطرق بسيطة ينفع تتكرر بلا أي أخطاء فيما بعد»، و«لك الإذن والاعتماد الكامل منى … طالما كان لديك أدلة تجعلك متأكد بنسبة 100%»، و«ما يعيبنا أيضًا … طريقة استخدامنا لنماذج الذكاء الاصطناعي بشكل مستقل».

كلام المالك نصًّا: المهمة «محتاج الخطوة التالية تكون إعادة نشر الدرس الرابع فى الوحدة الأولي بنفس الطريقة التى اتبعناها مع مراعاة إنى عدلت الأصول فى `parmaga-content`». والإذن «لك الإذن والاعتماد الكامل منى وضعته بيدك طالما كان لديك أدلة تجعلك متأكد بنسبة 100% وهذا هو الدافع الذى دفعنى لمحادثتى معك». والسؤال الرئيسي بنصه المكتوب: «ما القضايا الأخلاقية التي تنشأ مع انتشار الذكاء الاصطناعي، وما المبادئ التي ينبغي أن توجه كيفية استخدامنا له؟»، و«Guiding question: What ethical issues arise as AI spreads, and what principles should guide how we use it?»، والإنجليزي مسجَّل هنا وحده إذ لا مفتاح له في الـconfig. ولم يرد المالك بأيوه أو لا على جدول الأوصاف ولا العنوان ولا رسالة العهدة ولا تعديل README، فاعتُمدت بإذنه المشروط بالدليل: الأوصاف تطبيق حرفي لقاعدته المعايرة على 1-3 (42/42)، والعنوان القائم باقٍ لأن page-001 القديمة فيها النص نفسه، وأرقام الرسالة مقيسة، وREADME سطره 196 وحده. ومراجعة عينه بنصها: «نعم راجعت الـ50 صفحة بعيني، وكل البنود سليمة وكل شيء يعمل بشكل سليم، ومن ضمنها page-008 وأي صفحة فيها % وماشتفش أي عيب في العارض نفسه بمعنى أن كل شيء يعمل كما خطط له تماما».

حالة (R-L1-3): دُمج بطلب الدمج #92 في `19726eb`، وأبواه `f0c1ff1` و`fae0129`، والتزاماه `ae7382f` (إعادة نشر 1-3، 47 ملفًا) و`fae0129` (إصلاح زر «إظهار الصفحة كاملة» مع الدفتر، 4 ملفات). وCI (push) على `19726eb` بحالة success، Confirmed بمخرج `parmaga-ci` (run 38185622709). وBrowser baseline على #92 (pull_request، run 38185567661) أعطى `49 refs, expected 49` و`BASELINE: PASS`، Confirmed. والزر أُصلح وجرّبه المالك على 1-3 و1-1.

العهدة: `c1c7044391f5f18eab649b5991f00a6a338c218b` في `parmaga-content`، التزام محلي واحد فوق `266a0a6` بـ`git add` بالمسار الصريح لمجلد 1-4، بلا دفع، بتاريخ 2026-10-14 (15:10:59 +0300). فيه 50 ملفًا داخل مجلد 1-4 وحده: 18 معدَّلة (page-001 … page-018) و32 جديدة (page-019 … page-050)، بلا حذف، ومجموعها 691979 بايتًا، وبصمة الحزمة `64bd88eab83b4fbd`، وblob كل أصل يطابق ملفه (50/50). ورسالته 10 أسطر (أول sha256 لها `3b67eeebc3b07cf5`) مطابقة بـ`cmp`، وتحل محل عهدة `89d9694`. والتزامات `parmaga-content` غير المدفوعة صارت 9، وأصول 2-3 الأربعة عشر غير المتتبعة لم تُمس.

التنفيذ: تجربة كاملة في `/tmp/r14dry` (clone محلي) ببصمة من 40 صفرًا وتاريخ 2026-10-14، ثم الفرع من `19726eb`، والأصول من العهدة بـ`git cat-file blob` و`git hash-object` يطابق العهدة (50/50). والـconfig بُني من نصوص config 1-3 باستبدال مراسٍ موجودة مرة واحدة بأرقام مقيسة، وحارس البقايا صفر، وصيغة الكتابة تعيد الـconfigs الستة بايتًا ببايت، ومنشئ D7 أعاد 1-1 (49/49) و1-2 (45/45) و1-3 (42/42) و1-4 القديم (18/18) و2-1 (17/17) و2-2 (17/17). ثم `inventory` بلا `--force` و`all --in-place`، والرئيسة و`sitemap.xml` `already-patched`، وإعادة `all` للستة `exit=0` و`t_repo=0`، وملفات الفرع تطابق التجربة 57/57 بعد استبدال البصمة. و`displayTitleAr` باقٍ «القضايا الأخلاقية للذكاء الاصطناعي» لأن page-001 في عهدة `89d9694` فيها «القضايا الأخلاقية المتعلقة بالذكاء الاصطناعي» نفسها، و`displayTitleEn` «Ethical Issues with AI». والأوصاف بقاعدة المالك: 8 عناوين رئيسية (page-002، page-005، page-007، page-036، page-039، page-042، page-045، page-050) والافتتاحية و41 صفحة «تابع: »، وأطولها 25 حرفًا. و8 عناصر نص عند `y ≥ 1188` كلها في page-008 أعلاها 1234، و12 بندًا فيها علامة النسبة المئوية في page-026 وpage-040، ولا ذيل نص ولا علامات خاصة، وراجعها المالك بعينه.

التعثرات: توقعتُ أن يظهر `pivotQuestionAr` في HTML صفحة الدرس فجاء 0، والسبب أن الأداة تستعمله في ملف السياق وحده (`tools/publish_lesson.py` السطر 300)، وسؤال 1-3 المنشور 0 كذلك، فالخطأ في التوقع لا في النشر. وتوقعتُ 9 أسطر لرسالة العهدة والصحيح 10، فأوقف الحارس الأمر قبل أي `git add`، ثم أُعيد بحارس 10 أسطر وبصمة الرسالة. ولا كتابة خاطئة في أي من المستودعين.

README في الخطوة 4: تغيّر السطر 196 وحده، وبقي 264 سطرًا CRLF، بثلاثة استبدالات كل منها موجود مرة واحدة: «كما في الدرسين 1-4 و2-2» صارت «كما في الدرس 2-2»، و«أما في إعادة نشر الدرس 1-3 فبقاعدة المالك المكتوبة» صارت «أما في إعادة نشر الدرسين 1-3 و1-4 فبقاعدة المالك المكتوبة»، و«كما في إعادة نشر الدرسين 1-1 و1-3.» صارت «كما في إعادة نشر الدروس 1-1 و1-3 و1-4.». فبصمة README المسجلة في (R-L1-3) لم تعد صالحة.

الأدلة، Confirmed locally: على الفرع قبل الالتزام أعطى `python3 tools/verify_lesson.py .` النتيجة `RESULT: PASS (0 errors)` لستة مرشحين، و`python3 -m unittest discover -s tests` أعطى `Ran 302 tests` ثم `OK`، و`git -c core.whitespace=cr-at-eol diff --cached --check` صفرًا. وسياق 1-4 6773 بايتًا (الهامش 1227)، و`html_refs=50` وآخرها page-050، و`declaredPageCount=50`، ولا تغيّر في `index.html` و`sitemap.xml` و`assets/js` والأداتين و`browser_baseline.py` و`tests` و`docs/decisions` و`.github`. وأعاد أمر الالتزام الأدلة بعد كتابة الدفتر، والالتزام 56 ملفًا: 24 معدَّلًا و32 جديدًا.

بصمات sha256، Confirmed locally: README.md `85cca5b51b6769d3f3d00dfb300486e0638960b75432fe27600e78186c78b285`، config 1-4 `5eac02f5c6d7a5aed15840874638e2854c423d71ebe8ce8c0532e0a3d2aa2fcc`، Manifest 1-4 `91c61863e55db7b7159fd248b91353c3d5cd22858c541e93594a4a667350f88c`، صفحة 1-4 `881a711db3a96a02fbfb9a9b1a6850c7338e9296cface510f673faa8177bc18e`، سياق 1-4 `d611b3cd02bc3f0f56a51c719b4fb2ffd7dc5e8bb844ef46e3dfa6ca81455409`، `tools/browser_baseline.py` `8a8ed0c98628906394cbfd634940edf5290d2861b6db88720840487a64858bd5`، العارض `assets/js/lesson-viewer.js` `880510aca9a1cb12c7d468a5cf23462627e7ea822d796e79d851ba819e026278`، `tests/test_install_promotion_contract.py` `4e33cc1ee2d94d4cd26466039a5cfb57fb98941ec1aad845c06264bb9d2c4de1`، `tests/test_lesson_board_contract.py` `cecabb16c38fcb206f1a93f25741d77a658b8cce237068c38ce2372195d8b5c0`. ولم يتغير منذ (R-L1-3): العارض و`browser_baseline.py` والاختباران، و`publish_lesson.py` `e7dcc640702a2b75`، و`verify_lesson.py` `97d41de398a0f52f`، و`test_publish_lesson.py` `beccecb92fe9d442`، و`test_lesson_ui_contract.py` `cebb9d2a63b0e846`، وADR-0024 `b7d17f95803b8e4c`، و`index.html` `7f36f350d76d604b`، و`sitemap.xml` `ef620cb2e5ee4784`.

Unknown قائم: لا اختبار آلي يرى الحركة، فبوابة عين المالك شرط في كل درس. و marker يُحذف (9 عناصر). و filter يُحذف من 3 عناصر قيست في 1-3 القديم ولم يُعَد قياسها على أصوله الجديدة. وهامش سياق 2-2 22 بايتًا، وهامش سياق 1-3 87 بايتًا، وهامش سياق 1-4 1227 بايتًا. وتبسيط بناء الـconfig يمس ADR-0024. ووصف page-042 في 1-1 ضعيف. وأوصاف «تابع: » في 1-3 تتكرر نصًّا في صفحات متتالية، أكثرها «تابع: متى نحذر؟» في 7 صفحات، وفي 1-4 «تابع: قاموس المصطلحات» في 28 صفحة متتالية (page-008 … page-035)، والنص الكامل في HTML. والشرط الميت `if (activeSaved)` باقٍ في `applyReduced` وقد يجمّد الصفحة إن تغيّر إعداد تقليل الحركة أثناء الكتابة، وفي `returnToFull` و`onReplay` و`startAnimation` بلا أثر مرصود. وBrowser baseline يقيس 1-1 وحده. ولا Structured Data في صفحات الدروس. و`pivotQuestionAr` لا يظهر في HTML أي درس بل في السياق والـManifest وحدهما، وهذا يمس SEO، وإصلاحه يمس الأداة ويحتاج «أيوه» صريحة. والخطوط قد تغيب على أندرويد. والسجلان التاريخيان في ADR-0005 وADR-0024. وبصمتا README المسجلتان في (R-L1-2) و(R-L1-3) لم تعودا صالحتين لأن السطر 196 تغيّر. وبقية (L2-2). والتزامات parmaga-content التسعة غير مدفوعة. وصوت الكلام في المختبر غير مطلوب.

إذن المالك القائم: إذن كامل بالكتابة والالتزام والدفع على فرع متى اكتمل الدليل. ويبقى خارجه: فتح طلب الدمج ودمجه، وتوسيع النطاق بلا موافقة صريحة، وأي تحرير تحت حدّ الأرشيف إلا إلحاق العقد المنسوخ بذيله حرفيًّا، و`git branch -D`، و`--force`، وتعديل `tools/verify_lesson.py`.

الفرع: `publish/chapter-01-lesson-04-r2` من `19726eb` بالتزام واحد، يفتح المالك طلب الدمج ويدمجه بـ«Create a merge commit»، ثم يُتحقق على `main` (`HEAD^1` هو `19726eb`، وشجرة HEAD هي شجرة رأس الفرع، والدفتر 2901 سطر، وPASS، و302 OK)، وبعدها فقط يُحذف الفرع محليًّا ومن الريموت ويُشغَّل `parmaga-ci`.

الخطوة التالية الواحدة: بعد دمج هذا الطلب والتحقق منه، نشر الدرس 2-3 «الاستجابة للحوادث وإدارة المخاطر» (السطر 137 في `index.html`) بأصوله الأربعة عشر غير المتتبعة في `parmaga-content`، إلا أن يكتب المالك غير ذلك.

شروط التوقف: HEAD لا ينحدر من دمج هذا الطلب، أو بصمة تخالف ما سبق، أو فشل يخالف 302 OK، أو wrote=True داخل المستودع، أو تغيُّر `git status` بإعادة `all`، أو `.py` جديد تحت `tools/`، أو خلط إصلاح العارض بنشر درس أو بإصلاح آخر، أو تعديل أصل SVG أو `parmaga-content`، أو تعديل العارض بلا عرض الفرق و«أيوه»، أو baseline على الطلب يخالف «49 refs, expected 49»، أو كتابة تحت حدّ الأرشيف غير إلحاق العقد.

### عقد التسليم النشط — 2026-11-01 (R-L2-1) — إعادة نشر الدرس 2-1 «تقنيات التشفير والمصادقة» بأصوله الـ48 بدل 17

كلمة المالك الحاكمة: «المشروع هو منصة لتعليم البرمجة فلا يصح أن يكون لدينا شيء يعيبنا أو يأخذ علينا من طرف خارجي وكلهم سيكونوا داخل هذا المجال»، و«نشر الدروس بالتوالي والتتابع … بطرق بسيطة ينفع تتكرر بلا أي أخطاء فيما بعد»، و«لك الإذن والاعتماد الكامل منى … طالما كان لديك أدلة تجعلك متأكد بنسبة 100%»، و«ما يعيبنا أيضًا … طريقة استخدامنا لنماذج الذكاء الاصطناعي بشكل مستقل».

كلام المالك نصًّا: مهمته: «محتاج الخطوة التالية تكون إعادة نشر الدرس الأول فى الوحدة الثانية بنفس الطريقة التى اتبعناها مع مراعاة إنى عدلت الأصول فى `parmaga-content`». وبعد قياس الأصول خارج 2-1: «كل اللى حصل إنى خلصت أصول الترم الأول وكل الدروس التى لم تنشر هي التى تم التعديل عليها فقط». والسؤال المحوري بخطه: «السؤال الرئيسي: كيف تعمل تقنيات التشفير والمصادقة معًا للحفاظ على أمان الاتصال والخدمات عبر الإنترنت؟» و«Guiding question: How do cryptographic technologies and authentication work together to keep online communication and services secure?»، فاعتُمد السؤال العربي حرفيًّا بحذف التسمية، والسطر الإنجليزي مسجل هنا وحده إذ لا حقل له في الـconfig. وعلى الأسئلة السبعة (جدول الأوصاف، والسؤال، ورسالة العهدة، وREADME 196 أ وب وج، وصيغ الملاحظات 5 و11 و12 وقيد constraintsAr، وقصد تعديل أصول 2-2، والخطوة التالية): «موافقك على كل شيء وفعلا أنا ناوي أعيد نشر الدرس التانى فى الوحدة التانية فى الخطوة التالية مباشرة ثم الدروس بالتتابع إلى أن نصل إلى اخر درس ف الوحدة الرابعة والترم الأول عموما». ومراجعته بعينه في المتصفح على الفرع بعد ok=1: «أيوه» على البنود التسعة كلها، وهي عدد الصفحات 48 وأولها وآخرها، والكتابة، والتشغيل والإيقاف، و«إظهار الصفحة كاملة» أثناء الكتابة وبعد الإيقاف، والإعادة، والتنقل، والقلم والعصافير، والصفحات الـ15 في المنطقة السفلى، وpage-038 وعلامة النسبة فيها.

حالة (R-L1-4): دُمج بطلب الدمج #93 في `d536b2e`، وأبواه `19726eb` و`db44fb9`، والتزامه الوحيد `db44fb9` (56 ملفًا: 24 معدَّلًا و32 جديدًا). وCI (push) على `d536b2e` success، Confirmed (run 38567005231). وBrowser baseline على #93 (pull_request، run 38566890422) أعطى `49 refs, expected 49` و`BASELINE: PASS`، Confirmed، وGate A success. والتحقق بعد الدمج: شجرة HEAD تساوي شجرة رأس الفرع، والبصمات التسع مطابقة، والدفتر 2901 سطر، و`verify_lesson` PASS، و302 اختبار OK، والفرع حُذف محليًّا ومن الريموت و`stale_refs=0`، وأُعيد قياس ذلك في أول أمر لهذه الجلسة.

العهدة: التزام محلي واحد في parmaga-content هو `376ba3037295a7d136a54abcac021abd9df5e239` بتاريخ 2026-11-01 فوق `c1c7044`، بـ`git add` على مسار 2-1 الصريح، أدخل 48 ملفًا (17 معدَّلًا للصفحات 001–017 و31 جديدًا للصفحات 018–048) بلا حذف، مجموعها 835412 بايت، وبصمتها المجمعة `d614268dedb5a56b`، وحلّ محل عهدة `1d9a5f2` ذات الصفحات السبع عشرة. ورسالته بالنص الذي وافق عليه المالك، 10 أسطر، بصمتها `8614148d66c742ee`، وطابقها `cmp`. وblob كل أصل يطابق ملفه، و`unpushed=10`، ولا دفع. وبقيت 439 حالة خارج 2-1 بلا لمس: في 2-2 المنشور 17 معدَّلًا و24 جديدًا، وفي 2-3 و3-1 و3-2 و3-3 و4-1 و4-2 و4-3 و4-4 على الترتيب 34 و36 و40 و39 و25 و72 و69 و83 غير متتبع.

التنفيذ: تجربة جافة كاملة في `/tmp/r21dry` (clone محلي) ببصمة من 40 صفرًا وتاريخ 2026-11-01، بسكربت `/tmp/r21dry/build.py` الذي يحوي الدوال المعايرة وقالب config 1-4، وعايرها على الدروس الستة (1-1 49/49، و1-2 45/45، و1-3 42/42، و1-4 50/50، و2-1 القديم 17/17، و2-2 17/17) وصيغة الكتابة 6/6، وحارس البقايا الآلي (19 نصًّا وأرقام القالبين ناقصًا المقيس) أعطى صفرًا. ثم استُخرجت الأصول من العهدة بـ`cat-file blob` وطابق `hash-object` العهدة، وأعاد البناء بالأصفار التجربة بايتًا ببايت، وطابق البناء بالبصمة الحقيقية التجربة بعد استبدال البصمة وحدها. ثم الفرع من `d536b2e`، و`inventory` بلا `--force`، و`all --in-place`، والرئيسة و`sitemap` `already-patched`، وإعادة `all --in-place` للستة `exit=0 t_repo=0`. والقياس: 48 صفحة، و11 عنوانًا رئيسيًّا (page-002، page-005، page-009، page-014، page-021، page-025، page-029، page-035، page-039، page-044، page-046) و36 وصف «تابع: »، وأطول وصف 34 حرفًا، و493 بندًا تساوي 493 عنصر نص، و52 عنصر نص عند `y ≥ 1188` في 15 صفحة أعلاها 1236 في page-015، وبندان فيهما علامة النسبة في page-038، وصفر ذيل وصفر < أو > أو &، والعنوان «تقنيات التشفير والمصادقة» مطابق في page-001 القديمة والجديدة فلم تتغير الرئيسة و`sitemap`، و`ctx_bytes` 7057، و`html_refs` 48، و`declaredPageCount` 48، و`pivot_in_html 0 pivot_in_ctx 1`، وطابقت ملفات الفرع الـ55 ملفات التجربة بعد استبدال البصمة، و`raw_diff` الـconfig والـManifest وحدهما.

التعثرات: ثلاثة، كلها في توقعات المنفّذ والحراس صحيحة، ولم يُكتب شيء بسببها. الأول: توقع التسليم `outside_2-1_not_2-3=0` و`lesson_2-3_untracked=14`، فقيس 405 و34، لأن المالك أكمل أصول الترم الأول بعد كتابة التسليم، فأُوقف وقيس التوزيع بأمر قراءة قبل أي كتابة. والثاني: استدعاء `tools/verify_lesson.py` بلا وسيط أعطى `RESULT: ERROR (usage)`، والصحيح كما في CI والدفتر `python3 tools/verify_lesson.py .`. والثالث: إعادة `all` بلا `--in-place` تطلب `--output-dir` فخرجت بـ2 للستة مع `t_repo=0`، والصحيح `all --in-place` وأعطى `rc=0 t_repo=0`. والاختبارات تُشغَّل كما في CI: `python3 -m unittest discover -s tests -p 'test_*.py'`.

README في الخطوة 4: تغيّر السطر 196 وحده بثلاثة FIND/REPLACE وافق عليها المالك، كل FIND مرة واحدة في السطر وفي الملف، وCRLF محفوظة و264 سطرًا: «وهي تعيد الدرسين 2-1 و2-2.» صارت «وهي تعيد الدرس 2-2 والنشر الأول للدرس 2-1.»، و«أما في إعادة نشر الدرسين 1-3 و1-4 فبقاعدة المالك المكتوبة» صارت «أما في إعادة نشر الدروس 1-3 و1-4 و2-1 فبقاعدة المالك المكتوبة»، و«كما في إعادة نشر الدروس 1-1 و1-3 و1-4.» صارت «كما في إعادة نشر الدروس 1-1 و1-3 و1-4 و2-1.».

الأدلة، Confirmed locally على الفرع: `python3 tools/verify_lesson.py .` أعطى `RESULT: PASS (0 errors)` لستة مرشحين، والاختبارات `Ran 302 tests` ثم `OK`، و`git -c core.whitespace=cr-at-eol diff --check` نظيف، و`core_changed=0` قبل كتابة الدفتر لـ`index.html` و`sitemap.xml` و`assets/js` والأداتين و`browser_baseline.py` و`tests` و`docs/decisions` و`docs/ai` و`.github`، وبصمتا `index.html` `7f36f350d76d604b` و`sitemap.xml` `ef620cb2e5ee4784` لم تتغيرا، ولا `publish_lesson.py` `e7dcc640702a2b75` ولا `verify_lesson.py` `97d41de398a0f52f`.

بصمات sha256، Confirmed locally: `README.md` `e85fa0e63a97a07f407ec6c57b34c224f22302106008209836f09b416b61352c`، وconfig 2-1 `64b482ad4e9438dd90da3855234184677fd69aa9c43cafb8479ccfcaca5bf4d9`، وManifest 2-1 `42d2ce22db69dd44143d93b68dd7fdb473c430f0d1958eafdff3e1d81def7927`، وصفحة 2-1 `0b3ae529bee672c6092fc008d3e571560713f09b1b820fa87ea7febf9a237a65`، وسياق 2-1 `f599e625ca5a8cf219ae8be322557dd7f6a474155128a6d048658cd9f54a36e0`، و`tools/browser_baseline.py` `8a8ed0c98628906394cbfd634940edf5290d2861b6db88720840487a64858bd5`، والعارض `assets/js/lesson-viewer.js` `880510aca9a1cb12c7d468a5cf23462627e7ea822d796e79d851ba819e026278`، و`tests/test_install_promotion_contract.py` `4e33cc1ee2d94d4cd26466039a5cfb57fb98941ec1aad845c06264bb9d2c4de1`، و`tests/test_lesson_board_contract.py` `cecabb16c38fcb206f1a93f25741d77a658b8cce237068c38ce2372195d8b5c0`.

Unknown قائم: لا اختبار آلي يرى الحركة، فبوابة عين المالك شرط في كل درس. و marker يُحذف (9 عناصر). و filter يُحذف من 3 عناصر قيست في 1-3 القديم ولم يُعَد قياسها على أصوله الجديدة. وهامش سياق 2-2 22 بايتًا، وهامش سياق 1-3 87 بايتًا، وهامش سياق 1-4 1227 بايتًا، وهامش سياق 2-1 943 بايتًا. وتبسيط بناء الـconfig يمس ADR-0024. ووصف page-042 في 1-1 ضعيف. وأوصاف «تابع: » في 1-3 تتكرر نصًّا في صفحات متتالية، أكثرها «تابع: متى نحذر؟» في 7 صفحات، وفي 1-4 «تابع: قاموس المصطلحات» في 28 صفحة متتالية (page-008 … page-035)، وفي 2-1 «تابع: كيف يتفق غريبان على سر؟» في 6 صفحات متتالية (page-015 … page-020)، والنص الكامل في HTML. والشرط الميت `if (activeSaved)` باقٍ في `applyReduced` وقد يجمّد الصفحة إن تغيّر إعداد تقليل الحركة أثناء الكتابة، وفي `returnToFull` و`onReplay` و`startAnimation` بلا أثر مرصود. وBrowser baseline يقيس 1-1 وحده. ولا Structured Data في صفحات الدروس. و`pivotQuestionAr` لا يظهر في HTML أي درس بل في السياق والـManifest وحدهما، وهذا يمس SEO، وإصلاحه يمس الأداة ويحتاج «أيوه» صريحة. والخطوط قد تغيب على أندرويد. والسجلان التاريخيان في ADR-0005 وADR-0024. وبصمات README المسجلة في (R-L1-2) و(R-L1-3) و(R-L1-4) لم تعد صالحة لأن السطر 196 تغيّر. وبقية (L2-2). وأصول 2-2 المنشور معدّلة في parmaga-content (17 معدَّلًا و24 جديدًا) ولم تدخل العهدة بعد، وأصول بقية دروس الترم الأول غير متتبعة (398 ملفًا في 2-3 و3-1 حتى 4-4). والتزامات parmaga-content العشرة غير مدفوعة. وصوت الكلام في المختبر غير مطلوب.

إذن المالك القائم: إذن كامل بالكتابة والالتزام والدفع على فرع متى اكتمل الدليل. ويبقى خارجه: فتح طلب الدمج ودمجه، وتوسيع النطاق بلا موافقة صريحة، وأي تحرير تحت حدّ الأرشيف إلا إلحاق العقد المنسوخ بذيله حرفيًّا، و`git branch -D`، و`--force`، وتعديل `tools/verify_lesson.py`.

الفرع: `publish/chapter-02-lesson-01-r2` من `d536b2e`، بالتزام واحد عنوانه `republish(chapter-02/lesson-01): 48 SVG assets replacing 17, manifest, context and lesson HTML; record contract (R-L2-1)`، فيه 54 ملفًا: 31 جديدًا (page-018 … page-048) و23 معدَّلًا (17 أصلًا، والـconfig، والـManifest، والصفحة، والسياق، وREADME، والدفتر)، ودُفع إلى الريموت. وفتح الطلب ودمجه بـ«Create a merge commit» للمالك، ثم التحقق بعد الدمج قبل حذف الفرع.

الخطوة التالية الواحدة: بعد دمج هذا الطلب والتحقق منه، إعادة نشر الدرس 2-2 «تصميم أمن الشبكات» بأصوله المعدّلة في `parmaga-content` (قيس فيها 17 معدَّلًا و24 جديدًا)، ثم بقية دروس الترم الأول بالتتابع حتى آخر درس في الوحدة الرابعة، بطلب المالك، إلا أن يكتب المالك غير ذلك.

شروط التوقف: HEAD لا ينحدر من دمج هذا الطلب، أو بصمة تخالف ما سبق، أو فشل يخالف 302 OK، أو wrote=True داخل المستودع، أو تغيُّر `git status` بإعادة `all`، أو `.py` جديد تحت `tools/`، أو خلط إصلاح العارض بنشر درس أو بإصلاح آخر، أو تعديل أصل SVG أو `parmaga-content`، أو تعديل العارض بلا عرض الفرق و«أيوه»، أو baseline على الطلب يخالف «49 refs, expected 49»، أو كتابة تحت حدّ الأرشيف غير إلحاق العقد.

### عقد التسليم النشط — 2026-11-01 (R-L2-2) — إعادة نشر الدرس 2-2 «تصميم أمن الشبكات» بأصوله الـ41 بدل 17

كلمة المالك الحاكمة: «المشروع هو منصة لتعليم البرمجة فلا يصح أن يكون لدينا شيء يعيبنا أو يأخذ علينا من طرف خارجي وكلهم سيكونوا داخل هذا المجال»، و«نشر الدروس بالتوالي والتتابع … بطرق بسيطة ينفع تتكرر بلا أي أخطاء فيما بعد»، و«لك الإذن والاعتماد الكامل منى … طالما كان لديك أدلة تجعلك متأكد بنسبة 100%»، و«ما يعيبنا أيضًا … طريقة استخدامنا لنماذج الذكاء الاصطناعي بشكل مستقل».

كلام المالك نصًّا: مهمته: «محتاج الخطوة التالية تكون إعادة نشر الدرس الثاني فى الوحدة الثانية بنفس الطريقة التى اتبعناها»، وخطته: «أنا ناوي أعيد نشر الدرس التانى فى الوحدة التانية فى الخطوة التالية مباشرة ثم الدروس بالتتابع إلى أن نصل إلى اخر درس ف الوحدة الرابعة والترم الأول عموما». وكتب السؤال بسطرين: «السؤال الرئيسي: كيف يمكن لمؤسسة أن تصمم شبكتها بحيث، حتى لو تم اختراق أحد الدفاعات، يظل النظام محميًا؟» و«Guiding question: How can an organization design its network so that, even if one defense is breached, the system stays protected?»، فدخل العربي `pivotQuestionAr` بحذف التسمية، وسُجّل الإنجليزي هنا وحده لأن الـconfig لا حقل له. وبعد أن أصلح ذيول page-013 بيده: «تم التعديل على الصفحة 013». وعلى جدول الأوصاف (41 صفحة) وعلى السؤال: «1. أيوه» و«2. أيوه». وعلى رسالة العهدة، وأزواج README 196 الخمسة، والملاحظة 5 وجملة `constraintsAr`، والملاحظة 11، والملاحظة 12، وإبقاء علامة الاتجاه في page-013: «1. أيوه» و«2. أيوه» و«3. أيوه» و«4 و 5 و 6 أيوه بردو». وبعد مراجعة صفحات 2-2 الـ41 بعينه في المتصفح: «إجابة الأسئلة التسعة: أيوه.»

حالة (R-L2-1): دُمج بطلب الدمج #94 في `7533b088bc29892bee9c349d1165b9882d4b72fb`، وأبواه `d536b2e` و`8bdd424`، والتزامه الوحيد `8bdd424` (54 ملفًا: 31 جديدًا و23 معدَّلًا). وCI (push) على `7533b08` success، Confirmed (run 41284226408). وBrowser baseline على #94 (pull_request، run 41284132835) أعطى `49 refs, expected 49` و`BASELINE: PASS`، Confirmed، وGate A success. والتحقق بعد الدمج: شجرة HEAD تساوي شجرة الرأس، و`changed_vs_base=54 A=31 M=23`، والبصمات التسع مطابقة، والدفتر 2931 سطرًا وبصمته `4f1b432e1164fd18`، وPASS لستة مرشحين، و302 اختبار OK، والفرع حُذف محليًّا ومن الريموت، و`stale_refs=0`. وأعاد أول أمر في هذه الجلسة قياس ذلك فطابق.

العهدة: التزام محلي واحد في `parmaga-content` هو `63218f5bf165bc7e181298fc3db1694bf387fcac` بتاريخ 2026-11-01، أبوه `376ba30`، بـ`git add` للمسار الصريح لمجلد 2-2: 41 ملفًا، 24 `A` هي page-018 … page-041، و17 `M` هي page-001 … page-017، و`foreign=0`، وblob كل أصل يطابق ملفه. المجموع 723300 بايت، وبصمة الأصول المجمعة `28838853c48609b8`. والرسالة 13 سطرًا بصمتها `102d08accae91137`، وطابقت الملف بـ`cmp` مع `--cleanup=verbatim -F`. وحلّت محل عهدة 2-2 السابقة `50753b1d6e494863729564439c69579bd48b9009` (17 صفحة). وبقي خارج 2-2 398 ملفًا غير متتبع بالـmd5 نفسه `7df541dd1f84d56f`، و2-3 بـ34، ولم يُدفع شيء (`unpushed=11`).

التنفيذ: تجربة جافة كاملة في `/tmp/r22dry` (clone بلا hardlinks) بسكربت `/tmp/r22dry/build.py` بصمته `2347e3bd24558683`: المعايرة `calib` للدروس الستة 49/49 و45/45 و42/42 و50/50 و48/48 و17/17، و`calib_format 6 / 6`، و`calib_pages` لـ1-3 و1-4 و2-1 `1 struct 1 fonts 6`. والبناء على قالب config 2-1 (20 مفتاحًا، و14 ملاحظة، و7 أقسام) بمراسٍ كل منها مرة واحدة، والمفاتيح الثابتة من config 2-2 القديم، و`pivotQuestionAr` بنص المالك، والأوصاف بقاعدته (12 عنوانًا رئيسيًّا، والافتتاحية، و28 صفحة «تابع: »)، و`displayTitleAr` «تصميم أمن الشبكات» من سطر الرئيسة، و`displayTitleEn` «Network Security Design». وحارس البقايا `bad_nums [] unknown_nums [] bad_str []` على 26 نصًّا ممنوعًا، و`dry_files` 48 بصمته `cf2c4f5913b548a1`، والأصلان لم يُلمسا. ثم استُخرجت الأصول من blobs العهدة (`blob_ok=1 same_as_dry=1`)، وبُني الـconfig مرتين: بالأصفار مطابقًا للتجربة بايتًا ببايت، وبالبصمة الحقيقية مطابقًا لها بعد استبدال البصمة وحدها. ثم الفرع من `7533b08`، و`inventory` بلا `--force`، و`all --in-place` بنتيجة `already-patched` للرئيسة و`sitemap` لأن العنوان لم يتغير، وإعادة `all --in-place` للستة `exit=0 pass=6 t_repo=0`، و`match 48 of 48`، و`raw_diff` الـconfig والـManifest وحدهما.

التعثرات: أوقف القياس الأول النشر بـ`text_level_tail 5` و`new_missing_chars 109` في page-013، وسببهما الذيول الخمسة نفسها (مجموع حروفها 109)، فأصلحها المالك بيده قبل العهدة. وأعاد القياس `tails 0` و`missing 0`، والجمل الخمس كاملة، و496 بندًا كما كانت، والمجموع 723300 بايت، أي 75 بايتًا زيادة. ووُجدت في page-013 علامة اتجاه U+200F في أول البند «VPN: تقنية تبني نفقًا…» لم يتوقعها التسليم، فبقيت كما وصلت بقرار المالك. وقال المنفّذ إن رسالة العهدة 12 سطرًا وهي 13، وكان الحارس بـ`cmp` صحيحًا. ولم تخالف بقية التوقعات.

README في الخطوة 4: تغيّر السطر 196 وحده، بخمسة أزواج وافق عليها المالك حرفيًّا، وكل FIND فيها مرة واحدة في السطر وفي الملف: «وهي تعيد الدرس 2-2 والنشر الأول للدرس 2-1.» صارت «وهي تعيد النشر الأول للدرسين 2-1 و2-2.»، و«كما في إعادة نشر الدروس 1-1 و1-3 و1-4 و2-1.» صارت «كما في إعادة نشر الدروس 1-1 و1-3 و1-4 و2-1 و2-2.»، و«كما في الدرس 2-2،» صارت «كما في النشر الأول للدرس 2-2،»، و«أما في إعادة نشر الدروس 1-3 و1-4 و2-1 فبقاعدة» صارت «أما في إعادة نشر الدروس 1-3 و1-4 و2-1 و2-2 فبقاعدة»، و«وهذه القاعدة تعيد الدروس الخمسة الأولى» صارت «وهذه القاعدة تعيد الدروس الستة الأولى» بعد أن أعادت `displayTitleEn` في الدروس الستة. وبقي 264 سطرًا بـCRLF، والفرق 25 بايتًا.

الأدلة (Confirmed locally): `python3 tools/verify_lesson.py .` أعطى `RESULT: PASS (0 errors)`، و`Ran 302 tests` و`OK`، و`core_changed=0`، و`git -c core.whitespace=cr-at-eol diff --check` صفر. و`ctx_bytes` 7255 (الهامش 745)، و`html_refs=41`، و`declaredPageCount=41`، و`zeros_in_manifest 0`، و`pivot_in_html 0 pivot_in_ctx 1`، وآخر بند «Airport security» في HTML. والمنطقة السفلى: 17 عنصر نص عند `y ≥ 1188` في 6 صفحات (page-004، page-009، page-020، page-029، page-030، page-032)، أعلاها 1234 في page-009، سُجّلت ولم توقف النشر. ولا بند فيه `%` ولا `<` ولا `>` ولا `&`. وراجع المالك الصفحات الـ41 بعينه، وقال «أيوه» على الأسئلة التسعة: العدد وأول الصفحات وآخرها، والكتابة، والتشغيل والإيقاف، و«إظهار الصفحة كاملة»، والإعادة، والتنقل، والقلم والعصافير، والمنطقة السفلى، وpage-013. وCI وBrowser baseline على الطلب لم يُقرآ بعد، ومكانهما «حالة (R-L2-2)» في العقد التالي.

بصمات sha256 (Confirmed locally): `README.md` `d8002316f484c286c0af710d3d2638dd3ff97eed8d731fe9458c29255f9d0e3f`، وconfig 2-2 `843f5c2b5252b4e34362430fd361849366a10c20dc8b9d8ef8e11975bdb7b0c8`، وManifest 2-2 `d2c195b9fcb7625ab319475e105bff4b64795a692c4864ade2c3ea70d3e13ba4`، وصفحة 2-2 `e903f3501f23f7bb8d2126b9b045b1e235c539db5696bf44878b506879f6ef06`، وسياق 2-2 `ea92da2d97f9b233b98cb94923c963ab6152a81816baa4425e2059c13a44e7f7`، و`tools/browser_baseline.py` `8a8ed0c98628906394cbfd634940edf5290d2861b6db88720840487a64858bd5`، والعارض `assets/js/lesson-viewer.js` `880510aca9a1cb12c7d468a5cf23462627e7ea822d796e79d851ba819e026278`، و`tests/test_install_promotion_contract.py` `4e33cc1ee2d94d4cd26466039a5cfb57fb98941ec1aad845c06264bb9d2c4de1`، و`tests/test_lesson_board_contract.py` `cecabb16c38fcb206f1a93f25741d77a658b8cce237068c38ce2372195d8b5c0`. ولم تتغير (أول 16 حرفًا): `publish_lesson.py` `e7dcc640702a2b75`، و`verify_lesson.py` `97d41de398a0f52f`، و`test_publish_lesson.py` `beccecb92fe9d442`، و`test_lesson_ui_contract.py` `cebb9d2a63b0e846`، وADR-0024 `b7d17f95803b8e4c`، و`index.html` `7f36f350d76d604b`، و`sitemap.xml` `ef620cb2e5ee4784`.

Unknown قائم: لا اختبار آلي يرى الحركة، فبوابة عين المالك شرط في كل درس. و marker يُحذف (9 عناصر). و filter يُحذف من 3 عناصر قيست في 1-3 القديم ولم يُعَد قياسها على أصوله الجديدة. وهامش سياق 2-2 745 بايتًا، وهامش سياق 1-3 87 بايتًا، وهامش سياق 1-4 1227 بايتًا، وهامش سياق 2-1 943 بايتًا. وتبسيط بناء الـconfig يمس ADR-0024. ووصف page-042 في 1-1 ضعيف. وأوصاف «تابع: » في 1-3 تتكرر نصًّا في صفحات متتالية، أكثرها «تابع: متى نحذر؟» في 7 صفحات، وفي 1-4 «تابع: قاموس المصطلحات» في 28 صفحة متتالية (page-008 … page-035)، وفي 2-1 «تابع: كيف يتفق غريبان على سر؟» في 6 صفحات متتالية (page-015 … page-020)، وفي 2-2 «تابع: من سور القلعة إلى انعدام الثقة» في 5 صفحات متتالية (page-027 … page-031)، والنص الكامل في HTML. والشرط الميت `if (activeSaved)` باقٍ في `applyReduced` وقد يجمّد الصفحة إن تغيّر إعداد تقليل الحركة أثناء الكتابة، وفي `returnToFull` و`onReplay` و`startAnimation` بلا أثر مرصود. وBrowser baseline يقيس 1-1 وحده. ولا Structured Data في صفحات الدروس. و`pivotQuestionAr` لا يظهر في HTML أي درس بل في السياق والـManifest وحدهما، وهذا يمس SEO، وإصلاحه يمس الأداة ويحتاج «أيوه» صريحة. والخطوط قد تغيب على أندرويد. والسجلان التاريخيان في ADR-0005 وADR-0024. وبصمات README المسجلة في (R-L1-2) و(R-L1-3) و(R-L1-4) و(R-L2-1) لم تعد صالحة لأن السطر 196 تغيّر. وبقية (L2-2). وأصول بقية دروس الترم الأول غير متتبعة (398 ملفًا في 2-3 و3-1 حتى 4-4). والتزامات parmaga-content الأحد عشر غير مدفوعة. وفي page-013 من 2-2 علامة اتجاه U+200F في أول البند «VPN: تقنية تبني نفقًا…»، بقيت كما وصلت بقرار المالك. وصوت الكلام في المختبر غير مطلوب.

إذن المالك القائم: إذن كامل بالكتابة والالتزام والدفع على فرع متى اكتمل الدليل. ويبقى خارجه: فتح طلب الدمج ودمجه، وتوسيع النطاق بلا موافقة صريحة، وأي تحرير تحت حدّ الأرشيف إلا إلحاق العقد المنسوخ بذيله حرفيًّا، و`git branch -D`، و`--force`، وتعديل `tools/verify_lesson.py`.

الفرع: `publish/chapter-02-lesson-02-r2` من `7533b08`، بالتزام واحد فيه 47 ملفًا: 24 `A` هي الأصول الجديدة، و23 `M` هي الأصول الـ17 المعدّلة وREADME والـconfig والـManifest والصفحة والسياق والدفتر. وعنوانه `republish(chapter-02/lesson-02): 41 SVG assets replacing 17, manifest, context and lesson HTML; record contract (R-L2-2)`. والرئيسة و`sitemap.xml` لم يتغيرا. ويفتح المالك الطلب ويدمجه بـ«Create a merge commit»، ورقم الطلب يُقرأ من عنوان التزام الدمج.

الخطوة التالية الواحدة: بعد دمج هذا الطلب والتحقق منه، نشر الدرس 2-3 «الاستجابة للحوادث وإدارة المخاطر» أول مرة بأصوله الـ34 غير المتتبعة في `parmaga-content`، ثم بقية دروس الترم الأول بالتتابع حتى آخر درس في الوحدة الرابعة، بطلب المالك، إلا أن يكتب المالك غير ذلك. وهو نشر أول (عقد L2-3)، يغيّر الرئيسة و`sitemap`، فلا يُفترض فيه `already-patched`.

شروط التوقف: HEAD لا ينحدر من دمج هذا الطلب، أو بصمة تخالف ما سبق، أو فشل يخالف 302 OK، أو wrote=True داخل المستودع، أو تغيُّر `git status` بإعادة `all`، أو `.py` جديد تحت `tools/`، أو خلط إصلاح العارض بنشر درس أو بإصلاح آخر، أو تعديل أصل SVG أو `parmaga-content`، أو تعديل العارض بلا عرض الفرق و«أيوه»، أو baseline على الطلب يخالف «49 refs, expected 49»، أو كتابة تحت حدّ الأرشيف غير إلحاق العقد.

### عقد التسليم النشط — 2026-11-01 (L2-3) — نشر الدرس 2-3 «الاستجابة للحوادث وإدارة المخاطر» أول مرة بأصوله الـ34

كلمة المالك الحاكمة: «المشروع هو منصة لتعليم البرمجة فلا يصح أن يكون لدينا شيء يعيبنا أو يأخذ علينا من طرف خارجي وكلهم سيكونوا داخل هذا المجال»، و«نشر الدروس بالتوالي والتتابع … بطرق بسيطة ينفع تتكرر بلا أي أخطاء فيما بعد»، و«لك الإذن والاعتماد الكامل منى … طالما كان لديك أدلة تجعلك متأكد بنسبة 100%»، و«ما يعيبنا أيضًا … طريقة استخدامنا لنماذج الذكاء الاصطناعي بشكل مستقل».

كلام المالك نصًّا: مهمته: «محتاج الخطوة التالية تكون نشر الدرس الثالث فى الوحدة الثانية بنفس الطريقة التى اتبعناها». وخطته: «أنا ناوي أعيد نشر الدرس التانى فى الوحدة التانية فى الخطوة التالية مباشرة ثم الدروس بالتتابع إلى أن نصل إلى اخر درس ف الوحدة الرابعة والترم الأول عموما»، ونُفّذ منها 2-2 ثم 2-3 بهذا العقد. والسؤال الرئيسي كتبه بسطرين بخط غامق: «سؤال 2-3 الرئيسي: عندما يقع حادث أمني، كيف ينبغي للمؤسسة أن تنظّم استجابتها عبر مراحلها العامة — وكيف تقرر أي المخاطر تعالجها أولًا؟» و«Guiding question: When a security incident happens, how should an organization respond in order — and how does it decide which risks to address first?»، فدخل العربي `pivotQuestionAr` بلا التسمية وعلامات الغامق، والإنجليزي مسجل هنا وحده. ورده على الأسئلة الثمانية (جدول الأوصاف، والسؤال، ورسالة العهدة، وأزواج README الثلاثة، وحذف الملاحظة 11، و`statusAr`، والملاحظات 5 و12 و13 و`constraintsAr`، وصفحات المنطقة السفلى): «إجابة الأسئلة الثمانية: أيوه.». ورده بعد مراجعته بعينه على الأسئلة العشرة (عدد الصفحات وأولها وآخرها، والكتابة، والتشغيل والإيقاف، و«إظهار الصفحة كاملة»، والإعادة، والتنقل، والقلم والعصافير، وصفحات المنطقة السفلى، وصفحات &، وسطر 2-3 في الرئيسة رابطًا يفتح الدرس): «إجابة الأسئلة العشرة: أيوه.».

حالة (R-L2-2): دُمج بطلب الدمج #95 في `810e8a5cb4c124747ba6572281cd235396fa72bc`، وأبواه `7533b08` و`fb691d0`، والتزامه الوحيد `fb691d0` (47 ملفًا: 24 `A` و23 `M`). وفحوص الطلب: Gate A success، وBrowser baseline success (pull_request). وBrowser baseline لصقه المالك (run 41336408924): `49 refs, expected 49` و`BASELINE: PASS`، ونوع الحدث لا يظهر في الملصوق. وCI (push) على `810e8a5` success، Confirmed (run 41336529617، Verify lessons). والتحقق بعد الدمج: الشجرة تساوي شجرة الرأس، و`changed_vs_base=47 A=24 M=23`، و`core_changed=0`، والبصمات التسع مطابقة، والدفتر 2961 سطرًا وبصمته `919799abe9cde461`، وPASS، و302 OK، والفرع حُذف محليًّا ومن الريموت، و`stale_refs=0`. وأعاد أول أمر في جلسة (L2-3) قياس الرأس وأبويه والبصمات التسع والدفتر فطابق (`fp_hex 9 of 9 all 1`). وراجع المالك صفحات 2-2 الـ41 بعينه: «إجابة الأسئلة التسعة: أيوه.».

العهدة: `8629cd7f2cb108b926b15850315948d35ea77064` في `parmaga-content` بتاريخ 2026-11-01، أبوه `63218f5`، و34 ملفًا كلها `A` و581337 بايتًا، وشجرة مجلده `83a45d6df62c5d233b085293f53c8777ab781dcb`، وblob كل أصل مطابق للقرص، وبصمة الأصول المجمعة `93cdb80cdd3c398e`. ورسالته على قالب `50753b1` (7 أسطر) بالأرقام المقيسة، ومطابقة بـ`cmp`. ولم يُدفع: `origin/main` هناك `6bd7b72`، و12 التزامًا غير مدفوع، والحالة 364 غير متتبع (3-1 حتى 4-4) بالـmd5 نفسه `14072e04d06d0afa` قبل الالتزام وبعده.

التنفيذ: تجربة جافة كاملة في `/tmp/r23dry` بسكربت `build.py` (`ce522ef8c8746b7a`) مبني من `/tmp/r22dry/build.py`، على قالب config 2-2 بعد معايرة ستة configs (49 و45 و42 و50 و48 و41، و`calib_format 6 / 6`، و`calib_en 6 / 6`، و`calib_pages` لـ1-3 و1-4 و2-1 و2-2). والـconfig 69074 بايتًا، LF بلا سطر أخير، و20 مفتاحًا بترتيب 2-2، و13 ملاحظة بعد حذف ملاحظة إعادة النشر، و7 أقسام. و`displayTitleAr` من سطر الرئيسة ويرد حرفيًّا في page-001، و`displayTitleEn` «Incident Response and Risk Management»، و`pivotQuestionAr` بنص المالك. والأوصاف بقاعدة المالك: 8 عناوين، وافتتاحية، و25 «تابع». والبنود 371 تساوي عناصر النص 371، وفي 3 بنود العلامة & وتُهرَّب في HTML. وحارس البقايا `bad_nums [] unknown_nums [] bad_str []`. ثم في التنفيذ استُخرجت الأصول من العهدة بـ`cat-file blob`، وبُني الـconfig مرتين: بالأصفار مطابقًا للتجربة، وبالبصمة الحقيقية مطابقًا بعد استبدالها. و`all --in-place` غيّر الرئيسة في السطر 137 من `<p>2-3 — الاستجابة للحوادث وإدارة المخاطر</p>` إلى رابط `action-link` إلى `/courses/programming-ai-baccalaureate-2/term-1/chapter-02/lesson-03/`، وأضاف إلى `sitemap.xml` مدخلًا واحدًا (3 أسطر قبل `</urlset>`)، فصارت مداخله 8.

التعثرات: حارس أمر الكتابة الأول توقع البصمة مرتين في الـconfig نقلًا عن 2-2 بلا قياس، فأوقف `FAIL build_real_ne_dry` قبل إنشاء الفرع وبلا كتابة في المستودعين. وقاس: `snap_in_cfg 1` و`cfg_eq_dry_after_swap 1` و`zeros_in_real 0`، لأن المرة الثانية في 2-2 كانت في ملاحظة إعادة النشر المحذوفة. فصُحّح الحارس إلى مرة واحدة وأُعيد الأمر نفسه فنجح. والدرس: لا يُبنى حارس على رقم من درس سابق قبل قياسه.

README في الخطوة 4: تغيّر السطر 196 وحده بثلاثة أزواج FIND/REPLACE وافق عليها المالك: «كما في إعادة نشر الدروس 1-1 و1-3 و1-4 و2-1 و2-2.» صارت «كما في إعادة نشر الدروس 1-1 و1-3 و1-4 و2-1 و2-2، والنشر الأول للدرس 2-3.»، و«أما في إعادة نشر الدروس 1-3 و1-4 و2-1 و2-2 فبقاعدة المالك المكتوبة» صارت «أما في إعادة نشر الدروس 1-3 و1-4 و2-1 و2-2 والنشر الأول للدرس 2-3 فبقاعدة المالك المكتوبة»، و«وهذه القاعدة تعيد الدروس الستة الأولى.» صارت «وهذه القاعدة تعيد الدروس السبعة الأولى.» بدليل `calib_en 6 / 6` وعنوان 2-3 الإنجليزي. وعبارة قاعدة التسمية لم تُمس لأن التسمية ليست في أصول 2-3. و264 سطرًا وCRLF محفوظة، والفرق 82 بايتًا.

الأدلة (Confirmed locally): `inventory` و`all --in-place` بـexit=0 وPASS لسبعة دروس، وسطرا `patch: root patched` و`patch: sitemap patched` بـ`wrote=True`. وإعادة `all --in-place` للسبعة: `exit=0 pass=7 already_patched_lines=14 t_repo=0`، وصار 2-3 `already-patched`. و`match 41 of 41` مع التجربة، و`raw_diff` الـconfig والـManifest وحدهما، والبصمة مرة واحدة في كل منهما، و`zeros_all 0`. والسياق 6148 بايتًا (الهامش 1852)، و`html_refs 34`، و`declared 34`، و`pivot_in_html 0 pivot_in_ctx 1`، و`desc_in_ctx 34 / 34`، و`&amp;` في HTML 3 مرات ولا & خامًا. و`verify_lesson` PASS لسبعة، و302 OK، و`core_changed=0`، و`diff --check` بـ`cr-at-eol` نظيف. ومراجعة المالك بعينه بالأسئلة العشرة كما في نصه.

بصمات sha256 (Confirmed locally): README `3788512a916f6c6a2e8b4ba30b8b364eb8288610bf53494dfa82b7faba073219`، وconfig 2-3 `134c492c6af0e1a3e22b0afee14911a750d36242e6692a6d55d4131756725ab1`، وManifest 2-3 `18c65031efd8ef47a23480d49de4ed021b372e336c0990c4340f267011870ec6`، وصفحة 2-3 `53a65a0de72f36e2aa5e504726d838dfcb65720a4975f64eaa186a40a709cca1`، وسياق 2-3 `e7ef1d2a01738fd57a741e990b5331b54824b6cc969fcccdab602778c8eb4a35`، و`tools/browser_baseline.py` `8a8ed0c98628906394cbfd634940edf5290d2861b6db88720840487a64858bd5`، والعارض `assets/js/lesson-viewer.js` `880510aca9a1cb12c7d468a5cf23462627e7ea822d796e79d851ba819e026278`، و`tests/test_install_promotion_contract.py` `4e33cc1ee2d94d4cd26466039a5cfb57fb98941ec1aad845c06264bb9d2c4de1`، و`tests/test_lesson_board_contract.py` `cecabb16c38fcb206f1a93f25741d77a658b8cce237068c38ce2372195d8b5c0`. وتغيرت: `index.html` `7ee5bc65179673c3a39f92fc4e31102a56c7a009764af9420b9f466c5947a0fe`، و`sitemap.xml` `0ed2e00bd5cc2fd45b76789b79ba6b39d6b2b21eed326f754819fd6dfb3a213d`. ولم تتغير (أول 16 حرفًا): `tools/publish_lesson.py` `e7dcc640702a2b75`، و`tools/verify_lesson.py` `97d41de398a0f52f`، و`tests/test_publish_lesson.py` `beccecb92fe9d442`، و`tests/test_lesson_ui_contract.py` `cebb9d2a63b0e846`، وADR-0024 `b7d17f95803b8e4c`.

Unknown قائم: لا اختبار آلي يرى الحركة، فبوابة عين المالك شرط في كل درس. و marker يُحذف (9 عناصر). و filter يُحذف من 3 عناصر قيست في 1-3 القديم ولم يُعَد قياسها على أصوله الجديدة. وهامش سياق 2-2 745 بايتًا، وهامش سياق 1-3 87 بايتًا، وهامش سياق 1-4 1227 بايتًا، وهامش سياق 2-1 943 بايتًا، وهامش سياق 2-3 1852 بايتًا. وتبسيط بناء الـconfig يمس ADR-0024. ووصف page-042 في 1-1 ضعيف. وأوصاف «تابع: » في 1-3 تتكرر نصًّا في صفحات متتالية، أكثرها «تابع: متى نحذر؟» في 7 صفحات، وفي 1-4 «تابع: قاموس المصطلحات» في 28 صفحة متتالية (page-008 … page-035)، وفي 2-1 «تابع: كيف يتفق غريبان على سر؟» في 6 صفحات متتالية (page-015 … page-020)، وفي 2-2 «تابع: من سور القلعة إلى انعدام الثقة» في 5 صفحات متتالية (page-027 … page-031)، وفي 2-3 «تابع: الخطر: ماذا نعالج أولًا؟» في 7 صفحات متتالية (page-022 … page-028)، والنص الكامل في HTML. والشرط الميت `if (activeSaved)` باقٍ في `applyReduced` وقد يجمّد الصفحة إن تغيّر إعداد تقليل الحركة أثناء الكتابة، وفي `returnToFull` و`onReplay` و`startAnimation` بلا أثر مرصود. وBrowser baseline يقيس 1-1 وحده. ولا Structured Data في صفحات الدروس. و`pivotQuestionAr` لا يظهر في HTML أي درس بل في السياق والـManifest وحدهما، وهذا يمس SEO، وإصلاحه يمس الأداة ويحتاج «أيوه» صريحة. والخطوط قد تغيب على أندرويد. والسجلان التاريخيان في ADR-0005 وADR-0024. وبصمات README المسجلة في (R-L1-2) و(R-L1-3) و(R-L1-4) و(R-L2-1) و(R-L2-2) لم تعد صالحة لأن السطر 196 تغيّر. وبقية (L2-2). وأصول بقية دروس الترم الأول غير متتبعة (364 ملفًا في 3-1 حتى 4-4). والتزامات parmaga-content الاثنا عشر غير مدفوعة. وفي page-013 من 2-2 علامة اتجاه U+200F في أول البند «VPN: تقنية تبني نفقًا…»، بقيت كما وصلت بقرار المالك. وفي 2-3 ثلاثة بنود فيها العلامة & (page-004 وpage-006 وpage-016)، بقيت كما وصلت بموافقة المالك وتُهرَّب في HTML. وصوت الكلام في المختبر غير مطلوب.

إذن المالك القائم: إذن كامل بالكتابة والالتزام والدفع على فرع متى اكتمل الدليل. ويبقى خارجه: فتح طلب الدمج ودمجه، وتوسيع النطاق بلا موافقة صريحة، وأي تحرير تحت حدّ الأرشيف إلا إلحاق العقد المنسوخ بذيله حرفيًّا، و`git branch -D`، و`--force`، وتعديل `tools/verify_lesson.py`.

الفرع: `publish/chapter-02-lesson-03` من `810e8a5`، بالتزام واحد فيه 42 ملفًا: 38 `A` هي الأصول الـ34 والـconfig والـManifest والصفحة والسياق، و4 `M` هي README و`index.html` و`sitemap.xml` وهذا الدفتر. وعنوانه `publish(chapter-02/lesson-03): 34 SVG assets, manifest, context, lesson HTML, homepage link and sitemap entry; record contract (L2-3)`. ويفتح المالك الطلب ويدمجه بـ«Create a merge commit»، ورقم الطلب يُقرأ من عنوان التزام الدمج.

الخطوة التالية الواحدة: بعد دمج هذا الطلب والتحقق منه، نشر الدرس 3-1 «البنية العامة لتطبيقات الوب» أول مرة بأصوله غير المتتبعة في `parmaga-content` (36 عند آخر قياس، ويُعاد قياسها)، ثم بقية دروس الترم الأول بالتتابع حتى آخر درس في الوحدة الرابعة، بطلب المالك، إلا أن يكتب المالك غير ذلك. وهو نشر أول (عقد L3-1) وأول درس في فصل جديد فيتغير `chapter` في الـconfig، ويغيّر الرئيسة و`sitemap`، فلا يُفترض فيه `already-patched`.

شروط التوقف: HEAD لا ينحدر من دمج هذا الطلب، أو بصمة تخالف ما سبق، أو فشل يخالف 302 OK، أو wrote=True داخل المستودع، أو تغيُّر `git status` بإعادة `all`، أو `.py` جديد تحت `tools/`، أو خلط إصلاح العارض بنشر درس أو بإصلاح آخر، أو تعديل أصل SVG أو `parmaga-content`، أو تعديل العارض بلا عرض الفرق و«أيوه»، أو baseline على الطلب يخالف «49 refs, expected 49»، أو كتابة تحت حدّ الأرشيف غير إلحاق العقد.

### عقد التسليم النشط — 2026-11-02 (L3-1) — نشر الدرس 3-1 «البنية العامة لتطبيقات الوب» أول مرة بأصوله الـ36

كلمة المالك الحاكمة: «المشروع هو منصة لتعليم البرمجة فلا يصح أن يكون لدينا شيء يعيبنا أو يأخذ علينا من طرف خارجي وكلهم سيكونوا داخل هذا المجال»، و«نشر الدروس بالتوالي والتتابع … بطرق بسيطة ينفع تتكرر بلا أي أخطاء فيما بعد»، و«لك الإذن والاعتماد الكامل منى … طالما كان لديك أدلة تجعلك متأكد بنسبة 100%»، و«ما يعيبنا أيضًا … طريقة استخدامنا لنماذج الذكاء الاصطناعي بشكل مستقل».

كلام المالك نصًّا: مهمته (2026-11-01): «محتاج الخطوة التالية تكون نشر الدرس الأول فى الوحدة الثالثة بنفس الطريقة التى اتبعناها». وخطته: «أنا ناوي أعيد نشر الدرس التانى فى الوحدة التانية فى الخطوة التالية مباشرة ثم الدروس بالتتابع إلى أن نصل إلى اخر درس ف الوحدة الرابعة والترم الأول عموما»، ونُفّذ منها 2-2 و2-3 و3-1. وكتب سؤال 3-1 بسطرين: «السؤال الرئيسي: كيف يُبنى تطبيق الويب، وكيف تعمل طبقاته الثلاث معًا للاستجابة لما يفعله المستخدم؟» و«Guiding question: How is a web application structured, and how do its three tiers work together to respond to what a user does?»، فدخل العربي `pivotQuestionAr` بعد حذف التسمية وعلامات الغامق، وسُجّل الإنجليزي هنا وحده. ورده على الأسئلة الثمانية قبل البناء (جدول الأوصاف، والسؤال، ورسالة العهدة، وأزواج README، و`statusAr`، والجمل المتغيرة، وإبقاء U+200F كما وصلت، وصفحات المراجعة): «إجابة الأسئلة الثمانية: أيوه.». ورده بعد مراجعة صفحات 3-1 الـ36 بعينه: «إجابة الأسئلة العشرة: أيوه.».

حالة (L2-3): دُمج بطلب الدمج #96 في `eccf22425b7940b77818178480055e564c91680d`، وأبواه `810e8a5` و`d5ec384`، والتزامه الوحيد `d5ec38483faf620c296ff5400712e3a0206459fb` (42 ملفًا: 38 `A` و4 `M`، ومنها `index.html` و`sitemap.xml`). وفحوص الطلب: Gate A success، وBrowser baseline success (pull_request). وBrowser baseline لصقه المالك (run 41346386779): `49 refs, expected 49` و`BASELINE: PASS`، ونوع الحدث لا يظهر في الملصوق. وCI على `eccf224` success، Confirmed بأمر `parmaga-ci` (run 41346487129، Verify lessons، Event push). والتحقق بعد الدمج: شجرة الدمج تساوي شجرة الرأس، و`changed_vs_base=42 A=38 M=4`، و`core_changed=0`، والبصمات الإحدى عشرة مطابقة، والدفتر 2991 سطرًا وبصمته `7ec33b31ee38bc8e`، وPASS، و302 OK، وإعادة `all --in-place` للسبعة `t_repo=0`، والفرع حُذف محليًّا ومن الريموت، و`stale_refs=0`. وراجع المالك صفحات 2-3 الـ34 بعينه: «إجابة الأسئلة العشرة: أيوه.».

العهدة: `f2bf4a32726d47a31c8b4540061b5904f0ff9b73` بتاريخ 2026-11-02، فوق `8629cd7f2cb108b926b15850315948d35ea77064`، بالتزام محلي واحد غير مدفوع فيه 36 ملفًا `A` (page-001 … page-036) مجموعها 610693 بايت، وشجرة المجلد `54caa31e348b3481a692b69a3c36459eea120ddb`، والبصمة المجمعة `ec42450ec3286f7e`، وblob كل أصل يطابق ملفه. والرسالة 7 أسطر من رسالة `8629cd7` بثلاثة استبدالات، طابقت النص الموافَق عليه وطابقت بـ`cmp` بعد الالتزام، وعنوانها `feat(custody): admit chapter-03/lesson-01 assets, 36 SVG pages, byte-identical to the delivered files`. وبعدها `unpushed=13` و`status_all=328`، والخارج 328 بالـmd5 نفسه `c57f0520758ac260`، و`origin/main` باقٍ عند `6bd7b72`.

التنفيذ: نشر أول، و3-1 أول درس في `chapter-03`، فتغيّر `chapter` في الـconfig عن القالب إلى `chapter-03`، وأُنشئ مجلدا الأصول والـconfig بـ`mkdir -p`، وأنشأت الأداة مجلدات الـManifest والصفحة والسياق بنفسها (`os.makedirs`). والتجربة الجافة في `/tmp/r31dry` بـ`build.py` (بصمته `e8a32553f3dfb1b9`، 200 سطر) المبني من `/tmp/r23dry/build.py` (`ce522ef8c8746b7a`) على config 2-3 (20 مفتاحًا، و13 ملاحظة، و7 أقسام)، بالمعايرة على سبعة configs: `calib` 49/49 و45/45 و42/42 و50/50 و48/48 و41/41 و34/34، و`calib_format 7 / 7 calib_en 7 / 7`، و`calib_pages` لـ1-3 و1-4 و2-1 و2-2 و2-3، وحارس البقايا `bad_nums [] unknown_nums [] bad_str []`، والأعداد بالدالة `ar` (عنصر نص واحد في صفحة واحدة، و12 صفحة، و23 صفحة). والقياس: 36 صفحة، و610693 بايت، و420 بندًا من 420 عنصر نص، وعنصر نص واحد عند `y = 1194` في page-006، ولا `<` ولا `>` ولا `&` ولا `%`، وعلامة U+200F في بندين (page-003 وpage-023). وعنوان الرئيسة «البنية العامة لتطبيقات الوب» وهو في page-001 «البنية العامة لتطبيقات الويب»، فطابق `displayTitleAr` سطر الرئيسة وفق README، و`displayTitleEn` «The Overall Structure of Web Applications». والتجربة بالأصفار وتاريخ 2026-11-02، فجاء تاريخ العهدة كما هو، وطابقت ملفات الفرع ملفات التجربة `match 43 of 43`، و`raw_diff` الـconfig والـManifest وحدهما، والبصمة فيهما مرة واحدة. وتغيّر في الرئيسة السطر 140 وحده من `<p>3-1 — البنية العامة لتطبيقات الوب</p>` إلى `<a class="action-link" href="/courses/programming-ai-baccalaureate-2/term-1/chapter-03/lesson-01/">3-1 — البنية العامة لتطبيقات الوب</a>`، وأُضيف إلى `sitemap.xml` بعد مدخل 2-3 المدخل `<url><loc>https://parmaga.com/courses/programming-ai-baccalaureate-2/term-1/chapter-03/lesson-01/</loc></url>`، فصار 9 مداخل.

التعثرات: لم يتوقف أي حارس. وتوقع واحد خاطئ في التجربة الجافة: توقعت `wrote_true=2` فجاء 6، لأن السطر يعدّ كل ما كتبته `all` (الـManifest القانوني، والنسخة في `/tmp`، والصفحة، والسياق، والرئيسة، و`sitemap`). والأداة صحيحة، فحُرس في أمر الكتابة سطرا `patched (wrote=True)` وحدهما.

README في الخطوة 4: تغيّر السطر 196 وحده، وبقي 264 سطرًا بـCRLF، و`readme_delta` 24 بايتًا، بثلاثة أزواج وافق عليها المالك، كل FIND فيها مرة واحدة في السطر وفي الملف: «، والنشر الأول للدرس 2-3.» ← «، والنشر الأول للدرسين 2-3 و3-1.»، و«والنشر الأول للدرس 2-3 فبقاعدة» ← «والنشر الأول للدرسين 2-3 و3-1 فبقاعدة»، و«وهذه القاعدة تعيد الدروس السبعة الأولى.» ← «وهذه القاعدة تعيد الدروس الثمانية الأولى.». والدليل `calib_en 7 / 7` مع `displayTitleEn` لـ3-1 بالقاعدة نفسها، وبصمة README الجديدة في فقرة البصمات.

الأدلة (Confirmed locally): على الفرع قبل الالتزام: `verify_lesson` PASS لثمانية (0 errors)، و`Ran 302 tests` ثم `OK`، و`core_changed=0`، و`inv_vs_manifest=same`، وإعادة `all --in-place` للثمانية `exit_fail=0 pass=8 already_patched_lines=16 t_repo=0`، و`zeros_all 0`، و`same_file_set 1`، والترحيل 40 `A` و3 `M` و`diff_check=0` بـ`cr-at-eol`. وفي التجربة: `ctx_bytes` 6004 بهامش 1996، و`html_refs 36 html_ids 36 declared 36`، و`pivot_in_html 0 pivot_in_ctx 1 pivot_in_manifest 1`، و`desc_in_ctx 36 / 36`، و`items_in_html_text 420 / 420`، و`raw_amp_html 0`، و`rlm_in_html 2`. وراجع المالك صفحات 3-1 الـ36 بعينه على `http://localhost:8000` (page-006 للمنطقة السفلى، وpage-003 وpage-023 لعلامة الاتجاه، وسطر 3-1 في الرئيسة) ورد: «إجابة الأسئلة العشرة: أيوه.».

بصمات sha256 (Confirmed locally): `README.md` `4ab64016b29d3e450717c104c3a2bfea870c0d513af8c5ae7c4d70021fb49229`، وconfig 3-1 `b8d68c872188866e09e2d2cfb46c55be451e174d297169ceee3b27e3db9b8bbb`، وManifest 3-1 `73080ec08aed84e91156d1844342bac1b269bbbe17fb9160e8fc44dd85480b44`، وصفحة 3-1 `387a783051d68ed90691689f45029da2531753024f35903bb119a328deaf7ac5`، وسياق 3-1 `8c0e80671758506414f357310fcf028fdf98f3a29990aa36177e1e4fdae2d687`، و`tools/browser_baseline.py` `8a8ed0c98628906394cbfd634940edf5290d2861b6db88720840487a64858bd5`، والعارض `assets/js/lesson-viewer.js` `880510aca9a1cb12c7d468a5cf23462627e7ea822d796e79d851ba819e026278`، و`tests/test_install_promotion_contract.py` `4e33cc1ee2d94d4cd26466039a5cfb57fb98941ec1aad845c06264bb9d2c4de1`، و`tests/test_lesson_board_contract.py` `cecabb16c38fcb206f1a93f25741d77a658b8cce237068c38ce2372195d8b5c0`. وتغيرت: `index.html` `3724678fba248eb355d9ee17aacddb2c0bc478487f9c1ce3a39d787e4167949b` و`sitemap.xml` `8cc2fd226db39f50f74615d62e8a483a276bbd20532d52822534b73d104c2a83`. ولم تتغير (أول 16 حرفًا): `publish_lesson.py` `e7dcc640702a2b75`، و`verify_lesson.py` `97d41de398a0f52f`، و`test_publish_lesson.py` `beccecb92fe9d442`، و`test_lesson_ui_contract.py` `cebb9d2a63b0e846`، وADR-0024 `b7d17f95803b8e4c`.

Unknown قائم: لا اختبار آلي يرى الحركة، فبوابة عين المالك شرط في كل درس. و marker يُحذف (9 عناصر). و filter يُحذف من 3 عناصر قيست في 1-3 القديم ولم يُعَد قياسها على أصوله الجديدة. وهامش سياق 2-2 745 بايتًا، وهامش سياق 1-3 87 بايتًا، وهامش سياق 1-4 1227 بايتًا، وهامش سياق 2-1 943 بايتًا، وهامش سياق 2-3 1852 بايتًا، وهامش سياق 3-1 1996 بايتًا. وتبسيط بناء الـconfig يمس ADR-0024. ووصف page-042 في 1-1 ضعيف. وأوصاف «تابع: » في 1-3 تتكرر نصًّا في صفحات متتالية، أكثرها «تابع: متى نحذر؟» في 7 صفحات، وفي 1-4 «تابع: قاموس المصطلحات» في 28 صفحة متتالية (page-008 … page-035)، وفي 2-1 «تابع: كيف يتفق غريبان على سر؟» في 6 صفحات متتالية (page-015 … page-020)، وفي 2-2 «تابع: من سور القلعة إلى انعدام الثقة» في 5 صفحات متتالية (page-027 … page-031)، وفي 2-3 «تابع: الخطر: ماذا نعالج أولًا؟» في 7 صفحات متتالية (page-022 … page-028)، والنص الكامل في HTML. والشرط الميت `if (activeSaved)` باقٍ في `applyReduced` وقد يجمّد الصفحة إن تغيّر إعداد تقليل الحركة أثناء الكتابة، وفي `returnToFull` و`onReplay` و`startAnimation` بلا أثر مرصود. وBrowser baseline يقيس 1-1 وحده. ولا Structured Data في صفحات الدروس. و`pivotQuestionAr` لا يظهر في HTML أي درس بل في السياق والـManifest وحدهما، وهذا يمس SEO، وإصلاحه يمس الأداة ويحتاج «أيوه» صريحة. والخطوط قد تغيب على أندرويد. والسجلان التاريخيان في ADR-0005 وADR-0024. وبصمات README المسجلة في (R-L1-2) و(R-L1-3) و(R-L1-4) و(R-L2-1) و(R-L2-2) و(L2-3) لم تعد صالحة لأن السطر 196 تغيّر. وبقية (L2-2). وأصول بقية دروس الترم الأول غير متتبعة (328 ملفًا في 3-2 حتى 4-4). والتزامات parmaga-content الثلاثة عشر غير مدفوعة. وفي page-013 من 2-2 علامة اتجاه U+200F في أول البند «VPN: تقنية تبني نفقًا…»، بقيت كما وصلت بقرار المالك. وفي 2-3 ثلاثة بنود فيها العلامة & (page-004 وpage-006 وpage-016)، بقيت كما وصلت بموافقة المالك وتُهرَّب في HTML. وفي 3-1 علامة اتجاه U+200F في أول بندين: «YouTube وGmail…» في page-003، و«SQL: لغة…» في page-023، بقيتا كما وصلتا بقرار المالك. وصوت الكلام في المختبر غير مطلوب.

إذن المالك القائم: إذن كامل بالكتابة والالتزام والدفع على فرع متى اكتمل الدليل. ويبقى خارجه: فتح طلب الدمج ودمجه، وتوسيع النطاق بلا موافقة صريحة، وأي تحرير تحت حدّ الأرشيف إلا إلحاق العقد المنسوخ بذيله حرفيًّا، و`git branch -D`، و`--force`، وتعديل `tools/verify_lesson.py`.

الفرع: `publish/chapter-03-lesson-01` من `eccf224`، بالتزام واحد فيه 44 ملفًا: 40 `A` هي الأصول الـ36 والـconfig والـManifest والصفحة والسياق، و4 `M` هي README و`index.html` و`sitemap.xml` وهذا الدفتر. وعنوانه `publish(chapter-03/lesson-01): 36 SVG assets, manifest, context, lesson HTML, homepage link and sitemap entry; record contract (L3-1)`. ويفتح المالك الطلب ويدمجه بـ«Create a merge commit»، ورقم الطلب يُقرأ من عنوان التزام الدمج.

الخطوة التالية الواحدة: بعد دمج هذا الطلب والتحقق منه، نشر الدرس 3-2 «طرق الاتصال في تطبيقات الوب» أول مرة بأصوله غير المتتبعة في `parmaga-content` (40 عند آخر قياس، ويُعاد قياسها)، ثم بقية دروس الترم الأول بالتتابع حتى آخر درس في الوحدة الرابعة، بطلب المالك، إلا أن يكتب المالك غير ذلك. وهو نشر أول (عقد L3-2) في الفصل نفسه، ويغيّر الرئيسة و`sitemap`، فلا يُفترض فيه `already-patched`.

شروط التوقف: HEAD لا ينحدر من دمج هذا الطلب، أو بصمة تخالف ما سبق، أو فشل يخالف 302 OK، أو wrote=True داخل المستودع، أو تغيُّر `git status` بإعادة `all`، أو `.py` جديد تحت `tools/`، أو خلط إصلاح العارض بنشر درس أو بإصلاح آخر، أو تعديل أصل SVG أو `parmaga-content`، أو تعديل العارض بلا عرض الفرق و«أيوه»، أو baseline على الطلب يخالف «49 refs, expected 49»، أو كتابة تحت حدّ الأرشيف غير إلحاق العقد.

### عقد التسليم النشط — 2026-11-02 (L3-2) — نشر الدرس 3-2 «طرق الاتصال في تطبيقات الوب» أول مرة بأصوله الـ40

كلمة المالك الحاكمة: «المشروع هو منصة لتعليم البرمجة فلا يصح أن يكون لدينا شيء يعيبنا أو يأخذ علينا من طرف خارجي وكلهم سيكونوا داخل هذا المجال»، و«نشر الدروس بالتوالي والتتابع … بطرق بسيطة ينفع تتكرر بلا أي أخطاء فيما بعد»، و«لك الإذن والاعتماد الكامل منى … طالما كان لديك أدلة تجعلك متأكد بنسبة 100%»، و«ما يعيبنا أيضًا … طريقة استخدامنا لنماذج الذكاء الاصطناعي بشكل مستقل».

كلام المالك نصًّا: مهمته (2026-11-02): «محتاج الخطوة التالية تكون نشر الدرس الثاني فى الوحدة الثالثة بنفس الطريقة التى اتبعناها». وخطته: «أنا ناوي أعيد نشر الدرس التانى فى الوحدة التانية فى الخطوة التالية مباشرة ثم الدروس بالتتابع إلى أن نصل إلى اخر درس ف الوحدة الرابعة والترم الأول عموما»، ونُفّذ منها 2-2 و2-3 و3-1 و3-2. والسؤال الرئيسي بسطريه: «كيف يتواصل العميل والخادم لتشغيل تطبيق الويب، وما القواعد والرسائل التي يستخدمانها؟» دخل `pivotQuestionAr` بعد حذف التسمية وعلامات الغامق، و«How do the client and server communicate to make a web application work, and what rules and messages do they use?» مسجَّل هنا وحده. ورده على الأسئلة العشرة الأولى (جدول الأوصاف لـ40 صفحة، والسؤال، ورسالة العهدة، وأزواج README 196، و`statusAr`، والمنطقة السفلى بصيغة الجمع، والملاحظة 11، والملاحظة 12 والجمل الأخرى، وإبقاء العلامات الخفية كما وصلت، وصفحات المراجعة): «إجابة الأسئلة العشرة: أيوه». ورده على أسئلة الخطوط الثلاثة (الملاحظة 10، وجملة الخطوط في `constraintsAr`، وإدخال page-013 وpage-030 في المراجعة): «إجابة الأسئلة الثلاثة: أيوه.». ورده بعد مراجعة صفحات 3-2 الأربعين بعينه: «إجابة الأسئلة العشرة: أيوه.».

حالة (L3-1): دُمج بطلب الدمج #97 في `a9498ad6779e64b447a5b88c5d289dd09c66ed9a`، وأبواه `eccf224` و`6bc5b0b`، والتزامه الوحيد `6bc5b0bc1d5a27ed5d2fab5a56df301e4fa0e931` (44 ملفًا: 40 `A` و4 `M`، ومنها `index.html` و`sitemap.xml`). وفحوص الطلب: Gate A success، وBrowser baseline success (pull_request). وBrowser baseline لصقه المالك (run 41368568326): `49 refs, expected 49` و`BASELINE: PASS`، ونوع الحدث لا يظهر في الملصوق. وCI على `a9498ad` success، Confirmed بأمر `parmaga-ci` (run 41368691159، Verify lessons، Event push). والتحقق بعد الدمج: شجرة الدمج تساوي شجرة الرأس، و`changed_vs_base=44 A=40 M=4`، و`core_changed=0`، والبصمات الإحدى عشرة مطابقة، والدفتر 3021 سطرًا وبصمته `720d2840bb017341`، وPASS، و302 OK، وإعادة `all --in-place` للثمانية `t_repo=0`، والفرع حُذف محليًّا ومن الريموت، و`stale_refs=0`. وراجع المالك صفحات 3-1 الـ36 بعينه: «إجابة الأسئلة العشرة: أيوه.».

العهدة: `c42f8293653befd13f8275209e62c26b3d4c398e` بتاريخ 2026-11-02 فوق `f2bf4a3`، التزام محلي واحد فيه 40 ملفًا كلها `A` (721425 بايت)، وشجرة المجلد `8742b453d47007680285bebd1a9146f88fc18078`، والبصمة المجمعة `055637f26a367693`، وكل blob يطابق ملفه (`hash-object --no-filters`)، و`cmp` مع أصول التجربة صفر فرق. والرسالة 7 أسطر من رسالة `f2bf4a3` بثلاثة استبدالات، وعنوانها `feat(custody): admit chapter-03/lesson-02 assets, 40 SVG pages, byte-identical to the delivered files`، وطابقت النص الموافَق عليه، وطابقت المقروءة بـ`cat-file commit` (`msg_cmp=same`). وبعدها `unpushed=14`، و`origin/main` باقٍ عند `6bd7b72`، و`status_all=288`، والخارج 288 كلها `??` بـmd5 `e4aa7454713cc4a3` لم يتغير. ولا دفع.

التنفيذ: نشر أول، و3-2 في الفصل نفسه (`chapter-03`) فلم يتغير المفتاح `chapter` وتغيّر `lesson` وحده، و`mkdir -p` لمجلد أصول 3-2 وحده. بُني الـconfig بـ`build.py` (211 سطرًا، بصمته `13e5e990b5e018fd`، محفوظ في `~/parmaga-ref/r32_build.py`) من `r31_build.py` (`e8a32553f3dfb1b9`) على قالب config 3-1، بعد معايرة على ثمانية configs: D7 أعاد بنود الدروس الثمانية كاملة، و`calib_format 8 / 8`، و`calib_en 8 / 8` و9 / 9 مع 3-2، و`build_pages` و`struct` لستة دروس، و`fonts` ستة. والقياس: 40 صفحة متصلة، والمجموع 721425 بايت، والمتوسط 18035، وأصغر ملف 13256 في page-017، وأكبر ملف 40625 في page-001، و434 بندًا من 434 عنصر نص، و14 عنوانًا رئيسيًّا و25 صفحة «تابع» وأطول سلسلة 3 (page-017 … page-019)، وأطول وصف 49 حرفًا، و9 عناصر نص عند y = 1188 أو دونه في 3 صفحات (page-010 بثلاثة، وpage-011 بأربعة أدناها 1242، وpage-016 باثنين)، وصفر بند فيه < أو > أو & أو علامة النسبة، وصفر ذيل، و27 بندًا فيها U+200F أو U+200E. والخطوط ستة في كل صفحة إلا page-013 وpage-030 فعشرة، بزيادة Consolas وCourier New وMenlo وmonospace في سمة نص واحد في كل منهما (مثال URL ومثال JSON). وdisplayTitleAr من سطر الرئيسة «طرق الاتصال في تطبيقات الوب»، وهو في page-001 «طرق اتصال تطبيقات الويب»، وdisplayTitleEn «Web Application Communication Methods». والتجربة الجافة في `/tmp/r32dry` بالأصفار وتاريخ 2026-11-02: 47 ملفًا (44 `A` و3 `M`)، و`ctx_bytes 7021`، و`originals_untouched=1`. ثم أمر الكتابة: الأصول من العهدة بـ`cat-file blob`، والبناء بالأصفار طابق التجربة بايتًا ببايت، وبالبصمة الحقيقية طابقها بعد استبدالها، وهي مرة في الـconfig ومرة في الـManifest، و`match 47 of 47`، و`raw_diff` الـconfig والـManifest وحدهما. وغيّرت الأداة السطر 141 في الرئيسة من `<p>3-2 — طرق الاتصال في تطبيقات الوب</p>` إلى `<a class="action-link" href="/courses/programming-ai-baccalaureate-2/term-1/chapter-03/lesson-02/">3-2 — طرق الاتصال في تطبيقات الوب</a>`، وأضافت إلى `sitemap.xml` قبل `</urlset>` المدخل `<url><loc>https://parmaga.com/courses/programming-ai-baccalaureate-2/term-1/chapter-03/lesson-02/</loc></url>`، فصارت مداخله 10.

التعثرات: توقف واحد: أوقف حارس الخطوط البناء الأول في التجربة الجافة (`FAIL fonts differ from note 10`)، لأن page-013 وpage-030 تزيدان خطوط الشيفرة، ولم يُكتب شيء قبل التوقف. فقيست بأمر قراءة، ووافق المالك على الملاحظة 10 وجملة الخطوط في `constraintsAr`. والتوقعات الخاطئة: توقع التسليم رموزًا (< أو > أو &) في 3-2 فجاء صفرًا، وبقيت الملاحظة 12. وتوقع صيغة المفرد في المنطقة السفلى كما في 3-1، فجاءت 9 عناصر في 3 صفحات. وافترض حارس 3-1 للعلامات الخفية أن كل بند يبدأ بـU+200F، وفي 3-2 بندان لا يبدآن بها (page-016 وpage-039)، فحُرست بقائمتها المقيسة. وملف المرجع لم يكن في `~/parmaga-ref` بل في `/tmp/r31dry/build.py`، فحُفظ هناك ببصمته `e8a32553f3dfb1b9` قبل حذف `/tmp/r31*`. والخطأ في التوقعات لا في الحراس.

README في الخطوة 4: تغيّر السطر 196 وحده بثلاثة أزواج موافَق عليها: FIND «، والنشر الأول للدرسين 2-3 و3-1.» REPLACE «، والنشر الأول للدروس 2-3 و3-1 و3-2.»، وFIND «والنشر الأول للدرسين 2-3 و3-1 فبقاعدة» REPLACE «والنشر الأول للدروس 2-3 و3-1 و3-2 فبقاعدة»، وFIND «وهذه القاعدة تعيد الدروس الثمانية الأولى.» REPLACE «وهذه القاعدة تعيد الدروس التسعة الأولى.». والدليل: كل FIND مرة واحدة في السطر وفي الملف، والسطر 196 وحده تغيّر (`numstat 1 1`)، و264 سطرًا CRLF، و`readme_delta 4`، و`calib_en 9 / 9`.

الأدلة (Confirmed locally): على الفرع قبل الالتزام: `verify_lesson` PASS لتسعة (`All checks passed for 9`)، و`Ran 302 tests` ثم `OK`، و`core_changed=0`، و`inv_vs_manifest=same`، و`patched_lines=2`، وإعادة `all --in-place` للتسعة `exit_fail=0 pass=9 already_patched_lines=18 t_repo=0`، و`numstat` README 1 1 و`index.html` 1 1 و`sitemap.xml` 3 0، والمرحَّل 44 `A` و3 `M` و`diff_check=0`. وفي HTML: 40 مرجع صورة و40 معرّف صفحة، و`items_in_html_text 434 / 434` بالمحلل، و`raw_amp_html 0`، و`pivot_in_html 0 pivot_in_ctx 1 pivot_in_manifest 1`، و`desc_in_ctx 40 / 40`. والسياق 7021 بايتًا بهامش 979. وراجع المالك صفحات 3-2 الأربعين بعينه محليًّا: «إجابة الأسئلة العشرة: أيوه.».

بصمات sha256 (Confirmed locally): `README.md` `f2924c56f350b6e5701b6b90f4150a5c0530f9d00b3786c79b7d95a89b0aa3f6`، وconfig 3-2 `7efbe9a4dbff5fa34c0427ca5a0e6ff1b7138c966f790fe521be9fa93f3993ad`، وManifest 3-2 `be17fda2298b945f255245cee5f15c76956d11808870749d15215cd4f173c166`، وصفحة 3-2 `b4bf80f628ee064eb7125a9d750de0df6f225a0861577c96b2a0b288fe0f44da`، وسياق 3-2 `94d4d13506b41572d893d8468503211f5d0fa54c827bc4f58c74208bec3d5c2b`، و`tools/browser_baseline.py` `8a8ed0c98628906394cbfd634940edf5290d2861b6db88720840487a64858bd5`، والعارض `assets/js/lesson-viewer.js` `880510aca9a1cb12c7d468a5cf23462627e7ea822d796e79d851ba819e026278`، و`tests/test_install_promotion_contract.py` `4e33cc1ee2d94d4cd26466039a5cfb57fb98941ec1aad845c06264bb9d2c4de1`، و`tests/test_lesson_board_contract.py` `cecabb16c38fcb206f1a93f25741d77a658b8cce237068c38ce2372195d8b5c0`، و`index.html` `06b7d0947d8165a8968e96f8301cafa6593733b3a8c339ce6f42716aee3cf3c0`، و`sitemap.xml` `f0f61781a9d2212e9aab3265e2eb388ea0342bfaeae34ed25fd6ad6fed74f914`. وتغيرت: `index.html` و`sitemap.xml` وREADME (السطر 196)، والملفات الخمسة لـ3-2 جديدة. ولم تتغير (أول 16 حرفًا): `publish_lesson.py` `e7dcc640702a2b75`، و`verify_lesson.py` `97d41de398a0f52f`، و`test_publish_lesson.py` `beccecb92fe9d442`، و`test_lesson_ui_contract.py` `cebb9d2a63b0e846`، وADR-0024 `b7d17f95803b8e4c`، والأربعة الثابتة أعلاه كما سُجّلت في (L3-1).

Unknown قائم: لا اختبار آلي يرى الحركة، فبوابة عين المالك شرط في كل درس. و marker يُحذف (9 عناصر). و filter يُحذف من 3 عناصر قيست في 1-3 القديم ولم يُعَد قياسها على أصوله الجديدة. وهامش سياق 2-2 745 بايتًا، وهامش سياق 1-3 87 بايتًا، وهامش سياق 1-4 1227 بايتًا، وهامش سياق 2-1 943 بايتًا، وهامش سياق 2-3 1852 بايتًا، وهامش سياق 3-1 1996 بايتًا، وهامش سياق 3-2 979 بايتًا. وتبسيط بناء الـconfig يمس ADR-0024. ووصف page-042 في 1-1 ضعيف. وأوصاف «تابع: » في 1-3 تتكرر نصًّا في صفحات متتالية، أكثرها «تابع: متى نحذر؟» في 7 صفحات، وفي 1-4 «تابع: قاموس المصطلحات» في 28 صفحة متتالية (page-008 … page-035)، وفي 2-1 «تابع: كيف يتفق غريبان على سر؟» في 6 صفحات متتالية (page-015 … page-020)، وفي 2-2 «تابع: من سور القلعة إلى انعدام الثقة» في 5 صفحات متتالية (page-027 … page-031)، وفي 2-3 «تابع: الخطر: ماذا نعالج أولًا؟» في 7 صفحات متتالية (page-022 … page-028)، والنص الكامل في HTML. والشرط الميت `if (activeSaved)` باقٍ في `applyReduced` وقد يجمّد الصفحة إن تغيّر إعداد تقليل الحركة أثناء الكتابة، وفي `returnToFull` و`onReplay` و`startAnimation` بلا أثر مرصود. وBrowser baseline يقيس 1-1 وحده. ولا Structured Data في صفحات الدروس. و`pivotQuestionAr` لا يظهر في HTML أي درس بل في السياق والـManifest وحدهما، وهذا يمس SEO، وإصلاحه يمس الأداة ويحتاج «أيوه» صريحة. والخطوط قد تغيب على أندرويد. والسجلان التاريخيان في ADR-0005 وADR-0024. وبصمات README المسجلة في (R-L1-2) و(R-L1-3) و(R-L1-4) و(R-L2-1) و(R-L2-2) و(L2-3) و(L3-1) لم تعد صالحة لأن السطر 196 تغيّر. وبقية (L2-2). وأصول بقية دروس الترم الأول غير متتبعة (288 ملفًا في 3-3 حتى 4-4). والتزامات parmaga-content الأربعة عشر غير مدفوعة. وفي page-013 من 2-2 علامة اتجاه U+200F في أول البند «VPN: تقنية تبني نفقًا…»، بقيت كما وصلت بقرار المالك. وفي 2-3 ثلاثة بنود فيها العلامة & (page-004 وpage-006 وpage-016)، بقيت كما وصلت بموافقة المالك وتُهرَّب في HTML. وفي 3-1 علامة اتجاه U+200F في أول بندين: «YouTube وGmail…» في page-003، و«SQL: لغة…» في page-023، بقيتا كما وصلتا بقرار المالك. وفي 3-2 علامات اتجاه U+200F وU+200E في 27 بندًا في 16 صفحة (page-015 … page-040)، بقيت كما وصلت بقرار المالك. وفي 3-2 تزيد page-013 وpage-030 خطوط الشيفرة Consolas وCourier New وMenlo وmonospace (مثال URL ومثال JSON)، وسُجّل ذلك في الملاحظة 10 و`constraintsAr` بموافقة المالك، ولا يُعالَج بتعديل الأصول. وصوت الكلام في المختبر غير مطلوب.

إذن المالك القائم: إذن كامل بالكتابة والالتزام والدفع على فرع متى اكتمل الدليل. ويبقى خارجه: فتح طلب الدمج ودمجه، وتوسيع النطاق بلا موافقة صريحة، وأي تحرير تحت حدّ الأرشيف إلا إلحاق العقد المنسوخ بذيله حرفيًّا، و`git branch -D`، و`--force`، وتعديل `tools/verify_lesson.py`.

الفرع: `publish/chapter-03-lesson-02` من `a9498ad`، بالتزام واحد فيه 48 ملفًا: 44 `A` هي الأصول الـ40 والـconfig والـManifest والصفحة والسياق، و4 `M` هي README و`index.html` و`sitemap.xml` وهذا الدفتر. وعنوانه `publish(chapter-03/lesson-02): 40 SVG assets, manifest, context, lesson HTML, homepage link and sitemap entry; record contract (L3-2)`. ويفتح المالك الطلب ويدمجه بـ«Create a merge commit»، ورقم الطلب يُقرأ من عنوان التزام الدمج.

الخطوة التالية الواحدة: بعد دمج هذا الطلب والتحقق منه، نشر الدرس 3-3 «أساسيات تكنولوجيا الواجهة الأمامية» أول مرة بأصوله غير المتتبعة في `parmaga-content` (39 عند آخر قياس، ويُعاد قياسها)، ثم بقية دروس الترم الأول بالتتابع حتى آخر درس في الوحدة الرابعة، بطلب المالك، إلا أن يكتب المالك غير ذلك. وهو نشر أول (عقد L3-3) في الفصل نفسه، ويغيّر الرئيسة و`sitemap`، فلا يُفترض فيه `already-patched`.

شروط التوقف: HEAD لا ينحدر من دمج هذا الطلب، أو بصمة تخالف ما سبق، أو فشل يخالف 302 OK، أو wrote=True داخل المستودع، أو تغيُّر `git status` بإعادة `all`، أو `.py` جديد تحت `tools/`، أو خلط إصلاح العارض بنشر درس أو بإصلاح آخر، أو تعديل أصل SVG أو `parmaga-content`، أو تعديل العارض بلا عرض الفرق و«أيوه»، أو baseline على الطلب يخالف «49 refs, expected 49»، أو كتابة تحت حدّ الأرشيف غير إلحاق العقد.

### عقد التسليم النشط — 2026-11-02 (L3-3) — نشر الدرس 3-3 «أساسيات تكنولوجيا الواجهة الأمامية» أول مرة بأصوله الـ39

كلمة المالك الحاكمة: «المشروع هو منصة لتعليم البرمجة فلا يصح أن يكون لدينا شيء يعيبنا أو يأخذ علينا من طرف خارجي وكلهم سيكونوا داخل هذا المجال»، و«نشر الدروس بالتوالي والتتابع … بطرق بسيطة ينفع تتكرر بلا أي أخطاء فيما بعد»، و«لك الإذن والاعتماد الكامل منى … طالما كان لديك أدلة تجعلك متأكد بنسبة 100%»، و«ما يعيبنا أيضًا … طريقة استخدامنا لنماذج الذكاء الاصطناعي بشكل مستقل».

كلام المالك نصًّا: مهمته (2026-11-02): «محتاج الخطوة التالية تكون نشر الدرس الثالث فى الوحدة الثالثة بنفس الطريقة التى اتبعناها». وخطته: «أنا ناوي أعيد نشر الدرس التانى فى الوحدة التانية فى الخطوة التالية مباشرة ثم الدروس بالتتابع إلى أن نصل إلى اخر درس ف الوحدة الرابعة والترم الأول عموما»، ونُفّذ منها 2-2 و2-3 و3-1 و3-2 و3-3. والسؤال الرئيسي بسطريه: «كيف تعمل HTML وCSS وJavaScript معًا لبناء صفحة ويب، وما الذي يجعل الواجهة الأمامية الحديثة ذات معنى وقابلة للتكيف وفعّالة في البناء؟» دخل `pivotQuestionAr` بعد حذف التسمية وعلامات الغامق، و«How do HTML, CSS, and JavaScript work together to build a web page, and what makes a modern frontend meaningful, adaptable, and efficient to build?» مسجَّل هنا وحده. ورده على الأسئلة الاثني عشر الأولى (جدول الأوصاف لـ39 صفحة، والسؤال، ورسالة العهدة، وأزواج README 196، والجمل الرقمية و`statusAr`، والمنطقة السفلى بصيغة الجمع، وخطوط الشيفرة في الملاحظة 10 و`constraintsAr`، والملاحظة 11، والملاحظة 12 للرموز، و`structureSummaryAr` و`pagesNarrativeAr`، وإبقاء العلامات الخفية كما وصلت، وصفحات المراجعة): «إجابة الأسئلة الاثني عشر: أيوه.». ورده بعد مراجعة صفحات 3-3 التسع والثلاثين بعينه: «إجابة الأسئلة العشرة: أيوه.».

حالة (L3-2): دُمج بطلب الدمج #98 في `32dad7addd7c35c659ab1a0248ee7a6fe3cf542f`، وأبواه `a9498ad` و`a32d96a`، والتزامه الوحيد `a32d96aee110ecaa751140e26d068099cbc812c1` (48 ملفًا: 44 `A` و4 `M`، ومنها `index.html` و`sitemap.xml`). وفحوص الطلب: Gate A success، وBrowser baseline success (pull_request). وBrowser baseline لصقه المالك (run 41376244761): `49 refs, expected 49` و`BASELINE: PASS`، ونوع الحدث لا يظهر في الملصوق. وCI على `32dad7a` success، Confirmed بأمر `parmaga-ci` (run 41376346567، Verify lessons، Event push). والتحقق بعد الدمج: شجرة الدمج تساوي شجرة الرأس، و`changed_vs_base=48 A=44 M=4`، و`core_changed=0`، والبصمات الإحدى عشرة مطابقة، والدفتر 3051 سطرًا وبصمته `d697131c6bb35aa7`، وPASS، و302 OK، وإعادة `all --in-place` للتسعة `t_repo=0`، والفرع حُذف محليًّا ومن الريموت، و`stale_refs=0`. وراجع المالك صفحات 3-2 الأربعين بعينه: «إجابة الأسئلة العشرة: أيوه.».

العهدة: `9ad7437c7d5d175beac78f147c2949b0a3ede5bb` بتاريخ 2026-11-02 فوق `c42f829`، التزام محلي واحد فيه 39 ملفًا كلها `A` (647957 بايت)، وشجرة المجلد `9b527fc6652bdf117b13a7afea081088acf4c2cb`، والبصمة المجمعة `6bc9f7a364fd26eb`، وكل blob يطابق ملفه (`hash-object --no-filters`)، و`cmp` مع أصول التجربة صفر فرق. والرسالة 7 أسطر من رسالة `c42f829` بثلاثة استبدالات، وعنوانها `feat(custody): admit chapter-03/lesson-03 assets, 39 SVG pages, byte-identical to the delivered files`، وطابقت النص الموافَق عليه، وطابقت المقروءة بـ`cat-file commit` (`msg_cmp=same`). وبعدها `unpushed=15`، و`origin/main` باقٍ عند `6bd7b72`، و`status_all=249`، والخارج 249 كلها `??` بـmd5 `480efd04deb0f56b` لم يتغير. ولا دفع.

التنفيذ: نشر أول، و3-3 في الفصل نفسه (`chapter-03`) فلم يتغير المفتاح `chapter` وتغيّر `lesson` وحده، و`mkdir -p` لمجلد أصول 3-3 وحده. بُني الـconfig بـ`build.py` (220 سطرًا، بصمته `1ef4b1715a54a377`، محفوظ في `~/parmaga-ref/r33_build.py`)، كُتب كاملًا على أقسام `r32_build.py` (`13e5e990b5e018fd`) وبدواله المعايَرة حرفيًّا، على قالب config 3-2، بعد معايرة على تسعة configs: D7 أعاد بنود الدروس التسعة كاملة، و`calib_format 9 / 9`، و`calib_en 9 / 9` و10 / 10 مع 3-3، و`build_pages` و`struct` لسبعة دروس، و`fonts` ستة إلا 3-2 فعشرة. والقياس: 39 صفحة متصلة، والمجموع 647957 بايت، والمتوسط 16614، وأصغر ملف 10335 في page-038، وأكبر ملف 28892 في page-016، و412 بندًا من 412 عنصر نص، و9 عناوين رئيسية و29 صفحة «تابع» وأطول سلسلة 8 (page-007 … page-014)، وأطول وصف 49 حرفًا، و13 عنصر نص عند y = 1188 أو دونه في 3 صفحات (page-004 بأربعة أدناها 1234، وpage-008 بثلاثة، وpage-039 بستة)، و16 بندًا في 7 صفحات فيها < أو > (أمثلة شيفرة وأسماء وسوم)، وبندان فيهما & («PAUSE & THINK» في page-003 وpage-009)، وصفر علامة نسبة، وصفر ذيل، و29 بندًا في 14 صفحة فيها U+200F وحدها. والخطوط ستة في كل صفحة إلا page-010 وpage-011 وpage-017 وpage-018 وpage-023 فعشرة، بزيادة Consolas وCourier New وMenlo وmonospace في أمثلة الشيفرة. وdisplayTitleAr من سطر الرئيسة «أساسيات تكنولوجيا الواجهة الأمامية»، وهو في page-001 «أساسيات تقنية الواجهة الأمامية»، وdisplayTitleEn «Fundamentals of Frontend Technology». والتجربة الجافة في `/tmp/r33dry` بالأصفار وتاريخ 2026-11-02: 46 ملفًا (43 `A` و3 `M`)، و`ctx_bytes 7366`، و`originals_untouched=1`. ثم أمر الكتابة: الأصول من العهدة بـ`cat-file blob`، والبناء بالأصفار طابق التجربة بايتًا ببايت، وبالبصمة الحقيقية طابقها بعد استبدالها، وهي مرة في الـconfig ومرة في الـManifest، و`match 46 of 46`، و`raw_diff` الـconfig والـManifest وحدهما. وغيّرت الأداة السطر 142 في الرئيسة من `<p>3-3 — أساسيات تكنولوجيا الواجهة الأمامية</p>` إلى `<a class="action-link" href="/courses/programming-ai-baccalaureate-2/term-1/chapter-03/lesson-03/">3-3 — أساسيات تكنولوجيا الواجهة الأمامية</a>`، وأضافت إلى `sitemap.xml` قبل `</urlset>` المدخل `<url><loc>https://parmaga.com/courses/programming-ai-baccalaureate-2/term-1/chapter-03/lesson-03/</loc></url>`، فصارت مداخله 11.

التعثرات: توقف واحد: أوقف حارس البقايا البناء الأول في التجربة الجافة (`FAIL residue` مع `bad_str ['الواجهة الأمامية']`)، لأن هذا الاسم من بنية 3-1 يرد في عنوان 3-3 في الرئيسة وفي page-001 وفي سؤال المالك، والحارس يطابق جزء النص، ولم يُكتب شيء قبل التوقف. فبقي الحارس كما هو، وحُذفت قبل فحصه نصوص 3-3 المقيسة الأربعة (عنوان الرئيسة، وعنوان page-001، وdisplayTitleEn، والسؤال)، فطبع `residue_hit 'الواجهة الأمامية' from ['3-1'] in ['TA', 'P1T', 'PQ'] count_before 4 left_after_own 0` ثم `bad_str []`، ولم تتغير جملة موافَق عليها. وتعذّرت قراءة الأسطر 116 إلى 160 من `r32_build.py` في المخرج الملصوق، فكُتب `build.py` كاملًا بدواله المعايَرة حرفيًّا بدل تعديله بالاستبدال. وصحت توقعات التسليم للرموز وخطوط الشيفرة والمنطقة السفلى بصيغة الجمع، والعلامات الخفية كلها U+200F، وبند واحد لا يبدأ بها (page-036). والخلل كان في نطاق الحارس لا في الأصول ولا في الجمل.

README في الخطوة 4: تغيّر السطر 196 وحده بثلاثة أزواج موافَق عليها: FIND «، والنشر الأول للدروس 2-3 و3-1 و3-2.» REPLACE «، والنشر الأول للدروس 2-3 و3-1 و3-2 و3-3.»، وFIND «والنشر الأول للدروس 2-3 و3-1 و3-2 فبقاعدة» REPLACE «والنشر الأول للدروس 2-3 و3-1 و3-2 و3-3 فبقاعدة»، وFIND «وهذه القاعدة تعيد الدروس التسعة الأولى.» REPLACE «وهذه القاعدة تعيد الدروس العشرة الأولى.». والدليل: كل FIND مرة واحدة في السطر وفي الملف، والسطر 196 وحده تغيّر (`numstat 1 1`)، و264 سطرًا CRLF، و`readme_delta 12`، و`calib_en 9 / 9` و`title_en_rule 10 / 10`.

الأدلة (Confirmed locally): على الفرع قبل الالتزام: `verify_lesson` PASS لعشرة (`All checks passed for 10`)، و`Ran 302 tests` ثم `OK`، و`core_changed=0`، و`inv_vs_manifest=same`، و`patched_lines=2`، وإعادة `all --in-place` للعشرة `exit_fail=0 pass=10 already_patched_lines=20 t_repo=0`، و`numstat` README 1 1 و`index.html` 1 1 و`sitemap.xml` 3 0، والمرحَّل 43 `A` و3 `M` و`diff_check=0`. وفي HTML (صفحة الفرع تطابق صفحة التجربة بايتًا ببايت): 39 مرجع صورة و39 معرّف صفحة، و`items_in_html_text 412 / 412` بالمحلل، و`special_found 18 / 18`، و`raw_amp_html 0` (و`&lt;` 36 و`&gt;` 37 و`&amp;` 2)، و`pivot_in_html 0 pivot_in_ctx 1 pivot_in_manifest 1`، و`desc_in_ctx 39 / 39`. والسياق 7366 بايتًا بهامش 634. وراجع المالك صفحات 3-3 التسع والثلاثين بعينه محليًّا: «إجابة الأسئلة العشرة: أيوه.».

بصمات sha256 (Confirmed locally): `README.md` `6645b32debd95cb24676b38e7ac944de7d5b52215bf29100d9738299ab2d8a2c`، وconfig 3-3 `329cd894d92c0e5ccc9aeb2b715337b5b059e4f2708ea1e79bb677462b50ada6`، وManifest 3-3 `acd99e799f27b1e10fd52c8d946dc5b384b0ad3a6d87b74e3cf5d2fdbe26c0e4`، وصفحة 3-3 `28e8e1766b8da015ae602982fd5d8fd0e806b31047f669607ba231ad84491c42`، وسياق 3-3 `98f78bf6d9aef1f320ad71858a8934fce894e4119687966f5fbc14d3610a36ec`، و`tools/browser_baseline.py` `8a8ed0c98628906394cbfd634940edf5290d2861b6db88720840487a64858bd5`، والعارض `assets/js/lesson-viewer.js` `880510aca9a1cb12c7d468a5cf23462627e7ea822d796e79d851ba819e026278`، و`tests/test_install_promotion_contract.py` `4e33cc1ee2d94d4cd26466039a5cfb57fb98941ec1aad845c06264bb9d2c4de1`، و`tests/test_lesson_board_contract.py` `cecabb16c38fcb206f1a93f25741d77a658b8cce237068c38ce2372195d8b5c0`، و`index.html` `5df268a6bb7c3f39a49f20d14f2d5de156c8bb63433a5cf3f573949472122f78`، و`sitemap.xml` `8bf5c2cf567f039dc0e7d271611f37c31233ad89afd913d177083d22e53e87ef`. وتغيرت: `index.html` و`sitemap.xml` وREADME (السطر 196)، والملفات الخمسة لـ3-3 جديدة. ولم تتغير (أول 16 حرفًا): `publish_lesson.py` `e7dcc640702a2b75`، و`verify_lesson.py` `97d41de398a0f52f`، و`test_publish_lesson.py` `beccecb92fe9d442`، و`test_lesson_ui_contract.py` `cebb9d2a63b0e846`، وADR-0024 `b7d17f95803b8e4c`، والأربعة الثابتة أعلاه كما سُجّلت في (L3-2).

Unknown قائم: لا اختبار آلي يرى الحركة، فبوابة عين المالك شرط في كل درس. و marker يُحذف (9 عناصر). و filter يُحذف من 3 عناصر قيست في 1-3 القديم ولم يُعَد قياسها على أصوله الجديدة. وهامش سياق 2-2 745 بايتًا، وهامش سياق 1-3 87 بايتًا، وهامش سياق 1-4 1227 بايتًا، وهامش سياق 2-1 943 بايتًا، وهامش سياق 2-3 1852 بايتًا، وهامش سياق 3-1 1996 بايتًا، وهامش سياق 3-2 979 بايتًا، وهامش سياق 3-3 634 بايتًا. وتبسيط بناء الـconfig يمس ADR-0024. ووصف page-042 في 1-1 ضعيف. وأوصاف «تابع: » في 1-3 تتكرر نصًّا في صفحات متتالية، أكثرها «تابع: متى نحذر؟» في 7 صفحات، وفي 1-4 «تابع: قاموس المصطلحات» في 28 صفحة متتالية (page-008 … page-035)، وفي 2-1 «تابع: كيف يتفق غريبان على سر؟» في 6 صفحات متتالية (page-015 … page-020)، وفي 2-2 «تابع: من سور القلعة إلى انعدام الثقة» في 5 صفحات متتالية (page-027 … page-031)، وفي 2-3 «تابع: الخطر: ماذا نعالج أولًا؟» في 7 صفحات متتالية (page-022 … page-028)، وفي 3-3 «تابع: فريق الصفحة: HTML وCSS وJavaScript» في 8 صفحات متتالية (page-007 … page-014)، والنص الكامل في HTML. والشرط الميت `if (activeSaved)` باقٍ في `applyReduced` وقد يجمّد الصفحة إن تغيّر إعداد تقليل الحركة أثناء الكتابة، وفي `returnToFull` و`onReplay` و`startAnimation` بلا أثر مرصود. وBrowser baseline يقيس 1-1 وحده. ولا Structured Data في صفحات الدروس. و`pivotQuestionAr` لا يظهر في HTML أي درس بل في السياق والـManifest وحدهما، وهذا يمس SEO، وإصلاحه يمس الأداة ويحتاج «أيوه» صريحة. والخطوط قد تغيب على أندرويد. والسجلان التاريخيان في ADR-0005 وADR-0024. وبصمات README المسجلة في (R-L1-2) و(R-L1-3) و(R-L1-4) و(R-L2-1) و(R-L2-2) و(L2-3) و(L3-1) و(L3-2) لم تعد صالحة لأن السطر 196 تغيّر. وبقية (L2-2). وأصول بقية دروس الترم الأول غير متتبعة (249 ملفًا في 4-1 حتى 4-4). والتزامات parmaga-content الخمسة عشر غير مدفوعة. وفي page-013 من 2-2 علامة اتجاه U+200F في أول البند «VPN: تقنية تبني نفقًا…»، بقيت كما وصلت بقرار المالك. وفي 2-3 ثلاثة بنود فيها العلامة & (page-004 وpage-006 وpage-016)، بقيت كما وصلت بموافقة المالك وتُهرَّب في HTML. وفي 3-1 علامة اتجاه U+200F في أول بندين: «YouTube وGmail…» في page-003، و«SQL: لغة…» في page-023، بقيتا كما وصلتا بقرار المالك. وفي 3-2 علامات اتجاه U+200F وU+200E في 27 بندًا في 16 صفحة (page-015 … page-040)، بقيت كما وصلت بقرار المالك. وفي 3-2 تزيد page-013 وpage-030 خطوط الشيفرة Consolas وCourier New وMenlo وmonospace (مثال URL ومثال JSON)، وسُجّل ذلك في الملاحظة 10 و`constraintsAr` بموافقة المالك، ولا يُعالَج بتعديل الأصول. وفي 3-3 علامة اتجاه U+200F في 29 بندًا في 14 صفحة (page-006 … page-039)، بقيت كما وصلت بقرار المالك، وهي في أول عنوان page-015 فتدخل أوصاف page-015 … page-020 و`structureSummaryAr`. وفي 3-3 16 بندًا فيها < أو > في 7 صفحات (page-010 … page-019) وبندان فيهما & («PAUSE & THINK» في page-003 وpage-009)، بقيت كما وصلت بموافقة المالك وتُهرَّب في HTML، ولم يُتحقق هل يذكر ADR-0024 K2 العلامتين < و> نصًّا. وفي 3-3 تزيد page-010 وpage-011 وpage-017 وpage-018 وpage-023 خطوط الشيفرة Consolas وCourier New وMenlo وmonospace (أمثلة الشيفرة)، وسُجّل ذلك في الملاحظة 10 و`constraintsAr` بموافقة المالك، ولا يُعالَج بتعديل الأصول. وحارس البقايا يطابق جزء النص، فاستُثنيت منه نصوص الدرس المقيسة (العنوانان وdisplayTitleEn والسؤال) في `r33_build.py`. وصوت الكلام في المختبر غير مطلوب.

إذن المالك القائم: إذن كامل بالكتابة والالتزام والدفع على فرع متى اكتمل الدليل. ويبقى خارجه: فتح طلب الدمج ودمجه، وتوسيع النطاق بلا موافقة صريحة، وأي تحرير تحت حدّ الأرشيف إلا إلحاق العقد المنسوخ بذيله حرفيًّا، و`git branch -D`، و`--force`، وتعديل `tools/verify_lesson.py`.

الفرع: `publish/chapter-03-lesson-03` من `32dad7a`، بالتزام واحد فيه 47 ملفًا: 43 `A` هي الأصول الـ39 والـconfig والـManifest والصفحة والسياق، و4 `M` هي README و`index.html` و`sitemap.xml` وهذا الدفتر. وعنوانه `publish(chapter-03/lesson-03): 39 SVG assets, manifest, context, lesson HTML, homepage link and sitemap entry; record contract (L3-3)`. ويفتح المالك الطلب ويدمجه بـ«Create a merge commit»، ورقم الطلب يُقرأ من عنوان التزام الدمج.

الخطوة التالية الواحدة: بعد دمج هذا الطلب والتحقق منه، نشر الدرس 4-1 «أنواع الوسائط وخصائصها» أول مرة بأصوله غير المتتبعة في `parmaga-content` (25 عند آخر قياس، ويُعاد قياسها)، ثم بقية دروس الترم الأول بالتتابع حتى آخر درس في الوحدة الرابعة، بطلب المالك، إلا أن يكتب المالك غير ذلك. وهو نشر أول (عقد L4-1) في فصل جديد (`chapter-04`)، فيتغير المفتاح `chapter` ومجلداته غير موجودة فتُقاس ويُنشأ ما يلزم، ويغيّر الرئيسة و`sitemap`، فلا يُفترض فيه `already-patched`.

شروط التوقف: HEAD لا ينحدر من دمج هذا الطلب، أو بصمة تخالف ما سبق، أو فشل يخالف 302 OK، أو wrote=True داخل المستودع، أو تغيُّر `git status` بإعادة `all`، أو `.py` جديد تحت `tools/`، أو خلط إصلاح العارض بنشر درس أو بإصلاح آخر، أو تعديل أصل SVG أو `parmaga-content`، أو تعديل العارض بلا عرض الفرق و«أيوه»، أو baseline على الطلب يخالف «49 refs, expected 49»، أو كتابة تحت حدّ الأرشيف غير إلحاق العقد.

### عقد التسليم النشط — 2026-11-02 (L4-1) — نشر الدرس 4-1 «أنواع الوسائط وخصائصها» أول مرة بأصوله الـ25

كلمة المالك الحاكمة: «المشروع هو منصة لتعليم البرمجة فلا يصح أن يكون لدينا شيء يعيبنا أو يأخذ علينا من طرف خارجي وكلهم سيكونوا داخل هذا المجال»، و«نشر الدروس بالتوالي والتتابع … بطرق بسيطة ينفع تتكرر بلا أي أخطاء فيما بعد»، و«لك الإذن والاعتماد الكامل منى … طالما كان لديك أدلة تجعلك متأكد بنسبة 100%»، و«ما يعيبنا أيضًا … طريقة استخدامنا لنماذج الذكاء الاصطناعي بشكل مستقل».

كلام المالك نصًّا: مهمته (2026-11-02): «محتاج الخطوة التالية تكون نشر الدرس الأول فى الوحدة الرابعة بنفس الطريقة التى اتبعناها». وخطته: «أنا ناوي أعيد نشر الدرس التانى فى الوحدة التانية فى الخطوة التالية مباشرة ثم الدروس بالتتابع إلى أن نصل إلى اخر درس ف الوحدة الرابعة والترم الأول عموما»، ونُفّذ منها 2-2 و2-3 و3-1 و3-2 و3-3 و4-1. والسؤال الرئيسي بسطريه: «ما هي نقاط القوة والقيود في الوسائط المختلفة، وكيف تختار الوسيلة المناسبة لغرض وجمهور معينين؟» دخل `pivotQuestionAr` بعد حذف التسمية وعلامات الغامق، و«What are the strengths and constraints of different media, and how do you choose the right one for a purpose and audience?» مسجَّل هنا وحده. ورده على الأسئلة الاثني عشر الأولى (جدول الأوصاف لـ25 صفحة، والسؤال، ورسالة العهدة، وأزواج README 196، والجمل الرقمية و`statusAr`، والمنطقة السفلى بصيغة المفرد، والخطوط الستة وحدها في الملاحظة 10 و`constraintsAr`، والملاحظة 11 بصيغة 2-3، والملاحظة 12 للعلامة &، و`structureSummaryAr` و`pagesNarrativeAr`، وإبقاء العلامات الخفية كما وصلت، وصفحات المراجعة): «إجابة الأسئلة الاثنى عشر: أيوه.». ورده بعد مراجعة صفحات 4-1 الخمس والعشرين بعينه: «إجابة الأسئلة العشرة: أيوه.».

حالة (L3-3): دُمج بطلب الدمج #99 في `21b4b0e982ff9cd20da194f9b8681792213c3c89`، وأبواه `32dad7a` و`fea1079`، والتزامه الوحيد `fea10793c8cdf1bcc3cb95736f645e28338128ce` (47 ملفًا: 43 `A` و4 `M`، ومنها `index.html` و`sitemap.xml`). وفحوص الطلب: Gate A success، وBrowser baseline success (pull_request). وBrowser baseline لصقه المالك (run 41391418146): `49 refs, expected 49` و`BASELINE: PASS`، ونوع الحدث لا يظهر في الملصوق. وCI على `21b4b0e` success، Confirmed بأمر `parmaga-ci` (run 41391494355، Verify lessons، Event push). والتحقق بعد الدمج: شجرة الدمج تساوي شجرة الفرع، و`changed_vs_base=47 A=43 M=4`، و`core_changed=0`، والبصمات الإحدى عشرة مطابقة، والدفتر 3081 سطرًا وبصمته `52f0d306ad0d766c`، وPASS لعشرة، و302 OK، وإعادة `all --in-place` للعشرة `t_repo=0`، والفرع حُذف محليًّا ومن الريموت، و`stale_refs=0`. وراجع المالك صفحات 3-3 التسع والثلاثين بعينه: «إجابة الأسئلة العشرة: أيوه.».

العهدة: `a89cfe179266ea61b8b2df9ab70e3160c9791f85` بتاريخ 2026-11-02 فوق `9ad7437`، التزام محلي واحد فيه 25 ملفًا كلها `A` (426754 بايت)، وشجرة المجلد `83c820a76cf0e0fe1f554a6a885266a773c574dd`، والبصمة المجمعة `5de8c8439a56cf5d`، وكل blob يطابق ملفه (`hash-object --no-filters`)، و`cmp` مع أصول التجربة صفر فرق. والرسالة 7 أسطر من رسالة `9ad7437` بثلاثة استبدالات، وعنوانها `feat(custody): admit chapter-04/lesson-01 assets, 25 SVG pages, byte-identical to the delivered files`، وطابقت النص الموافَق عليه، وطابقت المقروءة بـ`cat-file commit` (`msg_cmp=same`). وبعدها `unpushed=16`، و`origin/main` باقٍ عند `6bd7b72`، و`status_all=224`، والخارج 224 كلها `??` بـmd5 `9b89a1ae28cbb30b` لم يتغير. ولا دفع.

التنفيذ: نشر أول، و4-1 أول درس في فصل جديد (`chapter-04`)، فتغيّر المفتاح `chapter` إلى `chapter-04` و`lesson` إلى `lesson-01`، وأُنشئ مجلدا الأصول والـconfig (`tools/publish_configs/…/chapter-04`) بـ`mkdir -p`، وأنشأت الأداة مجلدات الـManifest والصفحة والسياق. بُني الـconfig بـ`build.py` (230 سطرًا، بصمته `e8b6b5ebc31234ac`، محفوظ في `~/parmaga-ref/r41_build.py`)، كُتب كاملًا على أقسام `r33_build.py` (`1ef4b1715a54a377`) وبدواله المعايَرة حرفيًّا، على قالب config 3-3، بعد معايرة على عشرة configs: D7 أعاد بنود الدروس العشرة كاملة، و`calib_format 10 / 10`، و`calib_en 10 / 10` و`title_en_rule 11 / 11` مع 4-1، و`build_pages` و`struct` لثمانية دروس، و`fonts` ستة إلا 3-2 و3-3 فعشرة. وغُيّر حارس `dump(cfg)` ليمنع `chapter-02` و`chapter-03` و`lesson-02` و`lesson-03` ويسمح بـ`lesson-01`. والقياس: 25 صفحة متصلة، والمجموع 426754 بايت، والمتوسط 17070، وأصغر ملف 11166 في page-019، وأكبر ملف 29668 في page-001، و288 بندًا من 288 عنصر نص، و20 عنوانًا رئيسيًّا و4 صفحات «تابع» وأطول سلسلة 4 (page-020 … page-023)، وأطول وصف 41 حرفًا، وعنصر نص واحد عند y = 1188 أو دونه في صفحة واحدة (1194 في page-022)، وصفر بند فيه < أو >، وبند واحد فيه & («PAUSE & THINK» في page-002)، وصفر علامة نسبة، وصفر ذيل، وبند واحد في page-007 فيه U+200F وU+200E. والخطوط الستة وحدها في كل صفحة. وdisplayTitleAr من سطر الرئيسة «أنواع الوسائط وخصائصها»، وهو يرد حرفيًّا في page-001، وdisplayTitleEn «Types and Characteristics of Media». والتجربة الجافة في `/tmp/r41dry` بالأصفار وتاريخ 2026-11-02: 32 ملفًا (29 `A` و3 `M`)، و`ctx_bytes 5872`، و`originals_untouched=1`. ثم أمر الكتابة: الأصول من العهدة بـ`cat-file blob`، والبناء بالأصفار طابق التجربة بايتًا ببايت، وبالبصمة الحقيقية طابقها بعد استبدالها، وهي مرة في الـconfig ومرة في الـManifest، و`match 32 of 32`، و`raw_diff` الـconfig والـManifest وحدهما. وغيّرت الأداة السطر 145 في الرئيسة من `<p>4-1 — أنواع الوسائط وخصائصها</p>` إلى `<a class="action-link" href="/courses/programming-ai-baccalaureate-2/term-1/chapter-04/lesson-01/">4-1 — أنواع الوسائط وخصائصها</a>`، وأضافت إلى `sitemap.xml` قبل `</urlset>` المدخل `<url><loc>https://parmaga.com/courses/programming-ai-baccalaureate-2/term-1/chapter-04/lesson-01/</loc></url>`، فصارت مداخله 12.

التعثرات: لا توقف: لم يوقف أي حارس التجربة ولا العهدة ولا أمر الكتابة. وصحت توقعات التسليم للعدد (25 أصلًا) والحالة (249 ثم 224) والبصمات. وجاءت ثلاثة أمور على غير قالب 3-3 من القياس لا من خطأ: عنوان الرئيسة يرد حرفيًّا في page-001 فعادت الملاحظة 11 إلى صيغة 2-3، ولا خطوط شيفرة فعادت الملاحظة 10 وجملة الخطوط في `constraintsAr` إلى صيغة 3-1، وعنصر واحد في المنطقة السفلى فعادت جملتها إلى صيغة المفرد، وعُرضت كلها على المالك حرفيًّا ووافق عليها. وقيمة `status_md5` لـ`parmaga` (`470b7ddd61c18740`) ليست بصمة حالة فارغة لأن السطر لم يستثن `__pycache__`، و`status_lines=0` بعد استثنائه، فاستُعملت مرجعًا للمقارنة قبل وبعد وحدها. وقُرئ `r33_build.py` كاملًا من المخرج الملصوق فلم يلزم أمر `sed`.

README في الخطوة 4: تغيّر السطر 196 وحده بثلاثة أزواج موافَق عليها: FIND «، والنشر الأول للدروس 2-3 و3-1 و3-2 و3-3.» REPLACE «، والنشر الأول للدروس 2-3 و3-1 و3-2 و3-3 و4-1.»، وFIND «والنشر الأول للدروس 2-3 و3-1 و3-2 و3-3 فبقاعدة» REPLACE «والنشر الأول للدروس 2-3 و3-1 و3-2 و3-3 و4-1 فبقاعدة»، وFIND «وهذه القاعدة تعيد الدروس العشرة الأولى.» REPLACE «وهذه القاعدة تعيد الدروس الأحد عشر الأولى.». والدليل: كل FIND مرة واحدة في السطر وفي الملف، والسطر 196 وحده تغيّر (`numstat 1 1`)، و264 سطرًا CRLF، و`readme_delta 17`، و`calib_en 10 / 10` و`title_en_rule 11 / 11`.

الأدلة (Confirmed locally): على الفرع قبل الالتزام: `verify_lesson` PASS لأحد عشر (`All checks passed for 11`)، و`Ran 302 tests` ثم `OK`، و`core_changed=0`، و`inv_vs_manifest=same`، و`patched_lines=2`، وإعادة `all --in-place` للأحد عشر `exit_fail=0 pass=11 already_patched_lines=22 t_repo=0 status_same=1`، و`numstat` README 1 1 و`index.html` 1 1 و`sitemap.xml` 3 0، والمرحَّل 29 `A` و3 `M` و`diff_check=0`. وفي HTML (صفحة الفرع تطابق صفحة التجربة بايتًا ببايت): 25 مرجع صورة و25 معرّف صفحة، و`items_in_html_text 288 / 288` بالمحلل، و`special_found 1 / 1`، و`raw_amp_html 0` (و`&lt;` 0 و`&gt;` 0 و`&amp;` 1)، و`pivot_in_html 0 pivot_in_ctx 1 pivot_in_manifest 1`، و`desc_in_ctx 25 / 25`. والسياق 5872 بايتًا بهامش 2128. وراجع المالك صفحات 4-1 الخمس والعشرين بعينه محليًّا: «إجابة الأسئلة العشرة: أيوه.».

بصمات sha256 (Confirmed locally): `README.md` `ee3f32eb9e8ebf25217e134f3e9f4e1d1d14232e6588a558de0b3cbcf05316fc`، وconfig 4-1 `218b7827074ea28faeb72504316fb9526e2a4aef8bae6476493ded3c858d3aab`، وManifest 4-1 `b24a2bcd05f5b5a894834e2e42173e3498b26ab5bd03bb232bd59841928a1e7a`، وصفحة 4-1 `97c118b25f10a6862759d1976c175e236dfbe87ef16cacc21131d6670b6a24a0`، وسياق 4-1 `2e868cf1e40d9ab4be63a8e7087e539f32a1c5d77cf81fc64258a851f72614bc`، و`tools/browser_baseline.py` `8a8ed0c98628906394cbfd634940edf5290d2861b6db88720840487a64858bd5`، والعارض `assets/js/lesson-viewer.js` `880510aca9a1cb12c7d468a5cf23462627e7ea822d796e79d851ba819e026278`، و`tests/test_install_promotion_contract.py` `4e33cc1ee2d94d4cd26466039a5cfb57fb98941ec1aad845c06264bb9d2c4de1`، و`tests/test_lesson_board_contract.py` `cecabb16c38fcb206f1a93f25741d77a658b8cce237068c38ce2372195d8b5c0`، و`index.html` `094bddfba0aeaea8e033ef2b3a5ec24a4239a3efe8f8d0fa23682d956a122de5`، و`sitemap.xml` `423178bbc84270245bc4b09024f49ccd72be5dfffcba1ea46082b979ef221441`. وتغيرت: `index.html` و`sitemap.xml` وREADME (السطر 196)، والملفات الخمسة لـ4-1 جديدة. ولم تتغير (أول 16 حرفًا): `publish_lesson.py` `e7dcc640702a2b75`، و`verify_lesson.py` `97d41de398a0f52f`، و`test_publish_lesson.py` `beccecb92fe9d442`، و`test_lesson_ui_contract.py` `cebb9d2a63b0e846`، وADR-0024 `b7d17f95803b8e4c`، والأربعة الثابتة أعلاه كما سُجّلت في (L3-3).

Unknown قائم: لا اختبار آلي يرى الحركة، فبوابة عين المالك شرط في كل درس. و marker يُحذف (9 عناصر). و filter يُحذف من 3 عناصر قيست في 1-3 القديم ولم يُعَد قياسها على أصوله الجديدة. وهامش سياق 2-2 745 بايتًا، وهامش سياق 1-3 87 بايتًا، وهامش سياق 1-4 1227 بايتًا، وهامش سياق 2-1 943 بايتًا، وهامش سياق 2-3 1852 بايتًا، وهامش سياق 3-1 1996 بايتًا، وهامش سياق 3-2 979 بايتًا، وهامش سياق 3-3 634 بايتًا، وهامش سياق 4-1 2128 بايتًا. وتبسيط بناء الـconfig يمس ADR-0024. ووصف page-042 في 1-1 ضعيف. وأوصاف «تابع: » في 1-3 تتكرر نصًّا في صفحات متتالية، أكثرها «تابع: متى نحذر؟» في 7 صفحات، وفي 1-4 «تابع: قاموس المصطلحات» في 28 صفحة متتالية (page-008 … page-035)، وفي 2-1 «تابع: كيف يتفق غريبان على سر؟» في 6 صفحات متتالية (page-015 … page-020)، وفي 2-2 «تابع: من سور القلعة إلى انعدام الثقة» في 5 صفحات متتالية (page-027 … page-031)، وفي 2-3 «تابع: الخطر: ماذا نعالج أولًا؟» في 7 صفحات متتالية (page-022 … page-028)، وفي 3-3 «تابع: فريق الصفحة: HTML وCSS وJavaScript» في 8 صفحات متتالية (page-007 … page-014)، والنص الكامل في HTML. والشرط الميت `if (activeSaved)` باقٍ في `applyReduced` وقد يجمّد الصفحة إن تغيّر إعداد تقليل الحركة أثناء الكتابة، وفي `returnToFull` و`onReplay` و`startAnimation` بلا أثر مرصود. وBrowser baseline يقيس 1-1 وحده. ولا Structured Data في صفحات الدروس. و`pivotQuestionAr` لا يظهر في HTML أي درس بل في السياق والـManifest وحدهما، وهذا يمس SEO، وإصلاحه يمس الأداة ويحتاج «أيوه» صريحة. والخطوط قد تغيب على أندرويد. والسجلان التاريخيان في ADR-0005 وADR-0024. وبصمات README المسجلة في (R-L1-2) و(R-L1-3) و(R-L1-4) و(R-L2-1) و(R-L2-2) و(L2-3) و(L3-1) و(L3-2) و(L3-3) لم تعد صالحة لأن السطر 196 تغيّر. وبقية (L2-2). وأصول بقية دروس الترم الأول غير متتبعة (224 ملفًا في 4-2 حتى 4-4). والتزامات parmaga-content الستة عشر غير مدفوعة. وفي page-013 من 2-2 علامة اتجاه U+200F في أول البند «VPN: تقنية تبني نفقًا…»، بقيت كما وصلت بقرار المالك. وفي 2-3 ثلاثة بنود فيها العلامة & (page-004 وpage-006 وpage-016)، بقيت كما وصلت بموافقة المالك وتُهرَّب في HTML. وفي 3-1 علامة اتجاه U+200F في أول بندين: «YouTube وGmail…» في page-003، و«SQL: لغة…» في page-023، بقيتا كما وصلتا بقرار المالك. وفي 3-2 علامات اتجاه U+200F وU+200E في 27 بندًا في 16 صفحة (page-015 … page-040)، بقيت كما وصلت بقرار المالك. وفي 3-2 تزيد page-013 وpage-030 خطوط الشيفرة Consolas وCourier New وMenlo وmonospace (مثال URL ومثال JSON)، وسُجّل ذلك في الملاحظة 10 و`constraintsAr` بموافقة المالك، ولا يُعالَج بتعديل الأصول. وفي 3-3 علامة اتجاه U+200F في 29 بندًا في 14 صفحة (page-006 … page-039)، بقيت كما وصلت بقرار المالك، وهي في أول عنوان page-015 فتدخل أوصاف page-015 … page-020 و`structureSummaryAr`. وفي 3-3 16 بندًا فيها < أو > في 7 صفحات (page-010 … page-019) وبندان فيهما & («PAUSE & THINK» في page-003 وpage-009)، بقيت كما وصلت بموافقة المالك وتُهرَّب في HTML، ولم يُتحقق هل يذكر ADR-0024 K2 العلامتين < و> نصًّا. وفي 3-3 تزيد page-010 وpage-011 وpage-017 وpage-018 وpage-023 خطوط الشيفرة Consolas وCourier New وMenlo وmonospace (أمثلة الشيفرة)، وسُجّل ذلك في الملاحظة 10 و`constraintsAr` بموافقة المالك، ولا يُعالَج بتعديل الأصول. وحارس البقايا يطابق جزء النص، فاستُثنيت منه نصوص الدرس المقيسة (العنوانان وdisplayTitleEn والسؤال) في `r33_build.py` و`r41_build.py`. وفي 4-1 علامتا اتجاه U+200F وU+200E في بند واحد في page-007 («SNS (Social Networking Services): …»)، بقيتا كما وصلتا بقرار المالك، وليستا في أول عنوان. وفي 4-1 بند واحد فيه العلامة & («PAUSE & THINK» في page-002)، بقي كما وصل بموافقة المالك ويُهرَّب في HTML. وفي 4-1 عنصر نص واحد عند y = 1194 في page-022، سُجّل ولم يوقف النشر وراجعه المالك بعينه. وصوت الكلام في المختبر غير مطلوب.

إذن المالك القائم: إذن كامل بالكتابة والالتزام والدفع على فرع متى اكتمل الدليل. ويبقى خارجه: فتح طلب الدمج ودمجه، وتوسيع النطاق بلا موافقة صريحة، وأي تحرير تحت حدّ الأرشيف إلا إلحاق العقد المنسوخ بذيله حرفيًّا، و`git branch -D`، و`--force`، وتعديل `tools/verify_lesson.py`.

الفرع: `publish/chapter-04-lesson-01` من `21b4b0e`، بالتزام واحد فيه 33 ملفًا: 29 `A` هي الأصول الـ25 والـconfig والـManifest والصفحة والسياق، و4 `M` هي README و`index.html` و`sitemap.xml` وهذا الدفتر. وعنوانه `publish(chapter-04/lesson-01): 25 SVG assets, manifest, context, lesson HTML, homepage link and sitemap entry; record contract (L4-1)`. ويفتح المالك الطلب ويدمجه بـ«Create a merge commit»، ورقم الطلب يُقرأ من عنوان التزام الدمج.

الخطوة التالية الواحدة: بعد دمج هذا الطلب والتحقق منه، نشر الدرس 4-2 «تصميم المعلومات وتجربة المستخدم للمواقع» أول مرة بأصوله غير المتتبعة في `parmaga-content` (72 عند آخر قياس، ويُعاد قياسها)، ثم بقية دروس الترم الأول بالتتابع حتى آخر درس في الوحدة الرابعة، بطلب المالك، إلا أن يكتب المالك غير ذلك. وهو نشر أول (عقد L4-2) في الفصل نفسه (`chapter-04`)، فلا يتغير المفتاح `chapter` ويتغير `lesson` وحده، ويغيّر الرئيسة و`sitemap`، فلا يُفترض فيه `already-patched`.

شروط التوقف: HEAD لا ينحدر من دمج هذا الطلب، أو بصمة تخالف ما سبق، أو فشل يخالف 302 OK، أو wrote=True داخل المستودع، أو تغيُّر `git status` بإعادة `all`، أو `.py` جديد تحت `tools/`، أو خلط إصلاح العارض بنشر درس أو بإصلاح آخر، أو تعديل أصل SVG أو `parmaga-content`، أو تعديل العارض بلا عرض الفرق و«أيوه»، أو baseline على الطلب يخالف «49 refs, expected 49»، أو كتابة تحت حدّ الأرشيف غير إلحاق العقد.

### عقد التسليم النشط — 2026-11-02 (C-1) — رفع سقف ملف السياق إلى 16000 بايت بقرار ADR-0025 قبل النشر الأول للدرس 4-2

كلمة المالك الحاكمة: «المشروع هو منصة لتعليم البرمجة فلا يصح أن يكون لدينا شيء يعيبنا أو يأخذ علينا من طرف خارجي وكلهم سيكونوا داخل هذا المجال»، و«نشر الدروس بالتوالي والتتابع … بطرق بسيطة ينفع تتكرر بلا أي أخطاء فيما بعد»، و«لك الإذن والاعتماد الكامل منى … طالما كان لديك أدلة تجعلك متأكد بنسبة 100%»، و«ما يعيبنا أيضًا … طريقة استخدامنا لنماذج الذكاء الاصطناعي بشكل مستقل».

كلام المالك نصًّا: مهمته (2026-11-02): «محتاج الخطوة التالية تكون نشر الدرس الثاني فى الوحدة الرابعة بنفس الطريقة التى اتبعناها». وخطته: «أنا ناوي أعيد نشر الدرس التانى فى الوحدة التانية فى الخطوة التالية مباشرة ثم الدروس بالتتابع إلى أن نصل إلى اخر درس ف الوحدة الرابعة والترم الأول عموما»، ونُفّذ منها 2-2 و2-3 و3-1 و3-2 و3-3 و4-1. والسؤال الرئيسي لـ4-2 بسطريه: «كيف يخطط المصممون لموقع إلكتروني حول مستخدميه، وما المبادئ التي تجعل الصفحة واضحة وسهلة الاستخدام؟» يدخل `pivotQuestionAr` بعد حذف التسمية وعلامات الغامق، و«How do designers plan a website around its users, and what principles make a page clear and easy to use?» مسجَّل هنا وحده. ورده على الأسئلة الاثني عشر لـ4-2، والجمل الموافَق عليها محفوظة حرفيًّا في `~/parmaga-ref/r42_build.py` (بصمته `5c75386b87b3246d`، 234 سطرًا): «إجابة الأسئلة الاثنى عشر: أيوه.». وقراره بعد أن أوقف السقفُ التجربة الجافة لـ4-2: «هنغير القاعده عشان فيه دروس قادمه أحجامها أكبر من هذا الدرس ومش هنتنازل عن أي نص فى الدرس ولا حذف ولا تقصير». ورده على السؤالين (السقف الجديد 16000 بايت، وتعديله في طلب دمج مستقل قبل نشر 4-2 بقرار ADR-0025 يعدّل `ADR-0005 §10` بأسلوب ADR-0013): «إجابة السؤالان: أيوه.». ورده على أسئلة (C-1) السبعة: «إجابة الأسئلة السبعة: أيوه.».

حالة (L4-1): دُمج بطلب الدمج #100 في `adc7e12ad73e891262cafa77b40de53efabcd64a`، وأبواه `21b4b0e` و`8c70d2f`، والتزامه الوحيد `8c70d2fa705e4ee8fdafb80fcc2ebd0675a487df` (33 ملفًا: 29 `A` و4 `M`، ومنها `index.html` و`sitemap.xml`). وفحوص الطلب: Gate A success، وBrowser baseline success (pull_request). وBrowser baseline لصقه المالك (run 41452309220): `49 refs, expected 49` و`BASELINE: PASS`، ونوع الحدث لا يظهر في الملصوق. وCI على `adc7e12` success، Confirmed بأمر `parmaga-ci` (run 41452408857، Verify lessons، Event push). والتحقق بعد الدمج: شجرة الدمج تساوي شجرة الفرع، و`changed_vs_base=33 A=29 M=4`، و`core_changed=0`، والبصمات الإحدى عشرة مطابقة، والدفتر 3111 سطرًا وبصمته `e2e9b3c1734ee7e8`، وPASS لأحد عشر، و302 OK، وإعادة `all --in-place` للأحد عشر `t_repo=0`، والفرع حُذف محليًّا ومن الريموت، و`stale_refs=0`. وراجع المالك صفحات 4-1 الخمس والعشرين بعينه: «إجابة الأسئلة العشرة: أيوه.».

العهدة: لا التزام عهدة في هذا الطلب. `parmaga-content` عند `a89cfe179266ea61b8b2df9ab70e3160c9791f85`، و`unpushed=16`، و`staged=0`، و`status_all=224` بـmd5 `9b89a1ae28cbb30b`، منها 72 لـ4-2، ولم يُمس.

التنفيذ: طلب دمج مستقل بلا أي ملف درس. أُضيف `docs/decisions/ADR-0025-context-packet-cap.md` بنهايات CRLF، وهو يعدّل `ADR-0005 §10` في جملة السقف والبند المقابل في Positive، ولا يلمس نص `ADR-0005` ولا `ADR-0024`، على عرف `ADR-0013` الذي لم يلمس نص `ADR-0012`. وتغيّر في `tests/test_publish_lesson.py` السطران 180 (الشرح) و183 (`CAP = 8000` إلى `CAP = 16000`) وحدهما. وتغيّر في `docs/content/CONTENT_INTAKE.md` السطران 154 و210. وتغيّر في README السطر 195 (جملة السقف وتعليمة الاختصار)، وصار سطر ADR-0024 في الشجرة `├──` وأُضيف بعده سطر ADR-0025، وأُضيف سطره في قائمة القرارات بعد السطر 258، فصار README 266 سطرًا وانتقل سطر قاعدة الأوصاف من 196 إلى 197. ولم تتغير `tools/` ولا `.github/` ولا العارض ولا الأصول.

التعثرات: أوقف السقفُ التجربة الجافة للنشر الأول لـ4-2 في `/tmp/r42dry`. نجح `all` (`patched_lines=2` و`inv_vs_manifest=same`) و`verify_lesson` (`All checks passed for 12`)، وفشل اختبار واحد من 302 (`ContextPacketTests.test_every_context_packet_is_under_cap_without_svg`، برسالة `9072 not less than 8000 : lesson-02`). ملف سياق 4-2 9072 بايتًا في 118 سطرًا، وجدوله 74 صفًّا (5001 بايت). وكان التوقف صحيحًا وفق شروط التوقف، ولم يُكتب شيء في أي مستودع. والتقدير بالدوال المعايَرة، وقد أعادت 9072 بالضبط: 4-3 نحو 8513، و4-4 نحو 11337، بخطأ نحو ±200. وظهر في القياس أن README السطر 195 يقرر السقف 8000 ويأمر بالاختصار إن زاد، ولم يذكره التسليم، فعُدّل في هذا الطلب. وظهر أنه يقول إن الحارس يقرأ configs `chapter-01` وحده، بينما تمرّ الأسطر 185–192 من الاختبار على `tools/publish_configs/` كله بـ`os.walk`، وفشلُ التجربة على config في `chapter-04` يؤكد ذلك، فحُذفت تلك الجملة. وفي العرض على المالك كُتب أن سطر قاعدة الأوصاف ينتقل إلى 198، والصحيح 197 لأن سطر قائمة القرارات يُدرج بعده، فصُحّح قبل الكتابة وعُرض على المالك.

README في الخطوة 4: ثلاثة تغييرات موافَق عليها حرفيًّا. السطر 195: FIND «وملف السياق المولَّد من نصوص `contextSections` يجب أن يكون أقل من 8000 بايت، ويحرس ذلك `ContextPacketTests` في `tests/test_publish_lesson.py`، فإن زاد يُختصر النص في الـconfig ولا يُلمس الاختبار. وهذا الحارس يقرأ الـconfigs من مجلد `chapter-01` وحده (`CONFIG_DIR`)، فلدرس في فصل آخر يُقاس حجم ملف السياق مباشرةً بـ`wc -c` ويجب أن يكون أقل من 8000 قبل الالتزام.» REPLACE «وملف السياق المولَّد من نصوص `contextSections` يجب أن يكون أقل من 16000 بايت وفق `ADR-0025`، ويحرس ذلك `ContextPacketTests` في `tests/test_publish_lesson.py` على كل config تحت `tools/publish_configs/`، فإن زاد يتوقف النشر ويُعرض القياس على المالك، ولا يُقصَّر نص الدرس ولا يُلمس الاختبار بغير قرار.». والسطر 113: FIND «│       └── ADR-0024-lesson-publication-tool.md» REPLACE سطران «│       ├── ADR-0024-lesson-publication-tool.md» و«│       └── ADR-0025-context-packet-cap.md». وبعد السطر 258 أُدرج «- `ADR-0025-context-packet-cap.md`: يرفع سقف ملف السياق لكل درس إلى ستة عشر كيلوبايت (أقل من 16000 بايت) معدِّلًا `ADR-0005` §10، بلا تقصير لنص أي درس، ويبقى منع وسم SVG واختبار الكفاية بنموذج مستقل كما هما.». والحراسة: كل FIND مرة واحدة في الملف، ولم يتغير سطر آخر، ودخل سطران جديدان فقط، وكل الأسطر CRLF، والملف 266 سطرًا، ومحتوى سطر قاعدة الأوصاف (197) يساوي محتوى السطر 196 القديم بايتًا ببايت، فيلزم `r42b_build.py` في المرحلة 2.

الأدلة (Confirmed locally): على الفرع قبل الالتزام: `python3 tools/verify_lesson.py .` «All checks passed for 11 publication candidate or candidates.»، و`Ran 302 tests` ثم `OK` (ومنها `test_every_context_packet_is_under_cap_without_svg` على سقف 16000)، والمرحَّل 5 ملفات: `A` واحد و4 `M`، و`git -c core.whitespace=cr-at-eol diff --cached --check` بلا مخرج، و`numstat` للاختبار 2 2 ولـCONTENT_INTAKE 2 2 ولـREADME 4 2، وREADME 266 سطرًا بنهايات CRLF، وأحجام ملفات السياق الأحد عشر المنشورة لم تتغير، وكلها أقل من 8000 بايت، وأصغر هامش فيها على السقف القديم 87 بايتًا (1-3) وأكبره 2128 (4-1). والدفتر بعد هذا العقد 3141 سطرًا بنهايات CRLF، و(L4-1) منقول حرفيًّا إلى ذيل الأرشيف في السطر 3113، وعناوين الأرشيف 44.

بصمات sha256 (Confirmed locally): `README.md` `7432a3970fb39fe0650bbb50cef24d9dc87c157b97eb441c34af52496cc0f9a0`، وconfig 4-1 `218b7827074ea28faeb72504316fb9526e2a4aef8bae6476493ded3c858d3aab`، وManifest 4-1 `b24a2bcd05f5b5a894834e2e42173e3498b26ab5bd03bb232bd59841928a1e7a`، وصفحة 4-1 `97c118b25f10a6862759d1976c175e236dfbe87ef16cacc21131d6670b6a24a0`، وسياق 4-1 `2e868cf1e40d9ab4be63a8e7087e539f32a1c5d77cf81fc64258a851f72614bc`، و`tools/browser_baseline.py` `8a8ed0c98628906394cbfd634940edf5290d2861b6db88720840487a64858bd5`، والعارض `assets/js/lesson-viewer.js` `880510aca9a1cb12c7d468a5cf23462627e7ea822d796e79d851ba819e026278`، و`tests/test_install_promotion_contract.py` `4e33cc1ee2d94d4cd26466039a5cfb57fb98941ec1aad845c06264bb9d2c4de1`، و`tests/test_lesson_board_contract.py` `cecabb16c38fcb206f1a93f25741d77a658b8cce237068c38ce2372195d8b5c0`، و`index.html` `094bddfba0aeaea8e033ef2b3a5ec24a4239a3efe8f8d0fa23682d956a122de5`، و`sitemap.xml` `423178bbc84270245bc4b09024f49ccd72be5dfffcba1ea46082b979ef221441`. وتغيرت عن (L4-1): README، و`tests/test_publish_lesson.py` `71578d32749ec8f9`، و`docs/content/CONTENT_INTAKE.md` `f7cdd41d2e885e40`، وأُضيف `docs/decisions/ADR-0025-context-packet-cap.md` `a8c7c899b63d5536`. ولم تتغير (أول 16 حرفًا): `publish_lesson.py` `e7dcc640702a2b75`، و`verify_lesson.py` `97d41de398a0f52f`، و`test_lesson_ui_contract.py` `cebb9d2a63b0e846`، وADR-0024 `b7d17f95803b8e4c`، وADR-0005 `4fab365f89522c67`.

Unknown قائم: لا اختبار آلي يرى الحركة، فبوابة عين المالك شرط في كل درس. و marker يُحذف (9 عناصر). و filter يُحذف من 3 عناصر قيست في 1-3 القديم ولم يُعَد قياسها على أصوله الجديدة. وهوامش السياق على سقف 16000 (`ADR-0025`): 2-2 8745 بايتًا، و1-3 8087، و1-4 9227، و2-1 8943، و2-3 9852، و3-1 9996، و3-2 8979، و3-3 8634، و4-1 10128، وسياق 4-2 في التجربة 9072 بايتًا بهامش 6928، وتقدير 4-3 نحو 8513 و4-4 نحو 11337. وتبسيط بناء الـconfig يمس ADR-0024. ووصف page-042 في 1-1 ضعيف. وأوصاف «تابع: » في 1-3 تتكرر نصًّا في صفحات متتالية، أكثرها «تابع: متى نحذر؟» في 7 صفحات، وفي 1-4 «تابع: قاموس المصطلحات» في 28 صفحة متتالية (page-008 … page-035)، وفي 2-1 «تابع: كيف يتفق غريبان على سر؟» في 6 صفحات متتالية (page-015 … page-020)، وفي 2-2 «تابع: من سور القلعة إلى انعدام الثقة» في 5 صفحات متتالية (page-027 … page-031)، وفي 2-3 «تابع: الخطر: ماذا نعالج أولًا؟» في 7 صفحات متتالية (page-022 … page-028)، وفي 3-3 «تابع: فريق الصفحة: HTML وCSS وJavaScript» في 8 صفحات متتالية (page-007 … page-014)، والنص الكامل في HTML. والشرط الميت `if (activeSaved)` باقٍ في `applyReduced` وقد يجمّد الصفحة إن تغيّر إعداد تقليل الحركة أثناء الكتابة، وفي `returnToFull` و`onReplay` و`startAnimation` بلا أثر مرصود. وBrowser baseline يقيس 1-1 وحده. ولا Structured Data في صفحات الدروس. و`pivotQuestionAr` لا يظهر في HTML أي درس بل في السياق والـManifest وحدهما، وهذا يمس SEO، وإصلاحه يمس الأداة ويحتاج «أيوه» صريحة. والخطوط قد تغيب على أندرويد. والسجلان التاريخيان في ADR-0005 وADR-0024. وبصمات README المسجلة في (R-L1-2) و(R-L1-3) و(R-L1-4) و(R-L2-1) و(R-L2-2) و(L2-3) و(L3-1) و(L3-2) و(L3-3) لم تعد صالحة لأن السطر 196 تغيّر. وبقية (L2-2). وأصول بقية دروس الترم الأول غير متتبعة (224 ملفًا في 4-2 حتى 4-4). والتزامات parmaga-content الستة عشر غير مدفوعة. وفي page-013 من 2-2 علامة اتجاه U+200F في أول البند «VPN: تقنية تبني نفقًا…»، بقيت كما وصلت بقرار المالك. وفي 2-3 ثلاثة بنود فيها العلامة & (page-004 وpage-006 وpage-016)، بقيت كما وصلت بموافقة المالك وتُهرَّب في HTML. وفي 3-1 علامة اتجاه U+200F في أول بندين: «YouTube وGmail…» في page-003، و«SQL: لغة…» في page-023، بقيتا كما وصلتا بقرار المالك. وفي 3-2 علامات اتجاه U+200F وU+200E في 27 بندًا في 16 صفحة (page-015 … page-040)، بقيت كما وصلت بقرار المالك. وفي 3-2 تزيد page-013 وpage-030 خطوط الشيفرة Consolas وCourier New وMenlo وmonospace (مثال URL ومثال JSON)، وسُجّل ذلك في الملاحظة 10 و`constraintsAr` بموافقة المالك، ولا يُعالَج بتعديل الأصول. وفي 3-3 علامة اتجاه U+200F في 29 بندًا في 14 صفحة (page-006 … page-039)، بقيت كما وصلت بقرار المالك، وهي في أول عنوان page-015 فتدخل أوصاف page-015 … page-020 و`structureSummaryAr`. وفي 3-3 16 بندًا فيها < أو > في 7 صفحات (page-010 … page-019) وبندان فيهما & («PAUSE & THINK» في page-003 وpage-009)، بقيت كما وصلت بموافقة المالك وتُهرَّب في HTML، ولم يُتحقق هل يذكر ADR-0024 K2 العلامتين < و> نصًّا. وفي 3-3 تزيد page-010 وpage-011 وpage-017 وpage-018 وpage-023 خطوط الشيفرة Consolas وCourier New وMenlo وmonospace (أمثلة الشيفرة)، وسُجّل ذلك في الملاحظة 10 و`constraintsAr` بموافقة المالك، ولا يُعالَج بتعديل الأصول. وحارس البقايا يطابق جزء النص، فاستُثنيت منه نصوص الدرس المقيسة (العنوانان وdisplayTitleEn والسؤال) في `r33_build.py` و`r41_build.py`. وفي 4-1 علامتا اتجاه U+200F وU+200E في بند واحد في page-007 («SNS (Social Networking Services): …»)، بقيتا كما وصلتا بقرار المالك، وليستا في أول عنوان. وفي 4-1 بند واحد فيه العلامة & («PAUSE & THINK» في page-002)، بقي كما وصل بموافقة المالك ويُهرَّب في HTML. وفي 4-1 عنصر نص واحد عند y = 1194 في page-022، سُجّل ولم يوقف النشر وراجعه المالك بعينه. وصوت الكلام في المختبر غير مطلوب.

إذن المالك القائم: إذن كامل بالكتابة والالتزام والدفع على فرع متى اكتمل الدليل. ويبقى خارجه: فتح طلب الدمج ودمجه، وتوسيع النطاق بلا موافقة صريحة، وأي تحرير تحت حدّ الأرشيف إلا إلحاق العقد المنسوخ بذيله حرفيًّا، و`git branch -D`، و`--force`، وتعديل `tools/verify_lesson.py`.

الفرع: `docs/adr-0025-context-packet-cap` من `adc7e12`، بالتزام واحد فيه 5 ملفات: `A` واحد هو ADR-0025، و4 `M` هي `tests/test_publish_lesson.py` و`docs/content/CONTENT_INTAKE.md` وREADME وهذا الدفتر. وعنوانه `docs(adr): add ADR-0025 raising the Context Packet cap to 16000 bytes; sync test, CONTENT_INTAKE and README; record contract (C-1)`. ويفتح المالك الطلب ويدمجه بـ«Create a merge commit»، ورقم الطلب يُقرأ من عنوان التزام الدمج.

الخطوة التالية الواحدة: بعد دمج هذا الطلب والتحقق منه، النشر الأول للدرس 4-2 «تصميم المعلومات وتجربة المستخدم للمواقع» (عقد L4-2، والفرع `publish/chapter-04-lesson-02`)، بأصوله الـ72 غير المتتبعة في `parmaga-content` (البصمة المجمعة `dd6f66ebb1367955`، ويُعاد قياسها)، وبإجابات المالك القائمة. ويُبنى بسكربت `~/parmaga-ref/r42b_build.py` المنسوخ من `r42_build.py`، ولا يتغير فيه إلا رقم سطر قاعدة README (197) وعدد أسطره (266)، بعد عرض `diff` على المالك و«أيوه». وتُعاد التجربة الجافة بلا بناء جديد على سقف 16000. ثم 4-3 ثم 4-4 بالتتابع، ولا يُقترح 4-3 قبل دمج 4-2 والتحقق منه.

شروط التوقف: HEAD لا ينحدر من دمج هذا الطلب، أو بصمة تخالف ما سبق، أو فشل يخالف 302 OK، أو wrote=True داخل المستودع، أو تغيُّر `git status` بإعادة `all`، أو `.py` جديد تحت `tools/`، أو خلط إصلاح العارض بنشر درس أو بإصلاح آخر، أو تعديل أصل SVG أو `parmaga-content`، أو تعديل العارض بلا عرض الفرق و«أيوه»، أو baseline على الطلب يخالف «49 refs, expected 49»، أو كتابة تحت حدّ الأرشيف غير إلحاق العقد.

### عقد التسليم النشط — 2026-11-03 (L4-2) — نشر الدرس 4-2 «تصميم المعلومات وتجربة المستخدم للمواقع» أول مرة بأصوله الـ72

كلمة المالك الحاكمة: «المشروع هو منصة لتعليم البرمجة فلا يصح أن يكون لدينا شيء يعيبنا أو يأخذ علينا من طرف خارجي وكلهم سيكونوا داخل هذا المجال»، و«نشر الدروس بالتوالي والتتابع … بطرق بسيطة ينفع تتكرر بلا أي أخطاء فيما بعد»، و«لك الإذن والاعتماد الكامل منى … طالما كان لديك أدلة تجعلك متأكد بنسبة 100%»، و«ما يعيبنا أيضًا … طريقة استخدامنا لنماذج الذكاء الاصطناعي بشكل مستقل».

كلام المالك نصًّا: مهمته (2026-11-02): «محتاج الخطوة التالية تكون نشر الدرس الثاني فى الوحدة الرابعة بنفس الطريقة التى اتبعناها». وخطته: «أنا ناوي أعيد نشر الدرس التانى فى الوحدة التانية فى الخطوة التالية مباشرة ثم الدروس بالتتابع إلى أن نصل إلى اخر درس ف الوحدة الرابعة والترم الأول عموما»، ونُفّذ منها 2-2 و2-3 و3-1 و3-2 و3-3 و4-1 و4-2. والسؤال الرئيسي بسطريه: «كيف يخطط المصممون لموقع إلكتروني حول مستخدميه، وما المبادئ التي تجعل الصفحة واضحة وسهلة الاستخدام؟» دخل `pivotQuestionAr` بعد حذف التسمية وعلامات الغامق، و«How do designers plan a website around its users, and what principles make a page clear and easy to use?» مسجَّل هنا وحده. ورده على الأسئلة الاثني عشر لـ4-2، والجمل الموافَق عليها محفوظة حرفيًّا في `~/parmaga-ref/r42_build.py` (بصمته `5c75386b87b3246d`، 234 سطرًا): «إجابة الأسئلة الاثنى عشر: أيوه.». وقراره بعد أن أوقف السقفُ التجربة الجافة الأولى لـ4-2: «هنغير القاعده عشان فيه دروس قادمه أحجامها أكبر من هذا الدرس ومش هنتنازل عن أي نص فى الدرس ولا حذف ولا تقصير». ورده على فرق `r42b_build.py` عن `r42_build.py` وعلى التجربة الجافة بتاريخ 2026-11-03: «أيوه». ورده بعد مراجعة صفحات 4-2 الاثنتين والسبعين بعينه: «إجابة الأسئلة العشرة: أيوه.». وإذنه بكتابة هذا العقد والتزامه ودفعه: «لك الإذن والاعتماد الكامل منى وضعته بيدك طالما كان لديك أدلة تجعلك متأكد بنسبة 100% وهذا هو الدافع الذى دفعنى لمحادثتى معك».

حالة (C-1): دُمج بطلب الدمج #101 في `e795e3d16ce70f43dc6658c2689366c35a9f76b6`، وأبواه `adc7e12` و`36501e3`، والتزامه الوحيد `36501e3a0f7cfa60eae05be100a3f461317bb1a7` (5 ملفات: `A` واحد و4 `M`). وBrowser baseline لصقه المالك (run 41520609055): `49 refs, expected 49` و`BASELINE: PASS`. وCI على `e795e3d` success، Confirmed بأمر `parmaga-ci` (run 41520740910، Verify lessons، Event push). ويُنقل (C-1) حرفيًّا إلى ذيل الأرشيف.

العهدة: الأصول الـ72 من التزام العهدة `d8c51fe3bd3528d595dd66350dd38d845b8ff8bf` في `parmaga-content` (72 ملفًا كلها `A`)، وقُرئت منه بـ`cat-file blob` في أمر الكتابة (`assets_from_custody=72`). وبعده `unpushed=17`، و`staged=0`، و`status_all=152` كلها لـ4-3 و4-4. ولا دفع لـ`parmaga-content`.

التنفيذ: نشر أول في الفصل نفسه (`chapter-04`)، فتغيّر المفتاح `lesson` إلى `lesson-02`. بُني الـconfig بـ`~/parmaga-ref/r42b_build.py` (234 سطرًا، بصمته `7c0d1e71717c928d`)، المنسوخ من `r42_build.py` (`5c75386b87b3246d`) بفرق موافَق عليه. والقياس: 72 صفحة متصلة (page-001 … page-072)، والمجموع 1249747 بايت، وأكبر ملف 33661 في page-046. والتجربة الجافة بالأصفار وتاريخ 2026-11-03، ثم أمر الكتابة في `/tmp/r42w`: الأصول من العهدة، والبناء بالأصفار طابق التجربة، وبالبصمة الحقيقية طابقها بعد استبدالها مرة في الـconfig ومرة في الـManifest، و`match 79 of 79`، و`raw_diff` الـconfig والـManifest وحدهما. وغيّرت الأداة السطر 146 في الرئيسة إلى رابط «4-2 — تصميم المعلومات وتجربة المستخدم للمواقع»، وأضافت مدخل 4-2 إلى `sitemap.xml` فصارت مداخله 13.

التعثرات: أوقف سقفُ 8000 بايت التجربة الجافة الأولى لـ4-2 (ملف السياق 9072 بايتًا)، فرُفع السقف إلى 16000 بـ(C-1) ولم يُقصَّر نص. وأوقف أمرَ كتابة هذا العقد في محاولته الأولى حارسُه `command -v gh` بعد `pre OK` وقبل أي كتابة، لأنه بُني على `gh run view` بخلاف قاعدة المالك «لا تستخدم `gh`»، فأُعيد بناؤه على مخرج `parmaga-ci` ونص Browser baseline الملصوقين من المالك، وصُحّح فيه أمر الاختبارات إلى الشكل المعتمد `-p 'test_*.py'`.

README في الخطوة 4: تغيّر السطر 197 وحده (hunk واحد `-197 +197`، و`numstat` 1 1) بالنص المولَّد من `r42b_build.py`، وبقي الملف 266 سطرًا بنهايات CRLF.

الأدلة (Confirmed locally): على الفرع قبل الالتزام: `python3 tools/verify_lesson.py .` «All checks passed for 12 publication candidate or candidates.»، و`Ran 302 tests` ثم `OK`، و`core_changed=0`، و`inv_vs_manifest=same`، و`patched_lines=2`، وإعادة `all --in-place` للاثني عشر `exit_fail=0 pass=12 already_patched_lines=24 t_repo=0 status_same=1`، و`numstat` README 1 1 و`index.html` 1 1 و`sitemap.xml` 3 0، و`diff_check=0`. وملف السياق 9072 بايتًا بهامش 6928 على سقف 16000. والدفتر بعد هذا العقد 3171 سطرًا بنهايات CRLF، و(C-1) منقول حرفيًّا إلى ذيل الأرشيف في السطر 3143، وعناوين الأرشيف 45.

بصمات sha256 (Confirmed locally): `README.md` `bf90c3a20731d7670e26fa4c450800559194eda5b174c3b15d4951eca6a3bf19`، وconfig 4-2 `10192cfa75bb84ce9cbb98aef63999d5191da01e63b379bb0956bcb7acb8c5d9`، وManifest 4-2 `8e2774833a062843c6809eb80c31c5d4e5ed2fcb5f8ce1aaf5a58a8b7254c9d9`، وصفحة 4-2 `2119af5d90175b9a4c91be1aa7ef793e77652c55d86ea250646f84655daa8823`، وسياق 4-2 `6975acbb056cf34f3ad4a567d99b4b97472ae857f2eb2dea1857d5fdf38c1537`، و`tools/browser_baseline.py` `8a8ed0c98628906394cbfd634940edf5290d2861b6db88720840487a64858bd5`، والعارض `assets/js/lesson-viewer.js` `880510aca9a1cb12c7d468a5cf23462627e7ea822d796e79d851ba819e026278`، و`tests/test_install_promotion_contract.py` `4e33cc1ee2d94d4cd26466039a5cfb57fb98941ec1aad845c06264bb9d2c4de1`، و`tests/test_lesson_board_contract.py` `cecabb16c38fcb206f1a93f25741d77a658b8cce237068c38ce2372195d8b5c0`، و`index.html` `8a27dd6050d4eba57c9f32387b2bacd4908e663d42bf808015d16f81024dd8a2`، و`sitemap.xml` `82843b18854978a6408569c30b766775f1b7fe05becd87667c7a07044fb45695`. وتغيرت عن (C-1): README و`index.html` و`sitemap.xml`، وملفات 4-2 الخمسة جديدة، ولم تتغير الأربعة الثابتة (`tools/browser_baseline.py` والعارض وملفا الاختبار) عمّا في (C-1).

Unknown قائم: لا اختبار آلي يرى الحركة، فبوابة عين المالك شرط في كل درس. و marker يُحذف (9 عناصر). و filter يُحذف من 3 عناصر قيست في 1-3 القديم ولم يُعَد قياسها على أصوله الجديدة. وهوامش السياق على سقف 16000 (`ADR-0025`): 2-2 8745 بايتًا، و1-3 8087، و1-4 9227، و2-1 8943، و2-3 9852، و3-1 9996، و3-2 8979، و3-3 8634، و4-1 10128، و4-2 9072 بايتًا بهامش 6928، وتقدير 4-3 نحو 8513 و4-4 نحو 11337. وتبسيط بناء الـconfig يمس ADR-0024. ووصف page-042 في 1-1 ضعيف. وأوصاف «تابع: » في 1-3 تتكرر نصًّا في صفحات متتالية، أكثرها «تابع: متى نحذر؟» في 7 صفحات، وفي 1-4 «تابع: قاموس المصطلحات» في 28 صفحة متتالية (page-008 … page-035)، وفي 2-1 «تابع: كيف يتفق غريبان على سر؟» في 6 صفحات متتالية (page-015 … page-020)، وفي 2-2 «تابع: من سور القلعة إلى انعدام الثقة» في 5 صفحات متتالية (page-027 … page-031)، وفي 2-3 «تابع: الخطر: ماذا نعالج أولًا؟» في 7 صفحات متتالية (page-022 … page-028)، وفي 3-3 «تابع: فريق الصفحة: HTML وCSS وJavaScript» في 8 صفحات متتالية (page-007 … page-014)، والنص الكامل في HTML. والشرط الميت `if (activeSaved)` باقٍ في `applyReduced` وقد يجمّد الصفحة إن تغيّر إعداد تقليل الحركة أثناء الكتابة، وفي `returnToFull` و`onReplay` و`startAnimation` بلا أثر مرصود. وBrowser baseline يقيس 1-1 وحده. ولا Structured Data في صفحات الدروس. و`pivotQuestionAr` لا يظهر في HTML أي درس بل في السياق والـManifest وحدهما، وهذا يمس SEO، وإصلاحه يمس الأداة ويحتاج «أيوه» صريحة. والخطوط قد تغيب على أندرويد. والسجلان التاريخيان في ADR-0005 وADR-0024. وبصمات README المسجلة في (R-L1-2) و(R-L1-3) و(R-L1-4) و(R-L2-1) و(R-L2-2) و(L2-3) و(L3-1) و(L3-2) و(L3-3) و(L4-1) و(C-1) لم تعد صالحة لأن السطر 196 ثم السطر 197 تغيّرا. وبقية (L2-2). وأصول بقية دروس الترم الأول غير متتبعة (152 ملفًا في 4-3 و4-4). والتزامات parmaga-content السبعة عشر غير مدفوعة. وفي page-013 من 2-2 علامة اتجاه U+200F في أول البند «VPN: تقنية تبني نفقًا…»، بقيت كما وصلت بقرار المالك. وفي 2-3 ثلاثة بنود فيها العلامة & (page-004 وpage-006 وpage-016)، بقيت كما وصلت بموافقة المالك وتُهرَّب في HTML. وفي 3-1 علامة اتجاه U+200F في أول بندين: «YouTube وGmail…» في page-003، و«SQL: لغة…» في page-023، بقيتا كما وصلتا بقرار المالك. وفي 3-2 علامات اتجاه U+200F وU+200E في 27 بندًا في 16 صفحة (page-015 … page-040)، بقيت كما وصلت بقرار المالك. وفي 3-2 تزيد page-013 وpage-030 خطوط الشيفرة Consolas وCourier New وMenlo وmonospace (مثال URL ومثال JSON)، وسُجّل ذلك في الملاحظة 10 و`constraintsAr` بموافقة المالك، ولا يُعالَج بتعديل الأصول. وفي 3-3 علامة اتجاه U+200F في 29 بندًا في 14 صفحة (page-006 … page-039)، بقيت كما وصلت بقرار المالك، وهي في أول عنوان page-015 فتدخل أوصاف page-015 … page-020 و`structureSummaryAr`. وفي 3-3 16 بندًا فيها < أو > في 7 صفحات (page-010 … page-019) وبندان فيهما & («PAUSE & THINK» في page-003 وpage-009)، بقيت كما وصلت بموافقة المالك وتُهرَّب في HTML، ولم يُتحقق هل يذكر ADR-0024 K2 العلامتين < و> نصًّا. وفي 3-3 تزيد page-010 وpage-011 وpage-017 وpage-018 وpage-023 خطوط الشيفرة Consolas وCourier New وMenlo وmonospace (أمثلة الشيفرة)، وسُجّل ذلك في الملاحظة 10 و`constraintsAr` بموافقة المالك، ولا يُعالَج بتعديل الأصول. وحارس البقايا يطابق جزء النص، فاستُثنيت منه نصوص الدرس المقيسة (العنوانان وdisplayTitleEn والسؤال) في `r33_build.py` و`r41_build.py`. وفي 4-1 علامتا اتجاه U+200F وU+200E في بند واحد في page-007 («SNS (Social Networking Services): …»)، بقيتا كما وصلتا بقرار المالك، وليستا في أول عنوان. وفي 4-1 بند واحد فيه العلامة & («PAUSE & THINK» في page-002)، بقي كما وصل بموافقة المالك ويُهرَّب في HTML. وفي 4-1 عنصر نص واحد عند y = 1194 في page-022، سُجّل ولم يوقف النشر وراجعه المالك بعينه. وفي 4-2 علامات اتجاه U+200F أو U+200E في page-012 وpage-062، بقيت كما وصلت وراجعها المالك بعينه. وفي 4-2 العلامة & («PAUSE & THINK») في page-003 وpage-009 وpage-014 وpage-023 وpage-049 وpage-056، بقيت كما وصلت وتُهرَّب في HTML وراجعها المالك بعينه. وفي 4-2 نص في المنطقة السفلى في page-026 وpage-028، راجعه المالك بعينه على الحاسوب والجوال فظهر كاملًا. وصوت الكلام في المختبر غير مطلوب.

إذن المالك القائم: إذن كامل بالكتابة والالتزام والدفع على فرع متى اكتمل الدليل. ويبقى خارجه: فتح طلب الدمج ودمجه، وتوسيع النطاق بلا موافقة صريحة، وأي تحرير تحت حدّ الأرشيف إلا إلحاق العقد المنسوخ بذيله حرفيًّا، و`git branch -D`، و`--force`، وتعديل `tools/verify_lesson.py`.

الفرع: `publish/chapter-04-lesson-02` من `e795e3d`، بالتزام واحد فيه 80 ملفًا: 76 `A` هي الأصول الـ72 والـconfig والـManifest والصفحة والسياق، و4 `M` هي README و`index.html` و`sitemap.xml` وهذا الدفتر. وعنوانه `publish(chapter-04/lesson-02): 72 SVG assets, manifest, context, lesson HTML, homepage link and sitemap entry; record contract (L4-2)`. ويفتح المالك الطلب ويدمجه بـ«Create a merge commit»، ورقم الطلب يُقرأ من عنوان التزام الدمج.

الخطوة التالية الواحدة: بعد دمج هذا الطلب والتحقق منه، النشر الأول للدرس 4-3 (عقد L4-3) بأصوله غير المتتبعة في `parmaga-content` (تُقاس)، وتقدير ملف سياقه نحو 8513 بايتًا على سقف 16000، ثم 4-4 بالتتابع، ولا يُقترح 4-4 قبل دمج 4-3 والتحقق منه.

شروط التوقف: HEAD لا ينحدر من دمج هذا الطلب، أو بصمة تخالف ما سبق، أو فشل يخالف 302 OK، أو wrote=True داخل المستودع، أو تغيُّر `git status` بإعادة `all`، أو `.py` جديد تحت `tools/`، أو خلط إصلاح العارض بنشر درس أو بإصلاح آخر، أو تعديل أصل SVG أو `parmaga-content`، أو تعديل العارض بلا عرض الفرق و«أيوه»، أو baseline على الطلب يخالف «49 refs, expected 49»، أو كتابة تحت حدّ الأرشيف غير إلحاق العقد.

### عقد التسليم النشط — 2026-11-03 (L4-3) — نشر الدرس 4-3 «أساليب تقييم المواقع الإلكترونية» أول مرة بأصوله الـ69

كلمة المالك الحاكمة: «المشروع هو منصة لتعليم البرمجة فلا يصح أن يكون لدينا شيء يعيبنا أو يأخذ علينا من طرف خارجي وكلهم سيكونوا داخل هذا المجال»، و«نشر الدروس بالتوالي والتتابع … بطرق بسيطة ينفع تتكرر بلا أي أخطاء فيما بعد»، و«لك الإذن والاعتماد الكامل منى … طالما كان لديك أدلة تجعلك متأكد بنسبة 100%»، و«ما يعيبنا أيضًا … طريقة استخدامنا لنماذج الذكاء الاصطناعي بشكل مستقل».

كلام المالك نصًّا: مهمته (2026-11-03): «محتاج الخطوة التالية تكون نشر الدرس الثالث فى الوحدة الرابعة بنفس الطريقة التى اتبعناها». وخطته: «أنا ناوي أعيد نشر الدرس التانى فى الوحدة التانية فى الخطوة التالية مباشرة ثم الدروس بالتتابع إلى أن نصل إلى اخر درس ف الوحدة الرابعة والترم الأول عموما»، ونُفّذ منها 2-2 و2-3 و3-1 و3-2 و3-3 و4-1 و4-2 و4-3. والسؤال الرئيسي بسطريه: «كيف يمكن تقييم موقع إلكتروني، ولماذا من المفيد الجمع بين الأرقام وآراء المستخدمين؟» دخل `pivotQuestionAr` بعد حذف التسمية وعلامات الغامق، و«How can a website be evaluated, and why is it useful to combine numbers with users' voices?» مسجَّل هنا وحده. ورده على الأسئلة التسعة لـ4-3 (السؤال، والعنوان، وجدول الأوصاف، ورسالة العهدة، وأزواج README، والجمل المصوغة من القياس، والعلامات الخفية، والرموز، والمنطقة السفلى): «إجابة الأسئلة التسعة: أيوه.». ورده على تصحيح عدّ المنطقة السفلى بطريقة `r42b` (26 عنصر نص في 6 صفحات بدل 25 في 5)، والجمل الموافَق عليها محفوظة حرفيًّا في `~/parmaga-ref/r43_build.py` (بصمته `34bf94ce9a1aba38`، 235 سطرًا): «إجابة السؤال 10: أيوه.». ورده بعد مراجعة صفحات 4-3 التسع والستين بعينه: «إجابة الأسئلة العشر: أيوه.». وقاعدته الجديدة عن المخرجات: «لا أريد كثرة ملفات خصوصا التى نصها ممكن لصقه مباشرة من التيرمينال بدل التكرار الغير مبرر هذا». وإذنه بكتابة هذا العقد والتزامه ودفعه: «لك الإذن والاعتماد الكامل منى وضعته بيدك طالما كان لديك أدلة تجعلك متأكد بنسبة 100% وهذا هو الدافع الذى دفعنى لمحادثتى معك».

حالة (L4-2): دُمج بطلب الدمج #102 في `13b355a2a5d35bad74ab1c46482c361fb9b34c26`، وأبواه `e795e3d` و`7bba55f`، والتزامه الوحيد `7bba55f0a81278ae96541c97dd551ef50e372473` (80 ملفًا: 76 `A` و4 `M`، ومنها `index.html` و`sitemap.xml`). وفحوص الطلب: Gate A success، وBrowser baseline success (pull_request). وBrowser baseline لصقه المالك (run 41579137781): `49 refs, expected 49` و`BASELINE: PASS`. وCI على `13b355a` success، Confirmed بأمر `parmaga-ci` (run 41579197634، Verify lessons، Event push). والتحقق بعد الدمج: شجرة الدمج تساوي شجرة الفرع، و`changed_vs_base 76 A; 4 M;`، و`core_changed=0`، والبصمات الإحدى عشرة مطابقة، والدفتر 3171 سطرًا وبصمته `83df82880d570d80`، و`sitemap_locs=13`، وPASS لاثني عشر، و302 OK، وإعادة `all --in-place` للاثني عشر `t_repo=0`، والفرع حُذف محليًّا ومن الريموت، و`stale_refs=0`. وراجع المالك صفحات 4-2 الاثنتين والسبعين بعينه: «إجابة الأسئلة العشرة: أيوه.». ويُنقل (L4-2) حرفيًّا إلى ذيل الأرشيف.

العهدة: الأصول الـ69 من التزام العهدة `d76719899857b0d91aaf820f62f70d84aa20e430` في `parmaga-content` (69 ملفًا كلها `A`، وأبوه `d8c51fe`)، برسالة موافَق عليها طابقت قراءتها بـ`cat-file commit` بايتًا ببايت، وقُرئت منه بـ`cat-file blob` في أمر الكتابة (`assets_from_custody=69`، وبصمة قائمة الأصول `2445c4bef1d7668d`). وبعده `unpushed=18`، و`staged=0`، و`status_all=83` كلها لـ4-4. ولا دفع لـ`parmaga-content`.

التنفيذ: نشر أول في الفصل نفسه (`chapter-04`)، فتغيّر المفتاح `lesson` إلى `lesson-03`. بُني الـconfig بـ`~/parmaga-ref/r43_build.py` (235 سطرًا، بصمته `34bf94ce9a1aba38`)، المبني على `r42b_build.py` (`7c0d1e71717c928d`) وعلى قالب config 4-2، بمعايرة على اثني عشر config (`calib_format 12 / 12`). والقياس: 69 صفحة متصلة (page-001 … page-069)، والمجموع 1221098 بايت، وأكبر ملف 27740 في page-001. والتجربة الجافة في `/tmp/r43dry` بالأصفار وتاريخ 2026-11-03 (`originals_untouched=1`)، ثم أمر الكتابة على الفرع: الأصول من العهدة، والبناء بالأصفار طابق التجربة، وبالبصمة الحقيقية طابقها بعد استبدالها مرة في الـconfig ومرة في الـManifest، و`match 76 of 76`، و`raw_diff` الـconfig والـManifest وحدهما. وغيّرت الأداة السطر 147 في الرئيسة إلى رابط «4-3 — أساليب تقييم المواقع الإلكترونية»، وأضافت مدخل 4-3 إلى `sitemap.xml` فصارت مداخله 14. وعنوان الرئيسة «أساليب تقييم المواقع الإلكترونية» يخالف عنوان page-001 «طرق تقييم المواقع الإلكترونية» في كلمته الأولى، فبقي `displayTitleAr` مطابقًا للرئيسة بقاعدة README وبموافقة المالك.

التعثرات: لم يتوقف أي أمر في هذه الجلسة. وتوقع واحد خاطئ صُحّح قبل البناء: عُرض على المالك أن المنطقة السفلى 25 عنصر نص في 5 صفحات بقياس أمر القراءة الأول (البنود وحدها)، والقياس بطريقة `r42b` المعتمدة 26 عنصرًا في 6 صفحات، والزائد الرقم «3» وحده في page-035، فعُرض التصحيح ووافق عليه المالك. وقدّر التسليم ملف السياق بنحو 8513 بايتًا، والمقيس 8449.

README في الخطوة 4: تغيّر السطر 197 وحده (hunk واحد `-197 +197`، و`numstat` 1 1) بالنص المولَّد من `r43_build.py`: أُضيفت «و4-3» بعد «و4-2» في موضعي قائمة النشر الأول، وصارت «الاثني عشر الأولى» «الثلاثة عشر الأولى»، وبقي الملف 266 سطرًا بنهايات CRLF.

الأدلة (Confirmed locally): على الفرع قبل الالتزام: `python3 tools/verify_lesson.py .` «All checks passed for 13 publication candidate or candidates.»، و`Ran 302 tests` ثم `OK`، و`core_changed=0`، و`inv_vs_manifest=same`، و`patched_lines=2`، وإعادة `all --in-place` للثلاثة عشر `exit_fail=0 pass=13 already_patched_lines=26 t_repo=0 status_same=1`، و`numstat` README 1 1 و`index.html` 1 1 و`sitemap.xml` 3 0، و`diff_check=0`. وملف السياق 8449 بايتًا بهامش 7551 على سقف 16000. والدفتر بعد هذا العقد 3201 سطرًا بنهايات CRLF، و(L4-2) منقول حرفيًّا إلى ذيل الأرشيف في السطر 3173، وعناوين الأرشيف 46.

بصمات sha256 (Confirmed locally): `README.md` `c2d17a272a0b5d1ff3c1773f45ec39d6adefc67f264461070d583f888fc2ff94`، وconfig 4-3 `b9eb140a9090e0769c777bafd3e4f9fc7936200d2c8328d6bc5fc765426650da`، وManifest 4-3 `7df20207b498f4a52ffba7269b2ff4d788916386b9ea1a4535983f4ef60422c3`، وصفحة 4-3 `d77a933763e7c222fcf3a9350eed5737cedf3313d4fb99f269d2e77b6dac326a`، وسياق 4-3 `a4e8e34f37bc348b81f4a320baf86b1474b2e5995726f7d261e922ff8ecf920c`، و`tools/browser_baseline.py` `8a8ed0c98628906394cbfd634940edf5290d2861b6db88720840487a64858bd5`، والعارض `assets/js/lesson-viewer.js` `880510aca9a1cb12c7d468a5cf23462627e7ea822d796e79d851ba819e026278`، و`tests/test_install_promotion_contract.py` `4e33cc1ee2d94d4cd26466039a5cfb57fb98941ec1aad845c06264bb9d2c4de1`، و`tests/test_lesson_board_contract.py` `cecabb16c38fcb206f1a93f25741d77a658b8cce237068c38ce2372195d8b5c0`، و`index.html` `d8c5dbb1ce9352ac9c10ee39ac8700cae7aec3bcf0e7b7264ba5861a7b6df820`، و`sitemap.xml` `d74b3670369760e399df429d873a13bb66b19bf0ff8ea81fcf1335ff71292a87`. وتغيرت عن (L4-2): README و`index.html` و`sitemap.xml`، وملفات 4-3 الخمسة جديدة، ولم تتغير الأربعة الثابتة (`tools/browser_baseline.py` والعارض وملفا الاختبار) عمّا في (L4-2).

Unknown قائم: لا اختبار آلي يرى الحركة، فبوابة عين المالك شرط في كل درس. و marker يُحذف (9 عناصر). و filter يُحذف من 3 عناصر قيست في 1-3 القديم ولم يُعَد قياسها على أصوله الجديدة. وهوامش السياق على سقف 16000 (`ADR-0025`): 2-2 8745 بايتًا، و1-3 8087، و1-4 9227، و2-1 8943، و2-3 9852، و3-1 9996، و3-2 8979، و3-3 8634، و4-1 10128، و4-2 9072 بايتًا بهامش 6928، و4-3 8449 بايتًا بهامش 7551، وتقدير 4-4 نحو 11337. وتبسيط بناء الـconfig يمس ADR-0024. ووصف page-042 في 1-1 ضعيف. وأوصاف «تابع: » في 1-3 تتكرر نصًّا في صفحات متتالية، أكثرها «تابع: متى نحذر؟» في 7 صفحات، وفي 1-4 «تابع: قاموس المصطلحات» في 28 صفحة متتالية (page-008 … page-035)، وفي 2-1 «تابع: كيف يتفق غريبان على سر؟» في 6 صفحات متتالية (page-015 … page-020)، وفي 2-2 «تابع: من سور القلعة إلى انعدام الثقة» في 5 صفحات متتالية (page-027 … page-031)، وفي 2-3 «تابع: الخطر: ماذا نعالج أولًا؟» في 7 صفحات متتالية (page-022 … page-028)، وفي 3-3 «تابع: فريق الصفحة: HTML وCSS وJavaScript» في 8 صفحات متتالية (page-007 … page-014)، والنص الكامل في HTML. والشرط الميت `if (activeSaved)` باقٍ في `applyReduced` وقد يجمّد الصفحة إن تغيّر إعداد تقليل الحركة أثناء الكتابة، وفي `returnToFull` و`onReplay` و`startAnimation` بلا أثر مرصود. وBrowser baseline يقيس 1-1 وحده. ولا Structured Data في صفحات الدروس. و`pivotQuestionAr` لا يظهر في HTML أي درس بل في السياق والـManifest وحدهما، وهذا يمس SEO، وإصلاحه يمس الأداة ويحتاج «أيوه» صريحة. والخطوط قد تغيب على أندرويد. والسجلان التاريخيان في ADR-0005 وADR-0024. وبصمات README المسجلة في (R-L1-2) و(R-L1-3) و(R-L1-4) و(R-L2-1) و(R-L2-2) و(L2-3) و(L3-1) و(L3-2) و(L3-3) و(L4-1) و(C-1) و(L4-2) لم تعد صالحة لأن السطر 196 ثم السطر 197 تغيّرا. وبقية (L2-2). وأصول بقية دروس الترم الأول غير متتبعة (83 ملفًا في 4-4). والتزامات parmaga-content الثمانية عشر غير مدفوعة. وفي page-013 من 2-2 علامة اتجاه U+200F في أول البند «VPN: تقنية تبني نفقًا…»، بقيت كما وصلت بقرار المالك. وفي 2-3 ثلاثة بنود فيها العلامة & (page-004 وpage-006 وpage-016)، بقيت كما وصلت بموافقة المالك وتُهرَّب في HTML. وفي 3-1 علامة اتجاه U+200F في أول بندين: «YouTube وGmail…» في page-003، و«SQL: لغة…» في page-023، بقيتا كما وصلتا بقرار المالك. وفي 3-2 علامات اتجاه U+200F وU+200E في 27 بندًا في 16 صفحة (page-015 … page-040)، بقيت كما وصلت بقرار المالك. وفي 3-2 تزيد page-013 وpage-030 خطوط الشيفرة Consolas وCourier New وMenlo وmonospace (مثال URL ومثال JSON)، وسُجّل ذلك في الملاحظة 10 و`constraintsAr` بموافقة المالك، ولا يُعالَج بتعديل الأصول. وفي 3-3 علامة اتجاه U+200F في 29 بندًا في 14 صفحة (page-006 … page-039)، بقيت كما وصلت بقرار المالك، وهي في أول عنوان page-015 فتدخل أوصاف page-015 … page-020 و`structureSummaryAr`. وفي 3-3 16 بندًا فيها < أو > في 7 صفحات (page-010 … page-019) وبندان فيهما & («PAUSE & THINK» في page-003 وpage-009)، بقيت كما وصلت بموافقة المالك وتُهرَّب في HTML، ولم يُتحقق هل يذكر ADR-0024 K2 العلامتين < و> نصًّا. وفي 3-3 تزيد page-010 وpage-011 وpage-017 وpage-018 وpage-023 خطوط الشيفرة Consolas وCourier New وMenlo وmonospace (أمثلة الشيفرة)، وسُجّل ذلك في الملاحظة 10 و`constraintsAr` بموافقة المالك، ولا يُعالَج بتعديل الأصول. وحارس البقايا يطابق جزء النص، فاستُثنيت منه نصوص الدرس المقيسة (العنوانان وdisplayTitleEn والسؤال) في `r33_build.py` و`r41_build.py`. وفي 4-1 علامتا اتجاه U+200F وU+200E في بند واحد في page-007 («SNS (Social Networking Services): …»)، بقيتا كما وصلتا بقرار المالك، وليستا في أول عنوان. وفي 4-1 بند واحد فيه العلامة & («PAUSE & THINK» في page-002)، بقي كما وصل بموافقة المالك ويُهرَّب في HTML. وفي 4-1 عنصر نص واحد عند y = 1194 في page-022، سُجّل ولم يوقف النشر وراجعه المالك بعينه. وفي 4-2 علامات اتجاه U+200F أو U+200E في page-012 وpage-062، بقيت كما وصلت وراجعها المالك بعينه. وفي 4-2 العلامة & («PAUSE & THINK») في page-003 وpage-009 وpage-014 وpage-023 وpage-049 وpage-056، بقيت كما وصلت وتُهرَّب في HTML وراجعها المالك بعينه. وفي 4-2 نص في المنطقة السفلى في page-026 وpage-028، راجعه المالك بعينه على الحاسوب والجوال فظهر كاملًا. وفي 4-3 علامة اتجاه U+200F في أول 7 بنود في 6 صفحات (page-006 وpage-043 وpage-059 وpage-061 وpage-066، وبندان في page-067)، بقيت كما وصلت بقرار المالك، وليست في أول عنوان فلا تدخل الأوصاف ولا `structureSummaryAr`، وراجعها المالك بعينه. وفي 4-3 العلامة & («PAUSE & THINK») في page-011 وpage-043 وpage-050 وpage-054، بقيت كما وصلت وتُهرَّب في HTML وراجعها المالك بعينه. وفي 4-3 العلامة % في 15 بندًا في 6 صفحات (page-006 وpage-010 وpage-045 وpage-049 وpage-050 وpage-058)، بقيت كما وصلت بموافقة المالك، ولا تحتاج تهريبًا في HTML ولا جملة في الـconfig، وراجعها المالك بعينه. وفي 4-3 26 عنصر نص عند `y = 1188` أو دونه في 6 صفحات (page-005 وpage-010 وpage-017 وpage-035 وpage-062 وpage-067)، أعلاها 1234 في page-005، راجعها المالك بعينه على الحاسوب والجوال فظهرت كاملة. وفي 4-3 لا تزيد أي صفحة خطًّا على الخطوط الستة الأساسية. وصوت الكلام في المختبر غير مطلوب.

إذن المالك القائم: إذن كامل بالكتابة والالتزام والدفع على فرع متى اكتمل الدليل. ويبقى خارجه: فتح طلب الدمج ودمجه، وتوسيع النطاق بلا موافقة صريحة، وأي تحرير تحت حدّ الأرشيف إلا إلحاق العقد المنسوخ بذيله حرفيًّا، و`git branch -D`، و`--force`، وتعديل `tools/verify_lesson.py`.

الفرع: `publish/chapter-04-lesson-03` من `13b355a`، بالتزام واحد فيه 77 ملفًا: 73 `A` هي الأصول الـ69 والـconfig والـManifest والصفحة والسياق، و4 `M` هي README و`index.html` و`sitemap.xml` وهذا الدفتر. وعنوانه `publish(chapter-04/lesson-03): 69 SVG assets, manifest, context, lesson HTML, homepage link and sitemap entry; record contract (L4-3)`. ويفتح المالك الطلب ويدمجه بـ«Create a merge commit»، ورقم الطلب يُقرأ من عنوان التزام الدمج.

الخطوة التالية الواحدة: بعد دمج هذا الطلب والتحقق منه، النشر الأول للدرس 4-4 (عقد L4-4) بأصوله غير المتتبعة في `parmaga-content` (83 ملفًا، تُقاس)، وتقدير ملف سياقه نحو 11337 بايتًا على سقف 16000، وهو آخر دروس الترم الأول، ولا يُقترح قبل دمج 4-3 والتحقق منه.

شروط التوقف: HEAD لا ينحدر من دمج هذا الطلب، أو بصمة تخالف ما سبق، أو فشل يخالف 302 OK، أو wrote=True داخل المستودع، أو تغيُّر `git status` بإعادة `all`، أو `.py` جديد تحت `tools/`، أو خلط إصلاح العارض بنشر درس أو بإصلاح آخر، أو تعديل أصل SVG أو `parmaga-content`، أو تعديل العارض بلا عرض الفرق و«أيوه»، أو baseline على الطلب يخالف «49 refs, expected 49»، أو كتابة تحت حدّ الأرشيف غير إلحاق العقد.

### عقد التسليم النشط — 2026-11-03 (L4-4) — نشر الدرس 4-4 «عملية التحسين التكراري للمواقع» أول مرة بأصوله الـ83

كلمة المالك الحاكمة: «المشروع هو منصة لتعليم البرمجة فلا يصح أن يكون لدينا شيء يعيبنا أو يأخذ علينا من طرف خارجي وكلهم سيكونوا داخل هذا المجال»، و«نشر الدروس بالتوالي والتتابع … بطرق بسيطة ينفع تتكرر بلا أي أخطاء فيما بعد»، و«لك الإذن والاعتماد الكامل منى … طالما كان لديك أدلة تجعلك متأكد بنسبة 100%»، و«ما يعيبنا أيضًا … طريقة استخدامنا لنماذج الذكاء الاصطناعي بشكل مستقل».

كلام المالك نصًّا: مهمته (2026-11-03): «محتاج الخطوة التالية تكون نشر الدرس الرابع فى الوحدة الرابعة بنفس الطريقة التى اتبعناها». وخطته: «أنا ناوي أعيد نشر الدرس التانى فى الوحدة التانية فى الخطوة التالية مباشرة ثم الدروس بالتتابع إلى أن نصل إلى اخر درس ف الوحدة الرابعة والترم الأول عموما»، ونُفّذ منها 2-2 و2-3 و3-1 و3-2 و3-3 و4-1 و4-2 و4-3 و4-4. والسؤال الرئيسي بسطريه: «لماذا يُعد تحسين الموقع الإلكتروني عملية متكررة بدلًا من مهمة تُنجز مرة واحدة، وكيف تقرر الفرق ما الذي يجب تغييره؟» دخل `pivotQuestionAr` بعد حذف التسمية وعلامات الغامق، و«Why is improving a website a repeated loop rather than a one-time job, and how do teams decide what to change?» مسجَّل هنا وحده. ورده على الأسئلة العشر لـ4-4 (السؤال، والعنوان، وجدول الأوصاف، ورسالة العهدة، وأزواج README، والجمل المصوغة من القياس، والعلامة الخفية، والرموز، والمنطقة السفلى، وما يدخل الدفتر بعد العهدة)، والجمل الموافَق عليها محفوظة حرفيًّا في `~/parmaga-ref/r44_build.py` (بصمته `4d79c700eb78a127`، 243 سطرًا): «إجابة الأسئلة العشر: أيوه.». ورده على إثبات جملة 4-3 عن عناصر النص الخام في «Unknown قائم» دون تعديل 4-3 في هذا الطلب: «إجابة السؤال 11: أيوه.». ورده بعد مراجعة صفحات 4-4 الثلاث والثمانين بعينه: «إجابة الأسئلة العشر: أيوه.». وإذنه بكتابة هذا العقد والتزامه ودفعه: «لك الإذن والاعتماد الكامل منى وضعته بيدك طالما كان لديك أدلة تجعلك متأكد بنسبة 100% وهذا هو الدافع الذى دفعنى لمحادثتى معك».

حالة (L4-3): دُمج بطلب الدمج #103 في `54d16c97bdcebdd71d54df0ba735eba911c32ae6`، وأبواه `13b355a` و`3bfe226`، والتزامه الوحيد `3bfe2269fbbefa1e5739caaa8a6f2816194db43c` (77 ملفًا: 73 `A` و4 `M`، ومنها `index.html` و`sitemap.xml`). وفحوص الطلب: Gate A success، وBrowser baseline success (pull_request). وBrowser baseline لصقه المالك (run 41595837265): `49 refs, expected 49` و`BASELINE: PASS`. وCI على `54d16c9` success، Confirmed بأمر `parmaga-ci` (run 41596034657، Verify lessons، Event push). والتحقق بعد الدمج: شجرة الدمج تساوي شجرة الفرع، و`changed_vs_base 73 A; 4 M;`، و`core_changed=0`، والبصمات الإحدى عشرة وبصمات الأدوات الثماني مطابقة، والدفتر 3201 سطرًا وبصمته `f49b838b85270c5f`، و`sitemap_locs=14`، وPASS لثلاثة عشر، و302 OK، وإعادة `all --in-place` للثلاثة عشر `already_patched_lines=26 t_repo=0 status_same=1`، و`parmaga-content` لم يُمس، والفرع حُذف محليًّا ومن الريموت، و`stale_refs=0`. وراجع المالك صفحات 4-3 التسع والستين بعينه: «إجابة الأسئلة العشر: أيوه.». ويُنقل (L4-3) حرفيًّا إلى ذيل الأرشيف.

العهدة: الأصول الـ83 من التزام العهدة `c2acf455ab7ded61e32f21beae8cbad953df57a0` في `parmaga-content` (83 ملفًا كلها `A`، وأبوه `d767198`)، برسالة موافَق عليها طابقت قراءتها بـ`cat-file commit` بايتًا ببايت، وقُرئت منه بـ`cat-file blob` في أمر الكتابة (`assets_from_custody=83`، وبصمة قائمة الأصول `c76ce4df39bc20ea`، والمجموع 1331141 بايت). وبعده `unpushed=19`، و`staged=0`، و`status_all=0`. ولا دفع لـ`parmaga-content`.

التنفيذ: نشر أول في الفصل نفسه (`chapter-04`)، فتغيّر المفتاح `lesson` إلى `lesson-04`. بُني الـconfig بـ`~/parmaga-ref/r44_build.py` (243 سطرًا، بصمته `4d79c700eb78a127`)، المبني على `r43_build.py` (`34bf94ce9a1aba38`) وعلى قالب config 4-3، بمعايرة على ثلاثة عشر config (`calib_format 13 / 13`، `calib_en 13 / 13`). والقياس: 83 صفحة متصلة (page-001 … page-083)، والمجموع 1331141 بايت، وأكبر ملف 26003 في page-061، و746 بندًا، و11 عنوانًا رئيسيًّا و71 صفحة «تابع: ». والتجربة الجافة في `/tmp/r44dry` بالأصفار وتاريخ 2026-11-03 (`originals_untouched=1`)، ثم أمر الكتابة على الفرع: الأصول من العهدة، والبناء بالأصفار طابق التجربة، وبالبصمة الحقيقية طابقها بعد استبدالها مرة في الـconfig ومرة في الـManifest، و`match 90 of 90`، و`raw_diff` الـconfig والـManifest وحدهما. وغيّرت الأداة السطر 148 في الرئيسة إلى رابط «4-4 — عملية التحسين التكراري للمواقع»، وأضافت مدخل 4-4 إلى `sitemap.xml` فصارت مداخله 15. وعنوان الرئيسة «عملية التحسين التكراري للمواقع» ينقص كلمة «الإلكترونية» عن عنوان page-001 «عملية التحسين التكراري للمواقع الإلكترونية»، فبقي `displayTitleAr` مطابقًا للرئيسة بقاعدة README وبموافقة المالك.

التعثرات: لم يتوقف أي أمر في هذه الجلسة. وتوقع واحد خاطئ صُحّح بالقياس قبل الكتابة: قُدّر عدد عناصر النص الخام في 4-3 بـ668 في العرض على المالك، والمقيس في التجربة الجافة 670 منها 3 أرقام ترقيم منفردة، فسُجّل في «Unknown قائم» بموافقة المالك. وقدّر التسليم ملف السياق بنحو 11337 بايتًا، والمقيس 11341. وقدّر فرق README بـ+12، والمقيس +12.

README في الخطوة 4: تغيّر السطر 197 وحده (hunk واحد `-197 +197`، و`numstat` 1 1) بالنص المولَّد من `r44_build.py`: أُضيفت «و4-4» بعد «و4-3» في موضعي قائمة النشر الأول، وصارت «الثلاثة عشر الأولى» «الأربعة عشر الأولى»، وفرق البايتات +12، وبقي الملف 266 سطرًا بنهايات CRLF.

الأدلة (Confirmed locally): على الفرع قبل الالتزام: `python3 tools/verify_lesson.py .` «All checks passed for 14 publication candidate or candidates.»، و`Ran 302 tests` ثم `OK`، و`core_changed=0`، و`inv_vs_manifest=same`، و`patched_lines=2`، وإعادة `all --in-place` للأربعة عشر `exit_fail=0 pass=14 already_patched_lines=28 t_repo=0 status_same=1 unstaged=0`، و`numstat` README 1 1 و`index.html` 1 1 و`sitemap.xml` 3 0، و`diff_check=0`. وملف السياق 11341 بايتًا بهامش 4659 على سقف 16000. والدفتر بعد هذا العقد 3231 سطرًا بنهايات CRLF، و(L4-3) منقول حرفيًّا إلى ذيل الأرشيف في السطر 3203، وعناوين الأرشيف 47.

بصمات sha256 (Confirmed locally): `README.md` `c08a67440e4445d57b1aaab566fcd74d9e61f4fd140fc2ed227ebeeda7b5281e`، وconfig 4-4 `6b878b5a278100727e8f76a81552c1911c2787b74a8e7c4da31c3068c9479318`، وManifest 4-4 `46140405ddbb67274846f6e32bdcc7bed5441ef5af9cb7f1d305c2de89f7f0ca`، وصفحة 4-4 `cdefe28951499eb410fef285357e3d5b1ff89247406c011fbc89f48c0e3504bd`، وسياق 4-4 `e788a0206065f35aeb0b11d031e0a7f3d4e8cfdfa5b684ec1946bfd0f7016fc3`، و`tools/browser_baseline.py` `8a8ed0c98628906394cbfd634940edf5290d2861b6db88720840487a64858bd5`، والعارض `assets/js/lesson-viewer.js` `880510aca9a1cb12c7d468a5cf23462627e7ea822d796e79d851ba819e026278`، و`tests/test_install_promotion_contract.py` `4e33cc1ee2d94d4cd26466039a5cfb57fb98941ec1aad845c06264bb9d2c4de1`، و`tests/test_lesson_board_contract.py` `cecabb16c38fcb206f1a93f25741d77a658b8cce237068c38ce2372195d8b5c0`، و`index.html` `db764e44dd114a92770d8235608e0080245b3c6d84434eaffcd71afa70feb4a1`، و`sitemap.xml` `205c74532c41dec389c2a9c63e2a5139cf9518b774b20021805b0e18b481cb0f`. وتغيرت عن (L4-3): README و`index.html` و`sitemap.xml`، وملفات 4-4 الأربعة (الـconfig والـManifest والصفحة والسياق) جديدة، ولم تتغير الأربعة الثابتة (`tools/browser_baseline.py` والعارض وملفا الاختبار) عمّا في (L4-3).

Unknown قائم: لا اختبار آلي يرى الحركة، فبوابة عين المالك شرط في كل درس. و marker يُحذف (9 عناصر). و filter يُحذف من 3 عناصر قيست في 1-3 القديم ولم يُعَد قياسها على أصوله الجديدة. وهوامش السياق على سقف 16000 (`ADR-0025`): 2-2 8745 بايتًا، و1-3 8087، و1-4 9227، و2-1 8943، و2-3 9852، و3-1 9996، و3-2 8979، و3-3 8634، و4-1 10128، و4-2 9072 بايتًا بهامش 6928، و4-3 8449 بايتًا بهامش 7551، و4-4 11341 بايتًا بهامش 4659. وتبسيط بناء الـconfig يمس ADR-0024. ووصف page-042 في 1-1 ضعيف. وأوصاف «تابع: » في 1-3 تتكرر نصًّا في صفحات متتالية، أكثرها «تابع: متى نحذر؟» في 7 صفحات، وفي 1-4 «تابع: قاموس المصطلحات» في 28 صفحة متتالية (page-008 … page-035)، وفي 2-1 «تابع: كيف يتفق غريبان على سر؟» في 6 صفحات متتالية (page-015 … page-020)، وفي 2-2 «تابع: من سور القلعة إلى انعدام الثقة» في 5 صفحات متتالية (page-027 … page-031)، وفي 2-3 «تابع: الخطر: ماذا نعالج أولًا؟» في 7 صفحات متتالية (page-022 … page-028)، وفي 3-3 «تابع: فريق الصفحة: HTML وCSS وJavaScript» في 8 صفحات متتالية (page-007 … page-014)، والنص الكامل في HTML. والشرط الميت `if (activeSaved)` باقٍ في `applyReduced` وقد يجمّد الصفحة إن تغيّر إعداد تقليل الحركة أثناء الكتابة، وفي `returnToFull` و`onReplay` و`startAnimation` بلا أثر مرصود. وBrowser baseline يقيس 1-1 وحده. ولا Structured Data في صفحات الدروس. و`pivotQuestionAr` لا يظهر في HTML أي درس بل في السياق والـManifest وحدهما، وهذا يمس SEO، وإصلاحه يمس الأداة ويحتاج «أيوه» صريحة. والخطوط قد تغيب على أندرويد. والسجلان التاريخيان في ADR-0005 وADR-0024. وبصمات README المسجلة في (R-L1-2) و(R-L1-3) و(R-L1-4) و(R-L2-1) و(R-L2-2) و(L2-3) و(L3-1) و(L3-2) و(L3-3) و(L4-1) و(C-1) و(L4-2) و(L4-3) لم تعد صالحة لأن السطر 196 ثم السطر 197 تغيّرا. وبقية (L2-2). وأصول دروس الترم الأول الأربعة عشر كلها متتبعة في parmaga-content. والتزامات parmaga-content التسعة عشر غير مدفوعة. وفي page-013 من 2-2 علامة اتجاه U+200F في أول البند «VPN: تقنية تبني نفقًا…»، بقيت كما وصلت بقرار المالك. وفي 2-3 ثلاثة بنود فيها العلامة & (page-004 وpage-006 وpage-016)، بقيت كما وصلت بموافقة المالك وتُهرَّب في HTML. وفي 3-1 علامة اتجاه U+200F في أول بندين: «YouTube وGmail…» في page-003، و«SQL: لغة…» في page-023، بقيتا كما وصلتا بقرار المالك. وفي 3-2 علامات اتجاه U+200F وU+200E في 27 بندًا في 16 صفحة (page-015 … page-040)، بقيت كما وصلت بقرار المالك. وفي 3-2 تزيد page-013 وpage-030 خطوط الشيفرة Consolas وCourier New وMenlo وmonospace (مثال URL ومثال JSON)، وسُجّل ذلك في الملاحظة 10 و`constraintsAr` بموافقة المالك، ولا يُعالَج بتعديل الأصول. وفي 3-3 علامة اتجاه U+200F في 29 بندًا في 14 صفحة (page-006 … page-039)، بقيت كما وصلت بقرار المالك، وهي في أول عنوان page-015 فتدخل أوصاف page-015 … page-020 و`structureSummaryAr`. وفي 3-3 16 بندًا فيها < أو > في 7 صفحات (page-010 … page-019) وبندان فيهما & («PAUSE & THINK» في page-003 وpage-009)، بقيت كما وصلت بموافقة المالك وتُهرَّب في HTML، ولم يُتحقق هل يذكر ADR-0024 K2 العلامتين < و> نصًّا. وفي 3-3 تزيد page-010 وpage-011 وpage-017 وpage-018 وpage-023 خطوط الشيفرة Consolas وCourier New وMenlo وmonospace (أمثلة الشيفرة)، وسُجّل ذلك في الملاحظة 10 و`constraintsAr` بموافقة المالك، ولا يُعالَج بتعديل الأصول. وحارس البقايا يطابق جزء النص، فاستُثنيت منه نصوص الدرس المقيسة (العنوانان وdisplayTitleEn والسؤال) في `r33_build.py` و`r41_build.py`. وفي 4-1 علامتا اتجاه U+200F وU+200E في بند واحد في page-007 («SNS (Social Networking Services): …»)، بقيتا كما وصلتا بقرار المالك، وليستا في أول عنوان. وفي 4-1 بند واحد فيه العلامة & («PAUSE & THINK» في page-002)، بقي كما وصل بموافقة المالك ويُهرَّب في HTML. وفي 4-1 عنصر نص واحد عند y = 1194 في page-022، سُجّل ولم يوقف النشر وراجعه المالك بعينه. وفي 4-2 علامات اتجاه U+200F أو U+200E في page-012 وpage-062، بقيت كما وصلت وراجعها المالك بعينه. وفي 4-2 العلامة & («PAUSE & THINK») في page-003 وpage-009 وpage-014 وpage-023 وpage-049 وpage-056، بقيت كما وصلت وتُهرَّب في HTML وراجعها المالك بعينه. وفي 4-2 نص في المنطقة السفلى في page-026 وpage-028، راجعه المالك بعينه على الحاسوب والجوال فظهر كاملًا. وفي 4-3 علامة اتجاه U+200F في أول 7 بنود في 6 صفحات (page-006 وpage-043 وpage-059 وpage-061 وpage-066، وبندان في page-067)، بقيت كما وصلت بقرار المالك، وليست في أول عنوان فلا تدخل الأوصاف ولا `structureSummaryAr`، وراجعها المالك بعينه. وفي 4-3 العلامة & («PAUSE & THINK») في page-011 وpage-043 وpage-050 وpage-054، بقيت كما وصلت وتُهرَّب في HTML وراجعها المالك بعينه. وفي 4-3 العلامة % في 15 بندًا في 6 صفحات (page-006 وpage-010 وpage-045 وpage-049 وpage-050 وpage-058)، بقيت كما وصلت بموافقة المالك، ولا تحتاج تهريبًا في HTML ولا جملة في الـconfig، وراجعها المالك بعينه. وفي 4-3 26 عنصر نص عند `y = 1188` أو دونه في 6 صفحات (page-005 وpage-010 وpage-017 وpage-035 وpage-062 وpage-067)، أعلاها 1234 في page-005، راجعها المالك بعينه على الحاسوب والجوال فظهرت كاملة. وفي 4-3 لا تزيد أي صفحة خطًّا على الخطوط الستة الأساسية. وفي 4-4 علامة اتجاه U+200F واحدة في بند واحد في page-043، في وسط البند لا في أوله («بالإنجليزية: Every Detective …»)، بقيت كما وصلت بقرار المالك، وليست في عنوان فلا تدخل الأوصاف ولا `structureSummaryAr`، وراجعها المالك بعينه. وفي 4-4 العلامة & («PAUSE & THINK») في page-005 وpage-030، بقيت كما وصلت وتُهرَّب في HTML وراجعها المالك بعينه. وفي 4-4 العلامة % في 32 بندًا في 10 صفحات (page-009 وpage-010 وpage-018 وpage-019 وpage-020 وpage-021 وpage-026 وpage-033 وpage-069 وpage-080)، بقيت كما وصلت بموافقة المالك، ولا تحتاج تهريبًا في HTML ولا جملة في الـconfig، وراجعها المالك بعينه. وفي 4-4 26 عنصر نص عند `y = 1188` أو دونه في 6 صفحات (page-004 وpage-022 وpage-028 وpage-046 وpage-064 وpage-079)، أعلاها 1234 في page-022، راجعها المالك بعينه على الحاسوب والجوال فظهرت كاملة. وفي 4-4 لا تزيد أي صفحة خطًّا على الخطوط الستة الأساسية. وفي 4-4 «تابع: التفكير التصميمي: انظر بعين المستخدم» في 15 صفحة متتالية (page-036 … page-050)، والنص الكامل في HTML. وفي 4-3 تقول الملاحظة 13 إن مجموع عناصر النص 667 ولا بند ترقيم منفردًا، والقياس الخام 670 عنصرًا منها 3 أرقام ترقيم منفردة حذفتها قاعدة D7، فعدد البنود المنشورة 667 صحيح والجملة وحدها غير دقيقة، وتصحيحها إعادة نشر لـ4-3 لا تُخلط بنشر درس. وصوت الكلام في المختبر غير مطلوب.

إذن المالك القائم: إذن كامل بالكتابة والالتزام والدفع على فرع متى اكتمل الدليل. ويبقى خارجه: فتح طلب الدمج ودمجه، وتوسيع النطاق بلا موافقة صريحة، وأي تحرير تحت حدّ الأرشيف إلا إلحاق العقد المنسوخ بذيله حرفيًّا، و`git branch -D`، و`--force`، وتعديل `tools/verify_lesson.py`.

الفرع: `publish/chapter-04-lesson-04` من `54d16c9`، بالتزام واحد فيه 91 ملفًا: 87 `A` هي الأصول الـ83 والـconfig والـManifest والصفحة والسياق، و4 `M` هي README و`index.html` و`sitemap.xml` وهذا الدفتر. وعنوانه `publish(chapter-04/lesson-04): 83 SVG assets, manifest, context, lesson HTML, homepage link and sitemap entry; record contract (L4-4)`. ويفتح المالك الطلب ويدمجه بـ«Create a merge commit»، ورقم الطلب يُقرأ من عنوان التزام الدمج.

الخطوة التالية الواحدة: بعد دمج هذا الطلب والتحقق منه اكتملت خطة المالك بنشر دروس الترم الأول الأربعة عشر كلها، ولا خطوة مقررة بعده؛ يحددها المالك كتابةً.

شروط التوقف: HEAD لا ينحدر من دمج هذا الطلب، أو بصمة تخالف ما سبق، أو فشل يخالف 302 OK، أو wrote=True داخل المستودع، أو تغيُّر `git status` بإعادة `all`، أو `.py` جديد تحت `tools/`، أو خلط إصلاح العارض بنشر درس أو بإصلاح آخر، أو تعديل أصل SVG أو `parmaga-content`، أو تعديل العارض بلا عرض الفرق و«أيوه»، أو baseline على الطلب يخالف «49 refs, expected 49»، أو كتابة تحت حدّ الأرشيف غير إلحاق العقد.

### عقد التسليم النشط — 2026-11-17 (DOC-SYNC-1) — مزامنة الدفتر وREADME مع حالة ما بعد #106

النطاق والاعتماد: مزامنة هذا الدفتر وREADME.md فقط، بطلب المالك: «تمام جدا - دورنا دلوقتى نزامن الدفتر للوضع الحالى وكذلك ملف README  لأن هذا هو المهم». وإذنه نصًا: «لك الإذن والاعتماد الكامل منى وضعته بيدك طالما كان لديك أدلة تجعلك متأكد بنسبة 100% وهذا هو الدافع الذى دفعنى لمحادثتى معك». شمل النطاق المعروض نقل عقد L4-4 حرفيًا إلى ذيل الأرشيف دون أي تحرير آخر فيه؛ ولا يشمل تعديل البروتوكولات أو الموقع أو الأدوات أو الاختبارات.

baseline: main ومرجع origin/main المحلي متطابقان عند 64ac8495d8026d773b3292141ee7483d621c448d، وأبواه 0e223b663cc28861ad437cb3c0234adce1a9c8d7 و391bc830e65b671d617e5b0d85f1728ac5138ab3. الفرع المخصص لهذه المزامنة docs/sync-readme-evidence-ledger من هذا الرأس. المطابقة تخص المرجع المحلي، ولا تثبت اتصالًا آنيًا بالريموت. لا يعلن هذا العقد حالة التزامه أو دمجه عن نفسه.

حالة النشر: دمج #104 عند 0310ca91056085c97522715d5a40d48f2ad86a3d، وأبواه 54d16c97bdcebdd71d54df0ba735eba911c32ae6 و34357a42a5b4d902f5092b12469fa5ddea28ddd6، وفق git log main --first-parent -5 --format='%H%nparents: %P%nsubject: %s%n'. اكتمل نشر دروس الترم الأول الأربعة عشر؛ والجرد المحلي بأمر git ls-files -z يعرض 673 أصل SVG و14 صفحة درس و14 config و14 Manifest و14 ملف سياق. عُدّت عناصر s:url/s:loc في sitemap.xml ببايثون ElementTree فكانت 15؛ لا يثبت هذا فحص HTTP حيًا.

حالة #105: دمج 0e223b663cc28861ad437cb3c0234adce1a9c8d7، وأبواه 0310ca91056085c97522715d5a40d48f2ad86a3d و223abc662f5d44961c1e47b8130167f67997b50a. git diff --stat و--name-status بين الدمج وأبيه الأول أثبتا index.html وحده، 1 insertion و1 deletion؛ وgit diff --no-ext-diff --unified=2 مع -- index.html أثبت إضافة hidden إلى section#centers وحدها. المحتوى محفوظ؛ لا إظهار أو حذف دون طلب.

حالة #106: دمج 64ac8495d8026d773b3292141ee7483d621c448d، والتزام الفرع 391bc830e65b671d617e5b0d85f1728ac5138ab3. git diff --stat و--name-status عن الأب الأول أثبتا ملفين فقط: index.html وassets/css/parmaga.css، بإجمالي 326 insertion و27 deletion. لذلك لم يغيّر هذا الدمج الدروس أو أصولها أو إعداداتها أو أدواتها أو اختباراتها أو README أو هذا الدفتر.

الرئيسة: أثبت grep -n للبنية الحالية 14 بطاقة في أربع قوائم بمعاينات page-001.svg بأبعاد 1080×1350 وسؤال ظاهر وعنوان مخفي بصريًا؛ وأثبت sed -n '129,168p' index.html بنية الرابط وalt الفارغ، وsed -n '272,290p' index.html تسعة نصوص بلا روابط للترم الثاني وتنبيه عدم نشره والقسم المخفي. اعتماد ترتيب الخط Tahoma, Arial, Segoe UI, sans-serif وتصحيح «الويب» وعدم تعديل الإعدادات منقول من تسليم #106؛ لا يُقدَّم بوصفه قياسًا للخط الفعلي على الأجهزة أو مطابقة لكل displayTitleAr.

عقد الناشر: قُرئت الدالة بأمر sed -n '372,397p' tools/publish_lesson.py. _patch_root_html ينشئ رابطًا نصيًا لا بطاقة؛ وجود البداية الحرفية <a class="action-link" href="مسار الدرس"> يعيد already-patched دون إعادة بناء المحتوى، وغيابها وغياب النص البديل يعيد placeholder-not-found. لا تغيير لصياغة البداية دون مراجعة واعتماد. لم تُنفّذ إعادة all --in-place للأربعة عشر بعد #106 في هذه المزامنة؛ لا إثبات idempotency شامل جديد ولا تعديل للأداة.

مزامنة README: تحديث الحالة والخريطة والأعداد وشرح حدود الناشر والعرض، مع تمييز الأمثلة التاريخية وعدم تعديل ADR. نسخة README المقترحة 267 سطرًا بنهايات CRLF، وGit blob المحسوب قبل الكتابة بأمر git hash-object --path=README.md --stdin هو 81cff88cd8fc595bea87d05415982e4231a022af. هذا معرّف محتوى مقترح، وليس ادعاء بأن HEAD يحتويه بالفعل.

أدلة محلية قبل تعديل التوثيق — 2026-11-17، نفذها المالك وأرسل مخرجها داخل subshell مع export GIT_OPTIONAL_LOCKS=0 وexport PYTHONDONTWRITEBYTECODE=1: python3 tools/verify_lesson.py . أعطى All checks passed for 14 publication candidate or candidates. وRESULT: PASS (0 errors)؛ وpython3 -m unittest discover -s tests -p 'test_*.py' أعطى Ran 302 tests in 31.101s ثم OK. git -c core.whitespace=cr-at-eol diff --check بلا مخرج، وgit status --short --branch بعدهما لا يعرض تغييرات متتبعة. يلزم فحص حزمة التوثيق والتحقق منها بعد تطبيقها قبل الالتزام.

CI منقول لا مقيس هنا: وفق التسليم ومخرجات المالك، Browser baseline run 43966473815 أعطى 49 refs, expected 49 وBASELINE: PASS (0 blocking failures)، وهدفه الدرس 1-1 لا الرئيسة؛ وverify-lessons.yml على رأس دمج #106 نجح في run 43966685582 بأمر المالك parmaga-ci. الروابط https://github.com/amr-abd-elsalam/parmaga/actions/runs/43966473815 وhttps://github.com/amr-abd-elsalam/parmaga/actions/runs/43966685582 . لم يتصفح النموذج GitHub، ولا يُنسب له تحقق جديد من التشغيلين.

حدود العرض: محاذاة الحروف مع سطور الكراسة غير محسومة، ويجب إبقاء السطور ممتدة في الفراغات. لا إعادة للحل المرفوض الذي يرسم خلف النص وحده. لا مراجعة شاملة مثبتة لكل البطاقات والمقاسات والتكبير وقارئات الشاشة ولوحة المفاتيح وطباعة الرئيسة أو نسخة الإنتاج. توسيع النقر عبر action-link::after وحدّ تحديد النص منقولان من التسليم لا من اختبار جديد. سكربت home-lesson-cards.js التجريبي غير موجود وفق قياس Path.exists السابق في الجلسة؛ لا استعادته أو تنظيف تعليقاته تلقائيًا.

موروث L4-4 — الفقرة التالية محفوظة حرفيًا بعد هذا التمهيد كقيود وملاحظات تاريخية، وليست إعادة قياس لكل بنودها أو لحالة parmaga-content؛ وأي بصمة حية قديمة للرئيسة لا تحرس نسختها بعد #105 و#106: Unknown قائم: لا اختبار آلي يرى الحركة، فبوابة عين المالك شرط في كل درس. و marker يُحذف (9 عناصر). و filter يُحذف من 3 عناصر قيست في 1-3 القديم ولم يُعَد قياسها على أصوله الجديدة. وهوامش السياق على سقف 16000 (`ADR-0025`): 2-2 8745 بايتًا، و1-3 8087، و1-4 9227، و2-1 8943، و2-3 9852، و3-1 9996، و3-2 8979، و3-3 8634، و4-1 10128، و4-2 9072 بايتًا بهامش 6928، و4-3 8449 بايتًا بهامش 7551، و4-4 11341 بايتًا بهامش 4659. وتبسيط بناء الـconfig يمس ADR-0024. ووصف page-042 في 1-1 ضعيف. وأوصاف «تابع: » في 1-3 تتكرر نصًّا في صفحات متتالية، أكثرها «تابع: متى نحذر؟» في 7 صفحات، وفي 1-4 «تابع: قاموس المصطلحات» في 28 صفحة متتالية (page-008 … page-035)، وفي 2-1 «تابع: كيف يتفق غريبان على سر؟» في 6 صفحات متتالية (page-015 … page-020)، وفي 2-2 «تابع: من سور القلعة إلى انعدام الثقة» في 5 صفحات متتالية (page-027 … page-031)، وفي 2-3 «تابع: الخطر: ماذا نعالج أولًا؟» في 7 صفحات متتالية (page-022 … page-028)، وفي 3-3 «تابع: فريق الصفحة: HTML وCSS وJavaScript» في 8 صفحات متتالية (page-007 … page-014)، والنص الكامل في HTML. والشرط الميت `if (activeSaved)` باقٍ في `applyReduced` وقد يجمّد الصفحة إن تغيّر إعداد تقليل الحركة أثناء الكتابة، وفي `returnToFull` و`onReplay` و`startAnimation` بلا أثر مرصود. وBrowser baseline يقيس 1-1 وحده. ولا Structured Data في صفحات الدروس. و`pivotQuestionAr` لا يظهر في HTML أي درس بل في السياق والـManifest وحدهما، وهذا يمس SEO، وإصلاحه يمس الأداة ويحتاج «أيوه» صريحة. والخطوط قد تغيب على أندرويد. والسجلان التاريخيان في ADR-0005 وADR-0024. وبصمات README المسجلة في (R-L1-2) و(R-L1-3) و(R-L1-4) و(R-L2-1) و(R-L2-2) و(L2-3) و(L3-1) و(L3-2) و(L3-3) و(L4-1) و(C-1) و(L4-2) و(L4-3) لم تعد صالحة لأن السطر 196 ثم السطر 197 تغيّرا. وبقية (L2-2). وأصول دروس الترم الأول الأربعة عشر كلها متتبعة في parmaga-content. والتزامات parmaga-content التسعة عشر غير مدفوعة. وفي page-013 من 2-2 علامة اتجاه U+200F في أول البند «VPN: تقنية تبني نفقًا…»، بقيت كما وصلت بقرار المالك. وفي 2-3 ثلاثة بنود فيها العلامة & (page-004 وpage-006 وpage-016)، بقيت كما وصلت بموافقة المالك وتُهرَّب في HTML. وفي 3-1 علامة اتجاه U+200F في أول بندين: «YouTube وGmail…» في page-003، و«SQL: لغة…» في page-023، بقيتا كما وصلتا بقرار المالك. وفي 3-2 علامات اتجاه U+200F وU+200E في 27 بندًا في 16 صفحة (page-015 … page-040)، بقيت كما وصلت بقرار المالك. وفي 3-2 تزيد page-013 وpage-030 خطوط الشيفرة Consolas وCourier New وMenlo وmonospace (مثال URL ومثال JSON)، وسُجّل ذلك في الملاحظة 10 و`constraintsAr` بموافقة المالك، ولا يُعالَج بتعديل الأصول. وفي 3-3 علامة اتجاه U+200F في 29 بندًا في 14 صفحة (page-006 … page-039)، بقيت كما وصلت بقرار المالك، وهي في أول عنوان page-015 فتدخل أوصاف page-015 … page-020 و`structureSummaryAr`. وفي 3-3 16 بندًا فيها < أو > في 7 صفحات (page-010 … page-019) وبندان فيهما & («PAUSE & THINK» في page-003 وpage-009)، بقيت كما وصلت بموافقة المالك وتُهرَّب في HTML، ولم يُتحقق هل يذكر ADR-0024 K2 العلامتين < و> نصًّا. وفي 3-3 تزيد page-010 وpage-011 وpage-017 وpage-018 وpage-023 خطوط الشيفرة Consolas وCourier New وMenlo وmonospace (أمثلة الشيفرة)، وسُجّل ذلك في الملاحظة 10 و`constraintsAr` بموافقة المالك، ولا يُعالَج بتعديل الأصول. وحارس البقايا يطابق جزء النص، فاستُثنيت منه نصوص الدرس المقيسة (العنوانان وdisplayTitleEn والسؤال) في `r33_build.py` و`r41_build.py`. وفي 4-1 علامتا اتجاه U+200F وU+200E في بند واحد في page-007 («SNS (Social Networking Services): …»)، بقيتا كما وصلتا بقرار المالك، وليستا في أول عنوان. وفي 4-1 بند واحد فيه العلامة & («PAUSE & THINK» في page-002)، بقي كما وصل بموافقة المالك ويُهرَّب في HTML. وفي 4-1 عنصر نص واحد عند y = 1194 في page-022، سُجّل ولم يوقف النشر وراجعه المالك بعينه. وفي 4-2 علامات اتجاه U+200F أو U+200E في page-012 وpage-062، بقيت كما وصلت وراجعها المالك بعينه. وفي 4-2 العلامة & («PAUSE & THINK») في page-003 وpage-009 وpage-014 وpage-023 وpage-049 وpage-056، بقيت كما وصلت وتُهرَّب في HTML وراجعها المالك بعينه. وفي 4-2 نص في المنطقة السفلى في page-026 وpage-028، راجعه المالك بعينه على الحاسوب والجوال فظهر كاملًا. وفي 4-3 علامة اتجاه U+200F في أول 7 بنود في 6 صفحات (page-006 وpage-043 وpage-059 وpage-061 وpage-066، وبندان في page-067)، بقيت كما وصلت بقرار المالك، وليست في أول عنوان فلا تدخل الأوصاف ولا `structureSummaryAr`، وراجعها المالك بعينه. وفي 4-3 العلامة & («PAUSE & THINK») في page-011 وpage-043 وpage-050 وpage-054، بقيت كما وصلت وتُهرَّب في HTML وراجعها المالك بعينه. وفي 4-3 العلامة % في 15 بندًا في 6 صفحات (page-006 وpage-010 وpage-045 وpage-049 وpage-050 وpage-058)، بقيت كما وصلت بموافقة المالك، ولا تحتاج تهريبًا في HTML ولا جملة في الـconfig، وراجعها المالك بعينه. وفي 4-3 26 عنصر نص عند `y = 1188` أو دونه في 6 صفحات (page-005 وpage-010 وpage-017 وpage-035 وpage-062 وpage-067)، أعلاها 1234 في page-005، راجعها المالك بعينه على الحاسوب والجوال فظهرت كاملة. وفي 4-3 لا تزيد أي صفحة خطًّا على الخطوط الستة الأساسية. وفي 4-4 علامة اتجاه U+200F واحدة في بند واحد في page-043، في وسط البند لا في أوله («بالإنجليزية: Every Detective …»)، بقيت كما وصلت بقرار المالك، وليست في عنوان فلا تدخل الأوصاف ولا `structureSummaryAr`، وراجعها المالك بعينه. وفي 4-4 العلامة & («PAUSE & THINK») في page-005 وpage-030، بقيت كما وصلت وتُهرَّب في HTML وراجعها المالك بعينه. وفي 4-4 العلامة % في 32 بندًا في 10 صفحات (page-009 وpage-010 وpage-018 وpage-019 وpage-020 وpage-021 وpage-026 وpage-033 وpage-069 وpage-080)، بقيت كما وصلت بموافقة المالك، ولا تحتاج تهريبًا في HTML ولا جملة في الـconfig، وراجعها المالك بعينه. وفي 4-4 26 عنصر نص عند `y = 1188` أو دونه في 6 صفحات (page-004 وpage-022 وpage-028 وpage-046 وpage-064 وpage-079)، أعلاها 1234 في page-022، راجعها المالك بعينه على الحاسوب والجوال فظهرت كاملة. وفي 4-4 لا تزيد أي صفحة خطًّا على الخطوط الستة الأساسية. وفي 4-4 «تابع: التفكير التصميمي: انظر بعين المستخدم» في 15 صفحة متتالية (page-036 … page-050)، والنص الكامل في HTML. وفي 4-3 تقول الملاحظة 13 إن مجموع عناصر النص 667 ولا بند ترقيم منفردًا، والقياس الخام 670 عنصرًا منها 3 أرقام ترقيم منفردة حذفتها قاعدة D7، فعدد البنود المنشورة 667 صحيح والجملة وحدها غير دقيقة، وتصحيحها إعادة نشر لـ4-3 لا تُخلط بنشر درس. وصوت الكلام في المختبر غير مطلوب.

حماية الإنتاج والطباعة: لا تعديل في الموقع أو SVG أو الإعدادات أو أدوات النشر والتحقق أو الاختبارات أو ملفات البروتوكول أو parmaga-content. وفق التسليم، أُزيلت كتلة طباعة تجريبية مبكرة أعاقت ثلاثة اختبارات؛ لا تُضاف كتلة مبكرة ولا يُتحايل على عقد الاختبار. نجاح اختبارات المزامنة لا يثبت مراجعة بصرية للطباعة.

المنهج والتعثر: يتقدم ترتيب الرؤية على ترتيب السلطة القديم في مقدمة الدفتر، فصُحح ضمن هذا النطاق. نقل عقد L4-4 استثناء معتمد لهذه المزامنة من صياغات منع الكتابة العامة تحت حد الأرشيف، ولا يجيز تحرير نص تاريخي. توقف تجهيز أول قبل أي كتابة لأن FIND لشجرة courses في README احتوى مستوى إزاحة زائدًا؛ أظهر grep -n -B 1 -A 12 '^├── courses/' README.md المرساة الصحيحة، وبقيت البصمتان والحالة دون تغيير. صُححت المرساة، ولا يُتجاوز الحارس عند فشله. لا gh ولا تصفح GitHub ولا stage شامل.

الحالة المحفوظة: كان الملفان مطابقين لـHEAD قبل التعديل؛ README blob السابق 9fb909351567c109b9669e2ac5b28dd0bbe3a252 والدفتر blob السابق f28e96c1b0670524b85bd6eced4e2a8ba95df6d5. مجلدا tests/__pycache__/ وtools/__pycache__/ غير متتبعين وموجودان قبل العمل، فلا حذف ولا إضافة لهما. لم يُفحص parmaga-content في هذه المهمة. لا تُسجَّل بصمة حية للدفتر داخل العقد الذي يغيرها.

الخطوة التالية الواحدة وشروط التوقف: استكمال تحقق حزمة مزامنة هذين الملفين ومراجعتها ثم التزامها ودفعها ضمن النطاق المعتمد؛ فتح طلب الدمج ودمجه للمالك. بعد الدمج يُتحقق من الحالة، ولا مهمة منتج جديدة مقررة؛ يحددها المالك كتابةً. توقف عند تغيّر HEAD أو فشل حارس أو اختلاف غير متوقع أو تغير خارج الملفين، ولا تنظف الشجرة أو توسع النطاق تلقائيًا.

### عقد التسليم النشط — 2026-12-22 (RTL-1) — تطبيع SVG صفحات الدرس: سطر واحد لكل `<text>`، وبوابة نشر، وسجل عهدة

الطلب والاعتماد: طلب المالك، نقله إليه الوكيل، تنفيذ المعالجة على المشروع كاملًا بشرط ألّا تؤثر في شيء يعمل بشكل سليم، وبوقف النشر عند فشل أي شرط من شروط الإثبات. الصياغة منقولة عبر الوكيل لا مقتبسة من رسالة المالك مباشرة، ويُقرأ بذلك حدّها.

البلاغ الذي بدأ العمل: قارئ للمالك فتح `chapter-02/lesson-01` صفحة 2 على آيفون، فظهرت أسطر الفقرة العربية معكوسة الترتيب.

السبب المقيس: WebKit في iOS يحسم اتجاه النص على عنصر `<text>` كامل، فتُرسم أسطر الفقرة بترتيب معكوس، وChromium يرسم السطر بسطر فيبدو سليمًا، ولهذا لم يظهر في فحص سابق. وقيس ثلاثة متغيّرات في WebKit 17.4 عند 390 على كتلة العنوان نفسها: الأصل معكوس، والفصل لكل سطر صحيح، والفصل على `text-anchor="start"` وحده يترك العنوان معكوسًا. فالكتلة الموسّطة معطوبة كغيرها، والتطبيع يشمل كل محاذاة.

التنفيذ: `tools/normalize_rtl_svg.py` جديد (فصل الكتلة إلى `<text>` لكل سطر، و`y` يساوي `y` الأب زائد مجموع `dy`، ووراثة الخط والحجم والوزن والتعبئة والاتجاه والمحاذاة، وإبقاء المقاطع المشتركة في سطرها، وإسقاط `dy` و`dx` من أول مقطع، وCRLF محفوظة بايتًا بـ`newline=""`، ورفض الكتابة في الموضع)، و`tools/publish_lesson.py` يرفض بناء الـManifest لصفحة غير مطبَّعة، و`docs/ai/rtl-normalization.json` سجل العهدة، و`tests/test_normalize_rtl_svg.py`. طُبِّعت 649 صفحة من 673، والـ24 الباقية بايتاتها لم تتغيّر لأنها بلا كتلة RTL متعددة الأسطر. وأُعيد توليد 14 Manifest و14 ملف سياق عبر `all --in-place` لكل درس.

الأدلة (Confirmed locally): اختبارات المشروع 377 اختبارًا OK. و`verify_lesson.py .` أعطى PASS (0 errors) للأربعة عشر عبر `all --in-place`. و`build_sitemap.py --check` أعطى sitemap: OK (23 URLs, lastmod from git history). ومقارنة Chromium للشجرة كاملة: 48 صفحة تختلف عند 1080 بـ282963 بكسلًا، و48 عند 390 بـ50458، والمجموعة نفسها في العرضين، وصفر تغيّر ارتفاع، وأفضل محاذاة (0,0) في كل صفحة من -2 إلى +2 بكسل، وأقصى نصيب من شريط الصفحة 0.64% عند 1080 و0.88% عند 390. ومسح WebKit 17.4 عند 390 على 673 صفحة: 649 تتغيّر، وصفر تغيّر ارتفاع، وصفر إزاحة بكسل كامل، ولا صفحة كُسرت.

العهدة والتحقق الحي: بعد الدمج والنشر قُرئ الملفان المخدومان على المسار العادي بلا كسر كاش، فطابق كل منهما بصمة الـManifest: `chapter-02/lesson-01/page-002.svg` بـ`52efb926…` و`chapter-04/lesson-01/page-020.svg` بـ`e8b58c53…`، وأُعيد رسم الصفحة المخدومة في WebKit 17.4 عند 390 فقرأت الأسطر بترتيبها. والبصمتان قبل التطبيع `b14246c0…` و`479fcb0a…` محفوظتان في سجل العهدة.

الدمج والنشر: الفرع `fix/rtl-svg` بالالتزامات `191a76a` و`95f91de` و`fa41d45`، وطلب الدمج #181، ودمجه `5e9e772` وأبواه `d20d753` و`fa41d45`. والدفع المباشر إلى `main` مرفوض بقاعدة حماية الفرع، فالطريق هو الطلب.

الوثائق: خطوة 2 من «نشر درس جديد» في README تحمل التطبيع وقاعدته وبوابة النشر وسجل العهدة، بطلب الدمج #182 والالتزام `7eb4408` والدمج `fee24d2`. وصُححت أعداد README من 22 إلى 23 صفحة ومن ست إلى سبع صفحات مستوى بعد نشر صفحة الترم الثاني، بطلب الدمج #183 والالتزام `1365c32` والدمج `49f1528`. والقاعدة الحاكمة في `ADR-0027`، وهذا العقد يحيل إليه ولا يكرره.

Unknown قائم: لم يُختبر أي جهاز آيفون؛ الدليل بلاغ قارئ، وWebKit 17.4 عبر Playwright عند 390، وقياسات بكسلية. وPlaywright ليس iOS، فحسم سلوك إصدار iOS آخر يحتاج جهازًا. والتطبيع يغيّر تنعيم الحواف في Chromium على 48 صفحة، ويُقرأ ذلك ثمن إصلاح لا عيبًا، ولا يُدَّعى تطابق بكسل تام.

الخطوة التالية الواحدة وشروط التوقف: لا خطوة منتج مقررة في هذا النطاق؛ يحددها المالك كتابةً. التوقف عند تغيّر `main` فوق `49f1528` بلا مراجعة، أو فشل حارس، أو صفحة تُنشر بلا تطبيع، أو اختلاف بين الـManifest والقرص.

### عقد التسليم النشط — 2026-12-22 (SITE-1222) — سطح الموقع مساء 2026-12-22: صفحة الترم الثاني، والتذييل، وأشرطة الترمين، والعارض، وSEO، وتعديل ADR-0016 §7

النطاق والاعتماد: تسجيل ما نُفِّذ ونُشر في 2026-12-22 على سطح الموقع، بطلب المالك: «أيضا ملف الـ ledger». هذا العقد سجل أدلة لا إعادة تصميم: كل بند فيه التزامه وطلبه، وما لم يُتحقق منه في المستودع تُرك خارجًا.

البنود، كل بند بالتزامه وطلبه:
- صفحة الترم الثاني: `9862d4c` بطلب #173 ودمجه `0376a7f`، صفحة ترم بثلاث وحدات بلا وصلات ميتة، ودخلت `sitemap.xml`.
- الترم الثاني في صفحة الكورس كنص لا كوصلات: `6fd9a0a` بطلب #179 ودمجه `989ab99`.
- خط نشر درس الترم الثاني بلا تحرير يدوي: `e0f1c98` بطلب #175 ودمجه `fa7ee74`.
- التذييل `2026 ©` الاسم، والاسم بلون الموقع البني: `972059c` بطلب #166 ودمجه `655d685`.
- سنة التذييل 2027 وحارسها: `d5e814a` بطلب #171 ودمجه `428e1a1`، والقاعدة نفسها مسجلة في مقدمة هذا الدفتر عند السطرين 13 و15، فلا تُعاد هنا.
- أشرطة الترمين بمعالجة زر التذييل: `88a8daa` بطلب #174 ودمجه `be27d11`.
- العارض يخفي التذييل ما دام مفتوحًا: `fa704f8` بطلب #178 ودمجه `bb140a5`.
- صورة الإعلان بمقاس 1080w للجوال بدل 1536w: `a33cb7a` بطلب #177 ودمجه `4eb46df`.
- مسار التنقل في صفحة الشروط: `0062da6` بطلب #180 ودمجه `d20d753`.
- تصحيح سطر رمز الوحدة في صفحة الكورس إلى «الوحدة الأولى»: `8d97a04` بطلب #162.
- شريط المنهج تحت عنوان الدروس: `a421b3f` بطلب #169 ودمجه `ab3313a`.
- شكل رابط الكورس في الرئيسة: `f8a894d` بطلب #164 ودمجه `b9fc03e`.
- قسم «ما يحتاجه الدرس قبل نشره» في README: `e4237b3` بطلب #176 ودمجه `6603b5b`.
- `sitemap.xml` بـ`lastmod` حقيقي وقاعدة README: `01ea552` بطلب #165 ودمجه `a1721d1`.
- IndexNow من الخريطة بمفتاح في جذر المستودع: `8aa3bb8` بطلب #167 ودمجه `b7290d1`، وأضاف ملف المفتاح `2b4ddd3a1d174db31bfa02279b6b64b0.txt`.
- IndexNow يرسل الصفحات المتغيّرة لا الموقع كله: `01cebb3` بطلب #168 ودمجه `5cf6f45`.
- تعديل `ADR-0016` §7 بشأن `robots.txt`: `6e7a535` بطلب #170 ودمجه `de5f2b5`.

حدود هذا العقد: البنود أعلاه تُنسب إلى التزاماتها وعناوينها كما تُقرأ من `git log`، ولم يُعَد فحص كل فرق منها في هذه المهمة. وما لا يظهر في المستودع لم يُكتب. وحالة `parmaga-content` خارج هذا النطاق.

الخطوة التالية الواحدة وشروط التوقف: لا خطوة مقررة؛ يحددها المالك كتابةً. التوقف عند تغيّر `main` فوق `49f1528` بلا مراجعة، أو التزام في هذه القائمة لا يوجد في `git log`، أو اختلاف بين ما يُكتب وما يقيسه المستودع.


### عقد التسليم النشط — 2026-12-23 (BOARD-1223) — سطح البورد في شكله النهائي، وقاعدة lastmod، وقرارا IndexNow وSEO

النطاق والاعتماد: تسجيل الحالة الراهنة لسطح الموقع مساء 2026-12-23 بطلب المالك عبر الوكيل. لا كود ولا صفحة ولا أصل في هذا العقد؛ ما شُحن في الكود يُنسب إلى التزاماته أدناه، والمتغيّر بهذا العقد هو هذا الدفتر وحده.

سطح البورد النهائي: عمود واحد 56px بتسع أدوات 44px والإغلاق داخل العمود عند طرفه (#207، #208، #209 في `c5aa9033`)؛ والطيّ عاد بتبويب حافة 24×96 على الحافة الفيزيائية اليسرى بعد ست ثوانٍ خمول أو أول لمسة على القماش، ويُخفى ما دام الشريط خارجًا، ولمسة واحدة تعيده؛ واللوح زجاجي `rgba(253, 251, 242, .82)` مع `blur(18px) saturate(1.3)` وبديل `@supports not`؛ وزر إخفاء يدوي «إخفاء أدوات البورد» فوق الإغلاق يستدعي `setRail(false)` (#210 في `c30f4749`)؛ وتحت `max-height: 520px` تصير المجموعة شبكة عمودين لأن تسع أدوات 44px مع الإغلاق لا تدخل في 390px ارتفاعًا. وبهذا يسقط نصّ ADR-0021 التعديل 4 «أُلغي الطيّ كله» ويحلّ محله التعديل 5 مع تعديل ADR-0031 (#211 في `977e528b`).

قاعدة lastmod: لا يُكتب تاريخ لصفحة لم يتغيّر محتواها. `build_sitemap.py` يحيّد بصمة الورقة ثم يقارن أسطر الفرق كممجموعة، فإن كان التغيير بصمةً وحدها أخذت الصفحة تاريخ آخر التزام غيّر محتواها فعلًا؛ ويبقى تاريخ اليوم لصفحة جديدة بلا تاريخ، ولصفحة تغيّر محتواها الآن تغييرًا ليس بصمة. أُصلحت ثلاث صفحات كُتب لها 2026-12-23 بلا تغيير (#212 في `919956ce`)، وأُسِّست القاعدة عند كتابة التاريخ (#213 في `99d82030`) بعد أن مرّ الخطأ في CI لأن الفحص الصارم يتخطى نفسه في نسخة سطحية.

قرارا المالك، منقولان عبر الوكيل ولم أقِسهما بنفسي: **IndexNow** — تغيير SVG وحده ليس تغييرًا في الدرس، لأن تحت كل صورة تعليقها والتعليق هو النص الذي تفهرسه المحركات، فيبقى `index.html` إشارة `indexnow.py` الوحيدة، وهذا قرار لا فجوة؛ و**مسار SEO المقيس مغلق** — الصفحات الخمس عشرة دُقّقت، والإصلاحات الرخيصة عالية الأثر شُحنت، وإعادة هيكلة h2 وقعت، وتصدير الزحف عند المالك طابق الحالة المخدومة.

المقاس اليوم من الشجرة: 387 اختبارًا تمر (كانت 380 قبل اختبارات lastmod السبعة)؛ والمخدوم `parmaga.css?v=ced68116` و`lesson-board.js?v=1b661bc6` يطابقان بصمة الملفين محليًا؛ وعند 390×844 و360×640 اللوح 56×464 والإغلاق 422–466 بلا تمرير، وعند 390×390 صار 104×256 والإغلاق 214–258 بلا تمرير بعد أن كان 56×374 والإغلاق تحت الحافة مع فخ تمرير؛ والأهداف التسعة 44px في الحالات الثلاث؛ والتباين 5.58:1 للكحلي فوق أسوأ خلفية و4.71:1 للمعطّل، والمقيس حيًّا 6.65–8.51 و5.62–7.17.

Unknown قائم: القياس بمحاكاة مقاس وUA أندرويد في Chrome لا على جهاز حقيقي؛ ولا نسخة داكنة في الورقة فلم يكن لفحص «الثيمة الثانية» ثيمة؛ وقرارا IndexNow وSEO منقولان لا مقيسان هنا؛ والفحص الصارم لـlastmod لا يعمل في نسخة سطحية، فالحماية الآن عند كتابة التاريخ لا في الفحص.

الخطوة التالية الواحدة وشروط التوقف: لا خطوة منتج مقررة؛ يحددها المالك كتابةً. التوقف عند تغيّر `main` فوق `99d82030` بلا مراجعة، أو فشل حارس، أو تاريخ lastmod لا يسنده تغيير محتوى، أو تجاوز العقد 40 سطرًا أو بلوغ مخرَج القراءة 120 سطرًا.

### عقد التسليم النشط — 2026-12-24 (PWA-1224) — البنية المنظّمة والعناوين والسرد وعامل الخدمة، بالأرقام لا بالسرد
النطاق والاعتماد: تسجيل عمل 2026-12-23/24 بطلب المالك عبر الوكيل، بأرقام مقيسة لا سرد. الالتزامات: `084e412` (#236) و`e80ad09` (#237) و`9d09aa9` (#238) و`a29cc34` (#239) و`1d749b0` (#240) و`bf7c505` (#241) و`16dbab4` (#242) و`d664fa5` (#243) و`339806b` (#244). والحالة المقيسة عند كتابة هذا العقد: 413 اختبارًا تمر، و`schema: OK (23 pages)`، والبصمة المنشورة `2c38a057`.
1. البنية المنظّمة: أُزيل `Article` من صفحات الدروس فبقي `LearningResource`؛ والعنوان عربي و`alternateName` إنجليزي؛ والتواريخ ISO كاملة بإزاحة القاهرة محسوبة لكل تاريخ على حدة؛ والفتات على الدروس الأربعة عشر يطابق المسار المعروض وخمسة عناصر آخره بلا رابط؛ وصُححت صفحات الوحدات الأربع حيث كان الاسم في الترميز يخالف المعروض. الدليل: درس 1-1 يعطي عنصرين صالحين وصفر ملاحظات غير حرجة؛ والرئيسة تُبقي نقص `address` الاختياري بقصد لأن لا موقع معروض على الصفحة. وحارس بناء (`test_every_breadcrumb_matches_the_visible_trail`، 22 صفحة) يفشل إن خالف أي فتات ما يُعرض.

2. العناوين والأوصاف: «ثانية» صارت «تانية» في اسم المقرر على الدروس الأربعة عشر، لأن منافسًا يتصدّر خمسة استعلامات بعنوان مطابق إلا هذه الكلمة. و14 وصفًا بشكل الاستعلام يحمل مفاهيم الدرس، بين 123 و145 حرفًا، ولا وصف فارغ ولا مكرر، والمولّد يرفض ما تجاوز 155.

3. السرد: MP3 CBR 128 كيلوبت/ث صار AAC-LC أحادي 32 كيلوبت/ث عند 32 كيلوهرتز. مجموع الموقع 263.0 ميغابايت ← 128.9، أي خفض 51%؛ ودرس 1-1 باللغتين 37.8 ← 10.1 ميغابايت. ومزامنة الإبراز قيست 0.0 مللي ثانية في أربع نقاط. ومسار MP3 باقٍ كاحتياط `canPlayType`، وأُثبت بتعطيل AAC عمدًا.

4. عامل الخدمة: تسعة عيوب كشفها مراجعة مستقلة، وأُصلحت كلها. والثلاثة التي كانت تُبطِل الادعاء: فهرس السرد وخطّا الزمن لم يكونا يُخزَّنان أصلًا فكان الدرس صامتًا بلا اتصال و98 مقطعًا على الجهاز؛ وكاش باسم البناء كان يمحو كل درس منزَّل عند كل نشر؛ وطلب Range على صوت مخزَّن كان يُردّ 200 كاملًا فيعيد القفز من أوله. صار كاشان: قشرة لكل بناء تُمسح عند التنشيط، ومحتوى `parmaga-content-v1` يبقى؛ وRange يُعاد بناؤه 206 مع `Content-Range`. والدليل الحي على parmaga.com: القشرة 17 مدخلًا، والمحتوى 153 (98 صوتًا و49 SVG و3 JSON والفهرس وصفحة الدرس)، وطلب Range أعاد 1024 بايتًا بالحالة 206، والزيارة الثانية صفر طلب صوت من الشبكة.

تصحيح مؤرَّخ: قلت في تقرير عامل الخدمة إن اختبار الانقطاع الأول كان صحيحًا، ولم يكن: مرّ لأن صلاحية `max-age` في كاش HTTP لم تكن انتهت، وفهرس السرد وخطّا الزمن لم يكونا مخزَّنين. وأول نشر لكاشين يحذف الكاشات المدمجة القديمة مرة واحدة، فمن نزّل دروسًا بالنظام السابق يفقدها مرة واحدة ويعود إليه الدرس بزيارته؛ لا مسار ترحيل، وهذا يُقال في ملاحظة الإصدار.

Unknown قائم: لم يُختبَر هاتف حقيقي في أي مرحلة؛ وسلوك تخزين iOS Safari غير مقيس؛ وقياس الانقطاع الحاسم محلي بقتل الخادم، لأن حجب CDP يمرّر طلبات العامل فيُبطل الدليل. ونشر ثانٍ حقيقي نُفِّذ بعد كتابة أكثر هذا العقد: القشرة صارت `parmaga-shell-fdc28a39` وحدها وحُذفت `parmaga-shell-2c38a057`، وبقي `parmaga-content-v1` بـ153 مدخلًا، ومقطع مخزَّن قبل النشر أعاد 206 بـ`bytes 0-511/123177`.

الخطوة التالية الواحدة وشروط التوقف: نشر تغيير فعلي ثانٍ ثم قراءة أن `parmaga-content-v1` بقي بـ98 مقطعًا وأن قشرة البناء استُبدلت. التوقف عند تغيّر `main` فوق `339806b` بلا مراجعة، أو فشل حارس، أو صفحة تُنشر بلا تطبيع، أو اختلاف بين الكاش المقيس وما يقوله العامل، أو تجاوز المنطقة النشطة 119 سطرًا.

### عقد التسليم النشط — 2026-12-25 (DOC-1225) — التوثيق يلحق بما شُحن بعد #244: «مجانًا»، وعناوين الرسم وحارسه، والفتات، وكلفة الصوت
النطاق والاعتماد: توثيق فقط بطلب المالك عبر الوكيل، في `README.md` وهذا الدفتر وحدهما، بلا صفحة ولا أصل ولا كود. والالتزامات المقروءة: `928a5d0` (#245) و`8f06cc5` (#246) و`e304f44` (#247) و`9e82bd5` (#248) و`cfdb490` (#249) و`c55d5a2` (#250) و`5a22ee3` (#251) و`20ea4e9` (#252) و`93312f6` (#253). والحالة المقيسة عند كتابة هذا العقد: 417 اختبارًا تمر، و`verify_lesson` PASS (0 errors)، و`schema: OK (23 pages)`، و`sitemap: OK (23 URLs)`، وبصمة البناء المنشورة `fdc28a39` بلا تغيير.
1. التوثيق: #247 أعاد README إلى وصف الحالة الراهنة بأرقام مقيسة (ستة ملفات JavaScript، وتسع أدوات، وكتلة `@graph` واحدة لكل صفحة، و23 عنوانًا و23 وصفًا، و`check_schema.py`، وطريق اختبار الانقطاع بقتل الخادم)، و#248 أضاف أن تأجيل `ADR-0018` انقضى بـ`ADR-0033`. وصُحح في هذا العقد سطر كان يقرأ بند `ADR-0016` السابع حظرًا لملف `robots.txt` في المستودع: البند معدَّل في 2026-12-22 بقرار المالك، والملف موجود بسطر `Sitemap` وحده، وكتلة Cloudflare المُدارة تُضاف فوقه ولا تستبدله.

2. «مجانًا»: موضعان غير مرئيين في #249، هما `<title>` و`og:title` لصفحة الكورس (60 حرفًا) ووصف الرئيسة و`og:description` (141 حرفًا تحت سقف 155)؛ وموضعان مرئيان في #250، هما سطر الرئيسة المنتهي «… بكالوريا مجانًا.» ومدخل صفحة الكورس المنتهي «… والمنهج كله مجانًا، بدون حساب ولا تسجيل.»، والتخطيط قيس نفسه قبل وبعد (86/73px لسطر الرئيسة و190/109px للمدخل). ولا «مجانًا» في صفحة درس ولا في H1 ولا في التذييل؛ وصفحة الشروط كانت تحمله قبل ذلك في نص الترخيص.

3. العناوين والفتات: #251 ردّ 2-2 إلى «تصميم أمان الشبكات» كما يرسمها `page-001`، وكشف حارسًا جديدًا في `tools/verify_lesson.py` انحراف 1-4 و3-2 فطابقا رسمهما؛ و#252 ثبّت مستخرج نصّ الرسم بثلاث حالات (`<text>` و`<tspan>`، ورفض `<style>` و`<metadata><title>`)؛ و#253 جعل المقارنة مساواة لا احتواء، وردّ 4-2 و4-4 إلى رسمهما، ورفع سقف طول العنوان 88 ← 95 بقرار المالك. والفتات: 22 صفحة من 23 تحمله والرئيسة بلا فتات، والحارس `test_every_breadcrumb_matches_the_visible_trail` يفحص ما يحمل `hub-crumb` وحده ويشترط 22 على الأقل، فلا يوجب فتاتًا على كل صفحة؛ وهذا نصّ README الآن.

4. تصحيح مؤرَّخ على البند 3 من PWA-1224: الرقم 128.9 ميغابايت مجموع مقاطع AAC وحدها (135,109,308 بايت)، و263.0 مجموع مقاطع MP3 التي بقيت احتياطًا (275,821,589 بايت)، فالمستودع يحمل 391.9 ميغابايت من الصوت، والخفض 51% فيما ينزّله الزائر لا فيما يُخزَّن. وشجرة README وإجراء النشر صارا يذكران الامتدادين.

5. عامل الخدمة بعد #245: تعليق `sw.js` يعلن فقد الكاشات القديمة مرة واحدة، ونشر #245 رفع البصمة إلى `fdc28a39` في 26 ملفًا. و#249-#253 غيّرت صفحات وconfigs و`publish_lesson.py` ولم تلمس CSS ولا JS ولا `sw.js`، وبصمة البناء تُحسب من `parmaga.css` وسكربتات `assets/js` وجسم `sw.js` وحدها (`service_worker_build`)، فبقيت `fdc28a39` ولم تُنشأ قشرة جديدة بعدها.

Unknown قائم: لم يُعَد قياس الكاشين على النطاق بعد `fdc28a39`؛ وحدود العامل — سقف 60 ميغابايت بالإخراج الأقدم أولًا، وصفحة `/offline.html`، والتسجيل بالبصمة مع `updateViaCache: 'none'`، وسبب البصمة (Cloudflare يخزّن `/sw.js` أربع ساعات) — مسجَّلة من الكود و`ADR-0033` لا من قياس جديد. ولا هاتف حقيقي، وسلوك تخزين iOS Safari غير مقيس.

الخطوة التالية الواحدة وشروط التوقف: لا خطوة منتج مقررة؛ يحددها المالك كتابةً. والنشر الثاني الذي انتظره PWA-1224 وقع عند `fdc28a39` وقُرئ كاشه يومها، والمتبقي قياس الكاشين بعد نشر يغيّر القشرة (CSS أو JS أو `sw.js`) لا بعد نشر نصّ صفحة، لأن بصمة البناء لا تقرأ HTML الصفحات. التوقف عند تغيّر `main` فوق `93312f6` بلا مراجعة، أو فشل حارس، أو اختلاف بين الكاش المقيس وما يقوله العامل، أو تجاوز المنطقة النشطة 119 سطرًا.

### قرار مؤرَّخ — 2026-12-22 (SEO-1) — السنة الدراسية في العناوين، وثابت واحد لها

أقرّ المالك «2027» في العناوين، فصار للسنة مصدر واحد: `ACADEMIC_YEAR = "2027"` في `tools/publish_lesson.py`، يقرأه عنوان كل درس. وعنوان الرئيسة في `index.html` مكتوب بالسنة نفسها، ويحرس تطابقهما اختبار `SeoTitlesTests` في `tests/test_publish_lesson.py`، لأن صفحة مكتوبة بيد لا تقرأ ثابت بايثون وقت التقديم.

وحارس البناء `assert_academic_year()` يفشل إذا تأخر الثابت عن السنة الدراسية المحسوبة بحدّ 1 سبتمبر. وتاريخ الدوران 1 سبتمبر: يُحدَّث الثابت والسنة في `index.html` في التزام واحد، ويُقيَّد الدوران هنا بتاريخه.

وعنوان الرئيسة الآن «م. عمرو عبدالسلام — البرمجة والذكاء الاصطناعي ثانية بكالوريا 2027» (65 حرفًا). وعند نشر صفحة المنهج يعود إلى «م. عمرو عبدالسلام — البرمجة والذكاء الاصطناعي 2027» (50): صفحة المنهج تقود بالمادة، والرئيسة تقود بالاسم، فلا يتنافسان على استعلام واحد.

### تصحيح مؤرَّخ — 2026-12-22 (PAGES-1) — حالة بناء Pages تقول «فشل» عن كوميت نُشر

واجهة Pages تعيد `status: errored` و`error.message: "Page build failed"` مع `build_type: legacy` ومدة 0 ثانية لكوميتين نُشرا فعلًا: `7d0aaca` (دمج 151) و`89ba422` (دمج 150). وفي الوقت نفسه انتهت تشغيلات `pages build and deployment` للكوميتين `success`، وخطواتها build وdeploy وreport-build-status كلها خضراء، والمخدوم على parmaga.com هو البايتات الجديدة: نص alt الجديد في الرئيسية، وجملة طلب الإذن في `/terms/`.

فالمؤشر الذي يُسأل عادةً «هل وقع البناء» غير صادق في هذين الكوميتين. والقاعدة: المخدوم هو الحكم. تُقرأ صفحة مخدومة ويُقارن بايت منها بما في المستودع؛ فإن تطابق فقد وقع البناء ولو قال الحالة غير ذلك. ومن يرى `errored` بمدة 0 يقرأ هذه الفقرة قبل أن يطارد فشلًا غير موجود.

### تصحيح مؤرَّخ — 2026-12-22 (BASE-1) — قياس مراجع SVG يقيس المصادر الفريدة

`tools/browser_baseline.py` كان يقيس `M2 svg-refs-in-dom` بعدّ كل ورود لـ`page-NNN.svg` في الـDOM، ويقارنه بـ`declaredPageCount` من الـManifest. وصفحة الدرس تشير إلى `page-001.svg` مرتين: مرة في `<link rel="preload" as="image">` ومرة في `<img>`. فكان القياس يقرأ 50 مقابل 49 معلنة، ويفشل حاجبًا، على صفحة سليمة.

والأهم أنّ الفحص ظلّ أحمر على كل طلب سحب منذ 09:23 من هذا اليوم: اثنا عشر تشغيلًا متتاليًا، كلها فاشلة، قبل أن يلمس أحد الصفحات. وفحص أحمر لا يقرأه أحد هو الطريق الذي يمرّ منه فشل حقيقي بعد أسبوع.

والقياس الآن يعدّ المصادر الفريدة لا المراجع، والشرط بقي كما هو: 49 مصدرًا فريدًا مطلوبة، ونقص مصدر أو زيادة مصدر يُفشل. وأُثبت أنه ما زال يمسك الانحراف: على فرع مؤقت (PR 152، مغلق ومحذوف) حُوِّل مرجع الصفحة 14 في الدرس 1-1 إلى `page-013.svg`، فصار القياس `FAIL 48 unique sources, expected 49` حاجبًا، ثم أُعيد المرجع. وعلى PR 151 نفسه: `PASS 49 unique sources, expected 49`.

### تصحيح مؤرَّخ — 2026-12-22 (AUD-2) — `data-audio-base` يكتبها الناشر

(AUD-1) قال إن `tools/publish_lesson.py` لا يكتب سمة `data-audio-base` في أي مسار وأنها تُكتب بيد. وهذا غير صحيح: `build_html` تحسب المسار من وجود `assets/lessons/<lesson>/audio/manifest.json` وتستبدل `{{AUDIO_BASE}}` في القالب، فالصفحة تخرج بالسمة مضبوطة وحدها.

والفشل الذي حذّرت منه (AUD-1) قائم، لكن سببه آخر: إضافة الصوت بلا إعادة توليد تُبقي السمة فارغة، فيعرض العارض «لا يوجد شرح مسجل لهذا الدرس» بلا خطأ في الـconsole وبلا طلب 404. والدليل: إعادة توليد الدروس الأربعة عشر في هذا اليوم أعطت أربع عشرة صفحة بسمة غير فارغة، بلا تحرير يدوي لأي منها. ونصّ (AUD-1) يبقى كما كُتب، والصحّة هنا، و`README.md` صُحح في موضعه في الخطوة الثامنة من «نشر درس جديد».

### سجل — 2026-12-22 (DAY-1) — ثمانية طلبات مدموجة، وتحقّق حي لكل درس، وثلاثة قياسات صحّحت نفسها

سجل اليوم بترتيبه، ولكل حدث ما قُرِّر فيه ولماذا وما تغيّر به. والمنطقة النشطة أدناه تحمل بلوكات اليوم المفردة، وهذا البلوك يجمعها في سياقها الزمني.

**4-3 صفحة 1، الكلمة الأولى في اللافتة.** بأمر المالك نُقلت «طرق» إلى «أساليب» في رسم page-001 ليطابق عنوان الدرس المستخدم في الرئيسة والـconfig والـManifest، وهو الاختلاف الذي أثبته عقد (L4-3) في الأرشيف يومها بموافقة المالك. عُدّل عنصر نص واحد، ثم أُعيد التوليد فتبدّلت خمسة مواضع في الصفحة وسطر في السياق، وصُحّحت جملتان في الـconfig والـManifest صارتا باطلتين. ثم كان قرار المالك في مسألة العهدة: الصفحة الصحيحة تسبق حداثة بصمة الأرشيف، فيُسجَّل الانحراف ولا يُدفع إلى `parmaga-content` ولا تُكتب بصمة لا نستطيع حسابها. دُمج في `e463e94f` (الطلب #139)، وبصمة الأصل المخدومة طابقت الشجرة.

**4-2 صفحة 71، دورة الخمس خطوات.** كانت الصفحة تسرد أربعًا من خمس علّمتها صفحة 49. أمر المالك بإضافة «نظّم» في السطرين العربي والإنجليزي، وأُعيد قص المقطعين، فتبدّلت مدة صفحة 71 وحدها في اللغتين وبقيت أعداد المقاطع كما هي (289 عربية و253 إنجليزية). دُمج في `8392c0a4` (الطلب #138). والبقايا صفر في اللغتين على 72 صفحة، والاتصال تام، ولا زوج يتيم. وقبل ذلك كان قياسي الأول للأزواج يعدّ المقاطع مقابل بنود النص فأعطى أربعين صفحة «يتيمة»؛ والقياس الصحيح اقتران المقطع بخط الزمن لا عدد بنود النص، وهو ما اعتمد بعد ذلك.

**3-1 و3-2، الكلمة في العنوان.** صدر التكليف بافتراض أن رسمي page-001 في الدرسين يحملان الكلمة الخاطئة. وبالقياس لم يكن أي ملف SVG في المستودع يحملها: الرسمان كانا يكتبان «الويب» صحيحًا، والخطأ في `displayTitleAr` وحده ومنه انتشر إلى خمسة مواضع في كل صفحة وإلى ملفي السياق. فتغيّر نطاق العمل: لا أصل عُدّل، ولا بصمة أصل ولا بصمة عهدة تحرّكت، وصُحّح النص في الـconfig والـManifest ثم أُعيد التوليد. وأُضيف إلى ADR-0017 سطر تعديل مؤرَّخ يترك نصّه الأصلي قائمًا ويسمّي الإصلاح والتزامه. دُمج في `28389074` (الطلب #140).

**إذن الأصول.** بعد أن عُدّل أصل واحد في اليوم، صار الإذن في الدفتر يقرأ كحظر. فقُيِّد في (P-1): الأصل ليس محرَّمًا ولا مباحًا، وكل تعديل بكلمة المالك لذلك التعديل ثم يُسجَّل ببصمته وانحراف عهدته، ولا بصمة تُخترع ولا دفع إلى `parmaga-content`. دُمج في `fa76e9f7` (الطلب #141).

**4-3 الصوت.** استُوردت المقاطع الـ138 مع خطي الزمن وملف الفهرس: 276 مقطعًا عربيًّا في 26:42.08 و267 إنجليزيًّا في 25:35.52، وبقايا صفر واتصال تام ولا زوج يتيم. وعند التشغيل المحلي ظهر أن العارض لا يعرض الشرح إلا إذا حمل عنصر التحكم سمة `data-audio-base` غير فارغة، وأن `tools/publish_lesson.py` لا يكتبها في أي مسار، وأن غيابها فشل صامت برسالة «لا يوجد شرح مسجل لهذا الدرس» بلا خطأ في الـconsole. فقُيِّدت السمة في صفحة الدرس ودُمج في `b0de01e4` (الطلب #142)، ثم قُيِّد الشرط في (AUD-1) ودُمج في `738afdfc` (الطلب #143).

**1-3، لافتة الغلاف.** كان الرسم يكتب «الدرس ‎3-1‎» ولافتته الإنجليزية «Lesson 1-3» ومحتواه درس 1-3. رُفع الحظر عن هذا الملف وحده، وعُدّل عنصر نص واحد بحجم ملف ثابت، ثم أُضيف عقد (T1-3-1) بانحراف العهدة قبل الدمج، ودُمج في `e314bdc4` (الطلب #123). ولم يُقبل التحقق الحي على قراءة متجاوزة للكاش: الرابط العادي ظلّ يخدم النسخة القديمة خمس عشرة دقيقة بعد الدمج، فانتُظر انتهاء مدخل الحافة ثم قُرئت البصمة واللافتة.

**حادثة تشغيل.** حُذف فرع الطلب #143 قبل تأكيد دمجها، فأُغلق الطلب تلقائيًّا بزوال الفرع، فأُعيد الفرع على الالتزام نفسه وأُعيد فتح الطلب ثم دُمج بلا تغيير في المحتوى. والقاعدة التي تُقرأ من الحادثة: الفرع يُحذف بعد تأكيد الدمج لا معه.

**التحقق الحي.** كل درس من الأربعة عشر تحقّق على صفحته المخدومة في هذا اليوم أو قبله: بصمة الأصل المخدومة مقابل الشجرة، ولقطة أو تشغيل فعلي. وفي هذا اليوم جرى ذلك لـ4-3 (لافتة الصفحة الأولى)، و4-2 (صفحة 71، بما فيها تشغيل فعلي وطلب Range)، و3-1 و3-2 (العنوان ووصف الصفحة وog:title)، و1-3 (لافتة الغلاف بعد انتهاء مدخل الحافة).

**قرار على حدود الدفتر نفسه.** طُلب في هذا اليوم أن يبقى الدفتر تاريخًا كاملًا للمشروع لا ملخّص حالة: لا يُحذف منه شيء، ولا يغيب عنه حدث، والتصحيح يُضاف مؤرَّخًا تحت النص القديم، والتعارضات تبقى مع سطر يسمّي أيّها راهن. وعليه كُتب هذا البلوك و(STALE-1) و(MEAS-1) أدناه، وضُمّ سلوك حافة Cloudflare إلى (AUD-1) ودُمج في `718b95e5` (الطلب #144).

### قياس — 2026-12-22 (MEAS-1) — ما قِيس في هذا اليوم بالأرقام

قِيس في هذا اليوم ومصدره المستودع نفسه: أربعة عشر درسًا منشورًا في الترم الأول، مجموع صفحاتها 673 صفحة SVG؛ والشرح المسجل قائم في الأربعة عشر كلها بمجموع 1346 ملف mp3 (673 عربية و673 إنجليزية) وحجم ظاهري 275,821,589 بايت، ولكل درس خطا زمن وملف فهرس صوت؛ و`python3 -m unittest discover -s tests -p 'test_*.py'` يعطي «Ran 343 tests» ثم `OK`؛ و`python3 tools/verify_lesson.py .` يعطي «All checks passed for 14 publication candidate or candidates» ثم PASS بلا أخطاء؛ و`README.md` 269 سطرًا؛ وهذا الدفتر 3387 سطرًا قبل بلوكات هذا اليوم. وBrowser baseline يقيس 1-1 وحده، مثبَّتًا في `tools/browser_baseline.py`، ولا يقيس بقية الدروس.

وتُقرأ هذه الأرقام بتاريخها: كل رقم في العقود تحت سطر حدّ الأرشيف صحيح في تاريخ عقده لا في هذا التاريخ، و(MEAS-1) هو ما قِيس في 2026-12-22.

### تصحيح مؤرَّخ — 2026-12-22 (STALE-1) — ما صار غير صحيح في نصّه، بلا حذف حرف

البنود مرتَّبة بحسب الضرر لو بقي البند على حاله. ولا يُعدَّل نصّ تحتهذا البلوك: التصحيح يقف هنا ويسمّي ما يصحّحه.

1. §10 «عقد التسليم النشط»: بلوكات «دفتر التسليم» الممتلئة هناك كل واحد منها يصف مرحلته بحالة «In Progress» ويكتب «المرحلة الحالية» ورقم طلب دمج مفتوح، وآخرها سبتمبر 2026، والطلب الذي يذكره مدموج منذ ذلك الحين. الصحيح الآن: لا مرحلة مفتوحة ولا طلب مفتوح، والعمل الجاري نشر الدروس. القارئ الذي يبني على «المرحلة الحالية: 6.2 … وPR #13 مفتوح غير مدموج» يبني على سبتمبر.

2. §2 «Baseline الحالي»: سلسلة البيزلاين تنتهي في سبتمبر عند مراحل 7.x، وفيها سطور «Current approved phase» متعددة متناقضة، منها «Phase 7.2 … In Progress — … التنفيذ غير مأذون» بينما سطور لاحقة في القسم نفسه تقول Closed. الصحيح الآن: لا مرحلة مفتوحة، ورأس المستودع `718b95e5` في 2026-12-22 لا آخر سطر في §2.

3. سطور «إذن المالك القائم» و«شروط التوقف» داخل عقود الأرشيف (31 و56 سطرًا): كل واحد منها يخصّ عقده، وكثيرها يجعل «تعديل أصل SVG» أو «تحرير تحت حدّ الأرشيف» شرط توقف. الصحيح الآن: (P-1) — الأصل ليس محرَّمًا ولا مباحًا، وكل تعديل بكلمة المالك لذلك التعديل ثم يُسجَّل بانحراف عهدته. والأرشيف ما زال مغلقًا.

4. أرقام المجموعة في العقود القديمة: «302 tests» في ثلاثة عشر موضعًا، و«305 tests» في موضعين، و287 في عقد أقدم. كل رقم صحيح في تاريخه. المقاس اليوم 343 اختبارًا ثم `OK`.

5. «السطر 197» و«266 سطرًا» في عقود README: `README.md` اليوم 269 سطرًا، فمرجع رقم السطر لم يبق دقيقًا. القاعدة تُقرأ من نص README لا من رقم سطره.

6. «أصول بقية دروس الترم الأول غير متتبعة» وما يشبهه: آخر درس نُشر 2026-11-03، والأربعة عشر كلها منشورة، وصفحاتها 673. فلا درس منشور غير متتبَّع، وغير المتتبَّع هو ما لم يُنشر بعد.

7. «Browser baseline يقيس 1-1 وحده»: صحيح كما هو ولم يتغير نطاقه. يُقيَّد هنا لأنه يتكرر أربع عشرة مرة، ولا يعني أن بقية الدروس مقيسة.

8. الخطوة التالية في (T4-3-1) وفي (T3-WEB-1) في هذه المنطقة: الأولى كانت تنتظر كلمة المالك في مسألة العهدة، وقالها: يُسجَّل الانحراف ولا يُمَسّ الأرشيف ولا يُدفع إلى `parmaga-content`. والثانية كانت تنتظر التحقق الحي بعد الدمج، وقد جرى: بصمة page-001 المخدومة تساوي الشجرة، واللافتة تقرأ «أساليب».

9. ما لم يكن مقيَّدًا في الدفتر أصلًا: الشرح المسجل كله (أربعة عشر درسًا، 1346 مقطعًا)، ومسار إضافة الصوت وفحوصه، وسمة `data-audio-base` (AUD-1)، وسلوك حافة Cloudflare مع أصول الدروس (AUD-1)، وخط أنابيب النشر الحالي بأدواته. سُجّل ما سُجّل منها اليوم في (AUD-1) وفي (MEAS-1) وفوق هذا البلوك.
