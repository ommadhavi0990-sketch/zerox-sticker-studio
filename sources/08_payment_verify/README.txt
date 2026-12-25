Payment_Verify - full source
512x148, 30 fps, 2.9 s, transparent VP9 WebM

BUILD (Python 3, Pillow, numpy, ffmpeg with libvpx-vp9)
  pip install -r requirements.txt
  python render.py 08_pay_verify        -> build/08_pay_verify.webm

CHANGE (config.json)  title, line2 (DM id), pay_title, pay_line2, stamp_text,
  verify_text, logo_file, logo_crop, colors and gradients.
  Animation, timing and layout are in render.py.

RULES FOR AN AI
  For the same sticker: do not edit any code, just run the command above.
  For changes: edit only what was asked, keep 512x148 and under 256 KB.
  A different Pillow/ffmpeg version can change a few pixels, not the design.
