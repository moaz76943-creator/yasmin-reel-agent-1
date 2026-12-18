# تقييم المرجع الهندسي المشترك (4 صفحات) — agent-1 فقط بقسوة
ملف مشترك بين المشروعين؛ بنود Deep Focus (fastlane/Play/X/WeasyPrint/ASO/مجتمعات) لا تدخل الريلزات. النجوم/التواريخ UNKNOWN حتى فحص آلي؛ فحصنا thorvg حيًا: 1966 نجمة، MIT، آخر دفع 2026-12-17 (tools/gh_repo_audit.py منفذ ومختبر).
## ص1 ثغرات حرجة
1 تباين كابشن إطار فعلي: منفذ سابقًا caption_frame_contrast WCAG≥7 (أشد من 4.5 المقترحة).
2 فخ espeak-ng في Matcha: منفذ الآن audio/grapheme_guard.py — حظر phonemizer/espeak، عربي مشكّل grapheme فقط، فشل مغلق.
3 كشف روبوتي DSP: منفذ الآن audio/dsp_robotic_gate.py (numpy+scipy مثبتة) flatness 3-8kHz+jitter+shimmer+ZCR+HNR proxy؛ يرفض فقط، السماع NOT_EVALUATED. كشف الاختبار معايرة flatness بلا طاقة نطاق وأُصلحت جذريًا.
4 skia-canvas: مجربة سابقًا في الشركة (86، LIBRARIES) لكن غير مثبتة في بيئة هذا المستودع بقياس import؛ لا اعتماد هنا حتى تثبيت نظيف وقياس.
5 fastlane/Play: agent-2 فقط، مرفوض نقلها.
## ص2 مكتبات جديدة
كلها مرشحات لا اعتمادات. غير مثبتة هنا بقياس import فعلي: webrtcvad/RNNoise/thorvg/OpenTimelineIO/libvmaf/datasketch/num2words/sharp/Syft/OSV/wn. num2words LGPL-2.1 مشروط ولا حاجة (lexicon يحوّل الأرقام). لا اعتماد على الورق؛ تجربة 15د عند تثبيت نظيف الحقوق لكل طبقة.
## ص3 مهارات وبوتات
منفذ: playbooks/ أربعة ملفات ≤80 سطرًا بأربع خانات؛ tests/regression_fixtures/golden_errors.json متحف أخطاء ذهبي؛ docs/CPU_BENCHMARKS_SHARE.md بطاقة 10 أسطر عبر المالك. حلقة بوتات مغلقة وسجل حي منفذان سابقًا (bot_ledger).
## ص4 بحث دوري وخريطة قرار
مقبول منهجيًا: رادار عنق زجاجة فقط، تراجع تكيفي عند BLOCKED_ON_OWNER (منفذ سابقًا capacity)، gh_repo_audit منفذ. تجميد خانات وSCALING_FROZEN وENABLE_SFX=False قائمة. قرارا المالك (SFX/توسع قبل إثبات) لم يُحسما فلا تغيير.
## اختبار
tests/test_consultation_shared.py 7/7؛ مع 670 ودروس DeepFocus ‏23/23. secret_scan نظيف.
