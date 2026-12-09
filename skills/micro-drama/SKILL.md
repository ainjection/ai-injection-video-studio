---
name: micro-drama
description: Make a vertical talking micro drama (short episode with a cliffhanger) with ChatGPT stills and Google Flow Omni clips instead of Seedance. Use for "micro drama", "short drama", "make an episode". Proven on a two-person, one-room scene: first 2 x 10 s clips, then 5 clips / 50 s, then 15 s clips with Higgsfield-style shot plans.
---
# Micro drama: ChatGPT stills, Flow Omni clips

Proven so far: joined 10 s and 15 s clips, 2 people, 1 room, every line word for word. NOT proven: 3+ people, change of place, off-screen voices. Say so.

Worked example: `hf-plan-clip1.txt` and `hf-plan-clip2.txt` are two full clip plans (about 25 s each, as Higgsfield's planner wrote them) for a sample episode (a brother and sister in their late father's study). Use them as the model for structure and density.

## Order (stop for the user's approval at each *)
1. SCRIPT *. Opens on an event in the first second, ends on an open question, cut before anyone answers. 10 s clips, 13 to 16 spoken words each (about 5 s of speech), one room per clip, at most 4 lines. Original people and story only.
2. CAST, ChatGPT in the browser, one chat for the whole project: 16:9 sheet, plain grey, full front, full back, large head. Give each face an ordinary and unusual mix of features, nothing like a film star: a handsome greying 44 year old was refused by Flow as a "prominent person"; a heavy bald ginger man passed. Never resend a refused face to slip it through. Recast it.
3. PLACE: one 9:16 empty still with every prop the story uses.
4. OPENING FRAME per clip, same chat, "exactly as in the sheet": vertical, faces large and three-quarter (not pure profile), mouths closed, not looking at camera, hands and props stated, bare wrists, lamps dark unless lit. Marks (moles, scars) have a side: in a view facing screen right the near cheek is the person's RIGHT. Check every frame at full size; retouch small faults locally (cv2.inpaint).
5. PROMPTS * as text with the exact credit cost. Before any paid generation, send the user the prompt and the cost and wait for an explicit go.
6. CLIPS one at a time, riskiest first, check each before the next.
7. JOIN, loudness to -16 LUFS, then the user listens to the voices. Captions, music, title and a critical review before "done".

## Prompt shape
Short unique first sentence. "Continue from this exact frame. Same two people, same faces, hair, clothes, place and light. Only these two people. No music, only <room sounds>." Light in one line. Timed beats (0-2.5s: ...) with the cut, size, what is BEHIND the face and which way the eyes go; a close-up with no background stated may get the wrong one. Beats never quote a line. Then "Only these N lines are spoken, once each, in English with a <accent>": age, voice words and manner, then the quote. Voice words are identical in every clip. "in one breath with no pause" closes a gap inside a line. End "No other words. No captions or text on screen." Say the size and colour of any paper or prop in the hand.

## Flow by hand in Chrome
1. Own tab, project page. Settings chip: Video, Frames, 9:16, Omni 1.2 Flash, 720p, x1. Length: click the slider thumb, ArrowLeft x5 = 10 Sec. Panel must read 30 credits.
2. Before uploading run in the page: HTMLInputElement.prototype.click = function(){ if(this.type==='file'){ if(!this.isConnected) document.body.appendChild(this); this.style.cssText='position:fixed;top:0;left:0;display:block'; return } ... original } and showOpenFilePicker=undefined. This stops the native dialog.
3. Start slot > Upload media > find "file-input" > file_upload the JPGs (1080x1920) > pick the frame > look at the preview > Add to prompt.
4. Click the prompt box, type the prompt on ONE line (a newline could submit). Screenshot: right frame, 10 s, x1, 30 credits. Then the arrow. About 60 s.
5. Open the clip > download icon > 720p Original size. Window height changes move every button: screenshot first. Keep a browser_batch under about 60 s of waits.
6. "Failed ... prominent people" is not charged. Stop and tell the user.
7. Close the tab. Read the balance from the account menu and report it.

