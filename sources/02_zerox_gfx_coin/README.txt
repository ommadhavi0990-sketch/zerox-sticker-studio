ZEROX GFX sticker - full source
512x148, 30 fps, 2.9 s, transparent VP9 WebM

BUILD
  Needs Python 3, Pillow, numpy (pip install -r requirements.txt) and ffmpeg with libvpx-vp9.
  python render.py                 -> build/ZEROX_GFX.webm

CHANGE (edit config.json, then run again)
  store_name   second line under the title
  dm_id        second line shows "DM  <dm_id>"; currently @ONExZEROXX.
  title        big text
  logo_file    put your logo in assets/ and point to it
  logo_crop    [left, top, right, bottom] in logo pixels. Negative values add margin so the
               whole logo fits in the coin. For another logo, set it to null and check.
  colors       every colour as [R,G,B]; gradients as [position, [R,G,B]].
               Main ones: gold_metal (rims, title), bar_body, bar_glow, chip_fill.
  timing       seconds
  output       file name

NOTE: any name written inside the logo picture is part of the picture. Changing
store_name does not change it.

LAYERS (assets/layers/)
  coin_front_logo, coin_back_tick, bar, title_text, line2_chip, light_swoosh, sparkle
  These are exported from render.py on every build, for viewing. Editing these PNGs
  does NOT change the sticker - edit config.json or render.py.
  There are no separate files for glow, motion blur, shine sweep, particles, coin edge
  and the small tick badge animation: render.py draws them in code, frame by frame.

RULES FOR AN AI EDITING THIS
  Change only config.json and the logo. Do not redesign. Run render.py and send the .webm.
  A different Pillow/ffmpeg version can change a few pixels, not the design.
