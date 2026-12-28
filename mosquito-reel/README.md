# البعوض لما يشوفنا مستانسين بالجو

مشروع Remotion لريل أنمي 1080×1920، مدته 39.6 ثانية.

- `PROMPTS.md`: أوامر الصور والتحريك.
- `VIDEO-PROMPTS.md`: أوامر التحريك المستخدمة فعليًا في المقاطع النهائية.
- `references/`: صور الزوجين والمنتجات.
- `src/reel.json`: الحوار والترجمة والتوقيت والأوامر. `trimStart` يحذف ثواني من بداية المقطع.
- `public/clips/`: المقاطع بأسماء `clip-1.mp4`، `clip-2a.mp4`، `clip-2b.mp4`، `clip-3.mp4`، `clip-4a.mp4`، `clip-4b.mp4`، `clip-5.mp4`، `clip-6a.mp4`، `clip-6b.mp4`. يظهر لوح باسم الملف مكان كل مقطع ناقص.
- `public/audio/music.mp3`: موسيقى خلفية اختيارية.

```
npm install
npm run studio
npm run render
```
