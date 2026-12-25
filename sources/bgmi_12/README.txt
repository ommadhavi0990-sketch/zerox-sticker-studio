ZEROX sticker 12  |  512x334, 30 fps, 2.85 s, VP9 WEBM

पहली बार सिर्फ़ एक बार (Node और ffmpeg पहले से install हों):
  npm install --no-save playwright@1.63.0
  npx playwright install chromium

BUILD (एक command):
  node build.js
Output: out3/zerox_12.webm  (साथ वाली zerox_12.webm original है)

क्या कहाँ बदलें
- नाम, DM, logo, पाँच मुख्य रंग: config.json
- logo बदलना: assets/logo.jpg पर नई गोल logo वाली image रखें (नारंगी ring ज़रूरी, उसी से crop होता है)
- timing और animation: engine.js के अंदर हैं। config.json का timing_reference_only सिर्फ़ जानकारी है, उसे बदलने से कुछ नहीं बदलेगा।
- कुछ शेड (gradient, चमक) engine.js में सीधे लिखे हैं।

engine.js में सभी 18 design का code है (वही file जिससे यह बना); config का "sticker": 12 इसी को build करता है।
अलग version के Chromium/ffmpeg पर pixels या file size में मामूली फ़र्क आ सकता है।
