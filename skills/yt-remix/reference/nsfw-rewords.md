# Higgsfield NSFW reword patterns

Common trigger phrases that fire the NSFW filter on `gpt_image_2` and `seedance_2_0` for purely benign cartoon-character prompts. When a gen returns `status: "nsfw"`, reword once with the safe variant and retry.

## Trigger → safe-reword pairs

| Triggers | Safe reword |
|---|---|
| "hands on hips" + "feet planted firmly" | "standing upright with both arms outstretched proudly to his sides" |
| "cross-legged" | "sitting comfortably with legs out in front" or "standing with hands clasped together" |
| "sleeping curled up on pillow" / "lying down" | "leaning head on a small fluffy pillow held in his hands, wearing simple blue striped pyjamas" |
| "eyes closed" (alone) | "eyes peacefully closed with content smile" — usually OK once clothed |
| "yoga pose with eyes closed" | "standing serenely with hands clasped together in a calm prayer gesture, surrounded by lotus flowers" |
| Cinematic-tension words: "impact", "bleeds", "climax", "gritty", "tension" | "calm and confident", "soft", "steady", "cinematic real estate hero film" |

## Why this happens

The NSFW filter on Higgsfield's image and video gens is tuned aggressively. It interprets "feet planted firmly" + body-pose phrases as potentially explicit framing, and "eyes closed + curled up + body visible" as sleeping/intimate scenes. Adding clothing (pyjamas), keeping character standing/upright, and rewording body-pose descriptions to be more activity-focused ("ready to take on the day", "prayer gesture", "stretching arms") clears the filter.

## Automated retry policy

When a gen returns `status: "nsfw"`:
1. Match the original prompt against the trigger list above.
2. If a match, swap the trigger phrase for the safe reword and retry **once**.
3. If still NSFW or no match, surface to user with the original prompt + filter detail so user can either reword manually or skip the pose.
