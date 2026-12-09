---
name: seedance-aspect-convert
description: Convert a finished video between 16:9 and 9:16 using Seedance 2.0/2.5 native reframing (no cropping, no black bars). Use when the user asks to "make it vertical", "convert to 9:16 / 16:9", "make a Short/Reel version of this scene", or wants a horizontal version of a vertical clip. Outputs the exact prompt to paste into Seedance with the source video tagged.
---

# Seedance Aspect Conversion (16:9 <-> 9:16)

The model REBUILDS the missing areas of the new frame instead of cropping — the result
looks natively composed in the target ratio.

## How to use

1. The user uploads/tags the SOURCE VIDEO in Seedance 2.5 (or 2.0).
2. Give them the prompt below with the direction filled in — swap "16:9 horizontal"
   and "9:16 vertical" if converting the other way.
3. Aspect ratio is ALSO set in the tool's settings, never only in the text.
4. Before any paid generation, send the user the prompt and the cost and wait for an explicit go.
5. QA the result like any render: extract frames, check nothing important was lost
   at the edges, check no stretched geometry, check continuity with the original.

## The prompt (verbatim — fill the tag)

Convert the original 16:9 horizontal video @(TAG THE VIDEO) into a native 9:16
vertical video.

Do NOT simply crop the original video. Intelligently reframe and extend/reconstruct
the scene so the vertical composition feels like it was originally created in 9:16.

Preserve all important visual information, characters, actions, objects, background
details, and story beats from the original horizontal video. Reposition elements
naturally within the vertical frame when necessary so nothing important is cut off.

Keep the exact same characters, animation, actions, timing, camera movement,
environment, lighting, colors, saturation, and visual style as the original video.

Maintain correct anatomy, object geometry, perspective, spatial relationships, and
continuity. Newly generated areas outside the original frame must seamlessly match
the existing environment.

Final result: 9:16 vertical, full-frame, naturally composed, no black bars, no
stretched image, no important details cropped, and visually consistent with the
original 16:9 video.

## Notes

- Prime use: finished 16:9 scenes -> vertical Shorts/Reels from footage already
  paid for. This skill only converts; it does not change story or style rules.
