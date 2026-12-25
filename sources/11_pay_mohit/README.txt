STICKER SOURCE (512x240, 30fps, 87 frames = 2.9s, VP9 transparent WebM)

ज़रूरत: Python 3.12, ffmpeg 6.1.1 (libvpx-vp9 के साथ, अलग से install करें)
(इसी setup पर test किया है। दूसरे version में output के bytes थोड़े अलग हो सकते हैं।)

पहली बार:  pip install -r requirements.txt
Build:     python make_sticker.py

बदलना (सब config.json में):
  name            नाम
  dm              DM वाली line
  line1, line2    बाकी text
  logo            photo का path (assets/ में)
  font            font का path
  colors          रंग (RGB / RGBA)
  timing          frame numbers (1 से शुरू); fps बदलने पर duration बदलेगी
Layout (जगह और size) make_sticker.py के code में है।

Note: assets/photo.png आपके दिए पुराने sticker.webm के एक frame से निकाली गई है।
Font license: fonts/LICENSE.txt