## Check each clip
Make a contact strip (ffmpeg `fps=2,scale=480:-2,tile=6x1`) and a transcript (Whisper). View the strip full size: faces, clothes, hands, props, background behind each face, extra people. Compare each speaker's pitch across clips (librosa.pyin median); that only suggests a match.

## Cost (observed late 2026, check live)
Flow: 30 credits per 10 s at 720p, 60 s = 180. Stills: none. Higgsfield seedance_2_5: 70 per 10 s at 720p.
15 s clips are possible (slider max) but cost 60 (4 a second against 3). Default 10 s; 15 s only where a scene must not be cut.
Off-screen voice: the first clip with a voice heard through a phone (no face) was refused by Flow with no reason given (not charged). Cause unproven. Safer plan: Flow makes only on-screen speech, add unseen voices in the edit.
Picker order changes after every use (Recent): always look at the preview before Add to prompt; the composer X clears a wrong frame. Proven: 5 clips / 50 s, 2 people, 1 room, first take each, then joined.
Feedback on the first 50 s cut: "very jumpy, not very clean cuts". Fix: 2 to 3 shots per 10 s clip not 4 to 5, longer holds, matched sound and grade at joins, end a clip on the shot the next one starts from.

## Higgsfield-style structure, rebuilt by hand
Higgsfield's short-drama tool runs stage 1 (analysis) and stage 3 (clip plan) on text models, so you can write them yourself for 0 credits: series context, scenes, entities with role + story purpose + look, prop states, then the clip plan (see the two example plans). Stage 2 = ChatGPT stills. Only stage 4 (video) costs credits. If you have the Higgsfield MCP, `get_preset_instructions /short-drama/references/clips` returns their clips guide.

## Proven: Higgsfield-style prompt in Flow (clip 1)
- 2,385-char prompt accepted; 15 s, Omni 1.2 Flash 720p, 60 credits, about 50-60 s to render, first take.
- 6 timed shots asked, 6 delivered; cuts at 2.67/4.88/8.08/10.17/12.96 vs asked 2.6/5.0/8.0/10.2/12.6. All 4 lines word for word. Room map, sides, light and faces held.
- Props drift: the paper went cream to white (S5), vanished from S2, the wrong character offered it. FIX: state each prop's colour and WHOSE HAND in EVERY shot.
- "Collarbones up" came out wider (chest/waist) with the other person's edge in frame: say "alone in frame".

## Part two lessons (clip 2)
- 2,891-char prompt accepted whole, first take, 60 credits. Asked cuts 2.4/4.6/6.8/9.4 landed 2.46/4.63/6.92/9.42; the last (12.6) came as a PAN.
- Continue from the last TWO-SHOT frame, not a single close-up (both faces, room and props are in it); then trim the first ~0.8 s if a mouth is frozen open.
- Flow adds a green, lifted cast to the continuation. Fix: quantile-match its frame 0 to the frame you fed in, per channel, as an ffmpeg curves filter (exact reference, no guessing). Do this on EVERY continuation.
- Background broke when a character turned to the phone (window behind, not shelves): repeat "bookshelves behind" in that shot AND name which way the body faces. Ear/hand ignored.
- Prop colour drifts from a wrong start frame (white sheet, gold horse): fix the frame first; wording will not.
- When joining, fade each clip's audio at its own end, never at a fixed time (a fixed 9.9 s fade silenced longer clips).
- Page needs >8 s to load after navigate: screenshot before clicking the Start slot.

## Scaling it up
For repeat episodes, keep the scene in one JSON table (cast, place, props with colours as actually seen in each opening frame, lines, timed shots) and generate the prompt from it rather than hand-writing each one. Keep a speech budget of about 3 words a second; 4.4 has worked, 4.5 is the hard stop. A script cannot see faces, hands or props, so the visual check stays manual.
