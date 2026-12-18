# Yasmin Reel Agent 1

منظومة إنتاج ريلزات عربية 1080x1920 وكاروسيل 1080x1350 وبوسترات 1080x1080،
مفتوحة المصدر ومجانية، بلا موسيقى خلفية وبلا نشر تلقائي قبل اعتماد المالك.

## التشغيل السريع (اختبار محلي)
```bash
python3 -m yasmin_reels.pipeline --demo --out output/demo
python3 tools/qa_gate.py output/demo/reel.mp4 --script output/demo/script.txt
python3 tools/secret_scan.py .
python3 -m pytest tests -q   # أو: python3 -m unittest discover tests
```
المتطلبات الأساسية: Python 3.11+ وFFmpeg. الرندر الاحتياطي الحتمي يستخدم Pillow
مع Raqm لتشكيل العربية RTL. محرك HTML الأساسي: HyperFrames (Apache-2.0) أو
Playwright + GSAP/CSS + FFmpeg عند توفرهما؛ القوالب في `templates/`.

## القواعد
- هوك 0–2ث، تغيير بصري كل 2.5–3.5ث، مناطق آمنة: أعلى 14% وأسفل 22% والجانب الأيمن.
- صوت -14 LUFS، كابشن كلمة-كلمة RTL، ممنوع ffmpeg drawtext للعربية.
- لا موسيقى؛ SFX غير موسيقي CC0 فقط. محتوى عائلي آمن.
- محظور: Remotion وXTTS-v2 وFLUX.2-dev وFish Audio وأي API صور غير مستقر.
- تعارض موثق: Piper/Tiny Voca محظوران بقواعد A5 عند المالك، فهما معطلان
  افتراضيًا في موجه الصوت رغم ذكرهما خيار CPU، حتى يحسم المالك التعارض.
- لا نشر إلا بعد اعتماد المالك (بوت تلغرام) أو AUTOPILOT صريح من البيئة.

انظر `docs/LICENSES.md` لحالة تراخيص كل طبقة، و`docs/ARCHITECTURE.md` للبنية.
