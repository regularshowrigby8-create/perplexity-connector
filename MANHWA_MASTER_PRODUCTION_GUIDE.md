# MANHWA MASTER PRODUCTION GUIDE: DUALITY
## Final merged file: character lock + drift-proofing + outfits + quality and panel placement

This file replaces the need to juggle `DRIFT_PROOF_PROTOCOL.md` for daily use. It contains everything from that file, plus three outfits per character and a full quality and layout section based on techniques common in popular webtoon/manhwa.

**How to use with a weak model:**
1. Attach the master sheet and face closeup (Part 2) to every generation.
2. Paste the locked blocks (Part 3) word for word.
3. Use one outfit ID (Part 4) and one shot from the layout rules (Part 6).
4. Check the frame (Part 8), repair if needed (Part 9).

---

# PART 1: THE FIVE RULES

1. **Image anchor beats text.** Every generation gets a reference image attached. No exceptions.
2. **Short prompt, pasted word for word.** Never paraphrase the character block. Never add extra descriptors.
3. **One character per generation.** Make Luna and Kai separately, then composite. Two faces in one prompt makes weak models blend them.
4. **Change one thing at a time.** Pose, or expression, or background. Not all three.
5. **Fix, don't re-roll.** If a frame is 80 percent right, repair the face with inpainting instead of regenerating everything.

---

# PART 2: MASTER SHEETS (do once, before any story frame)

Create one **character sheet per character**:

- Flat white or grey background
- Front view, 3/4 view, side view, back view, plus 4 face expressions
- Full body, neutral standing pose, same outfit in every view
- Generate many, pick the single best one, **never regenerate it**

Save as:
```
references/luna/MASTER_SHEET.png
references/luna/FACE_CLOSEUP.png
references/kai/MASTER_SHEET_afro.png
references/kai/MASTER_SHEET_braids.png
references/kai/MASTER_SHEET_beanie.png
references/kai/MASTER_SHEET_locs.png
references/kai/MASTER_SHEET_tapered.png
references/kai/FACE_CLOSEUP.png
```

Kai gets one sheet per hairstyle, since weak models cannot switch hair reliably from text alone. Also make one **outfit sheet** per outfit (Part 4): the character in that outfit, front and back, on a plain background.

**The sheets are the source of truth. The written specs are backup.**

---

# PART 3: LOCKED PROMPT BLOCKS

Plain language only. No RGB, no codes. Copy exactly.

### LUNA_BLOCK
```
Luna, young woman, warm golden-beige skin, oval face with tapered chin, large upturned almond eyes with double eyelids, long curled lashes, dark espresso brown eyes, natural arched eyebrows, slim straight nose with small rounded tip, full lips with defined cupid's bow in rose-nude, thick dark brown defined spiral curls to the shoulders, slim build, narrow shoulders
```

### KAI_BLOCK
```
Kai, young man, deep brown skin with warm undertone, oval face with strong squared jaw, medium almond eyes with single eyelid, intense gaze, dark brown eyes, thick straight black eyebrows, medium-width straight nose with firm rounded tip, medium full lips, athletic lean-muscular build, broad shoulders, thick neck
```

### KAI HAIR LINES (add exactly one)
```
HAIR_01: thick black tight coily afro, natural and freeform
HAIR_02: neat black box braids
HAIR_03: black knit beanie covering all hair, a few tight coils visible at the forehead
HAIR_04: short black starter locs
HAIR_05: tapered sides with hair braided back
```
Rule: once a hairstyle is chosen for a scene, it cannot change inside that scene.

### STYLE_BLOCK (append to every prompt)
```
manhwa style, clean line art, cel shading, soft flat colors, consistent character design, same face as reference image
```

### NEGATIVE_BLOCK
```
different face, inconsistent character, altered skin tone, changed eye shape, straight hair on Luna, loose waves on Kai, lighter skin, redesigned character, extra people, deformed hands, extra fingers, blurry, realistic photo style, oversized sparkle eyes
```
If there is no negative field, end the prompt with: `Do not change the face, skin tone, eye shape, or hair texture from the reference.`

### Accessory lock (Luna's glasses variant)
```
GLASSES_L: thin round gold-rimmed glasses, clear lenses, sit on the nose bridge, never tinted
```
Use only with L-02 (academic) unless a scene calls for it. Without this definition, glasses become a drift source.

---

# PART 4: OUTFITS (3 PER CHARACTER)

Outfit colors are chosen for **contrast with skin tone** (so cel shading and line art stay readable) and **as a pair** (Luna in warm earth tones, Kai in cool and deep tones, so they read as two distinct shapes in the same panel).

Never reword these. Paste exactly.

## LUNA

### L-01: Casual / Daily Life
```
cream oversized chunky knit cardigan open over a fitted rust-orange tee, high-waisted light-wash straight jeans, clean white sneakers, small gold hoop earrings, canvas tote bag on one shoulder
```
Use for: campus walks, cafes, everyday scenes, light and warm mood.

### L-02: Academic / Formal
```
olive-green tailored blazer over a crisp white button-up shirt, charcoal pleated midi skirt, dark brown leather loafers, small gold stud earrings, slim leather satchel, optional GLASSES_L
```
Use for: lectures, presentations, interviews, serious or focused scenes.

### L-03: Cold Weather / Evening
```
long camel wool coat over a mustard-yellow turtleneck, black fitted trousers, dark brown ankle boots, thick dark brown knit scarf, curls loose over the scarf
```
Use for: winter, night walks, emotional or quiet scenes.

## KAI

### K-01: Casual / Daily Life (pairs with HAIR_01, HAIR_04 or HAIR_05)
```
heavy off-white cotton tee under an open olive-green overshirt, dark indigo straight-leg jeans, white and grey sneakers, thin silver chain necklace, sleeves pushed to the forearms
```
Use for: relaxed scenes, humor, warm moments.

### K-02: Academic / Formal (pairs with HAIR_02)
```
fitted navy blazer over a crisp white collared shirt with the top button open, slim charcoal trousers, brown leather belt, dark brown leather shoes, simple black wristwatch
```
Use for: campus events, presentations, serious conversations.

### K-03: Cold Weather / Guarded (pairs with HAIR_03)
```
charcoal knit beanie, dark forest-green puffer jacket zipped to the chest over a grey hoodie, black cargo pants, black boots, collar pulled up
```
Use for: winter, night scenes, distant or guarded mood.

**Pairing guide for couple scenes:**

| Scene type | Luna | Kai |
|------------|------|-----|
| Everyday together | L-01 | K-01 |
| Formal event | L-02 | K-02 |
| Winter / emotional | L-03 | K-03 |

Colors never mix outfits mid-scene. If one character changes outfit, it is a new scene.

---

# PART 5: THE FRAME RECIPE

```
[REFERENCE ATTACHED: master sheet + face closeup + outfit sheet]

[CHARACTER_BLOCK] (+ KAI hair line if Kai)
Outfit: [OUTFIT text from Part 4]
Pose and action: [one sentence]
Expression: [one phrase]
Camera: [one shot from Part 6]
Background: [one short phrase]
Lighting: [one short phrase]
[STYLE_BLOCK]
```

**Keep under about 120 words.** Weak models forget the start of long prompts, so character first, scene short.

**Settings to lock for the whole project (write down once):**
- Same model and version
- Aspect ratio 800x1280 (webtoon strip segment)
- Same seed or seed range, if the tool allows it
- Same reference strength (start at 0.7 to 0.85; lower only if poses look stiff)

### Two-character scenes

**Method A (most reliable): composite**
1. Luna alone, plain background
2. Kai alone, same camera angle and lighting
3. Background separately
4. Combine in an editor, add shared shadows and a unified light color
5. Optional low-strength (0.2 to 0.3) image-to-image pass to blend

**Method B (faster): inpaint**
1. Generate both together, accept rough faces
2. Mask each face and inpaint it alone using that character's face closeup and only that character's block
3. Repeat per face

**Height rule:** Kai is 15cm taller. Standing side by side, Luna's head reaches about Kai's chin to mouth. Handle this in the composite or in the camera angle, not in the prompt.

---

# PART 6: QUALITY AND PLACEMENT (what popular manhwa do, and why it works)

These are techniques observed across well-known webtoons and manhwa. They are described as craft principles, not as styles to copy. **Do not put real series or character names in prompts.** Describe the technique instead (for example "low angle, dramatic shadow" rather than a title), because named references push weak models toward copying other characters' faces, which is exactly the drift we are fighting.

## 6.1 Vertical scroll pacing

Webtoons are read by scrolling, so the **gap between panels is a timing tool**.

| Technique | Use it for | How |
|-----------|-----------|-----|
| Tight gaps (small spacing) | Fast action, quick dialogue | Panels close together |
| Large empty gap (full screen of white or one color) | Dramatic pause, time skip, tension | Let the reader scroll through nothing before the reveal |
| One tall panel that spans a full screen | Reveal, entrance, emotional peak | One image, no dialogue or only one line |
| Cliffhanger at the bottom of the segment | Chapter ending | Last panel is a face, an object, or an unfinished action |

Rule of thumb: **one idea per screen**. If a segment tries to show three things, split it.

## 6.2 Shot rhythm (never repeat the same shot three times in a row)

Standard sequence for a scene:

1. **SHOT-06 Establishing** (where are we)
2. **SHOT-05 Two-shot** or **SHOT-03 Full body** (who is here)
3. **SHOT-02 Medium** (the conversation)
4. **SHOT-04 Over-shoulder** (back and forth during dialogue)
5. **SHOT-01 Close-up** (the emotional beat)
6. **Insert** (hands, an object, a detail) to slow the moment
7. Return to medium or two-shot to reset

| Code | Shot | Best use |
|------|------|----------|
| SHOT-01 | Close-up (face) | Emotion, realization, tension |
| SHOT-02 | Medium (waist up) | Normal dialogue |
| SHOT-03 | Full body | Entrances, outfits, walking |
| SHOT-04 | Over-shoulder | Conversation, intimacy |
| SHOT-05 | Two-shot | Relationship dynamic, height contrast |
| SHOT-06 | Establishing | Location, mood, passage of time |

## 6.3 Camera angle meaning

| Angle | Effect | Use |
|-------|--------|-----|
| Eye level | Neutral, honest | Normal dialogue |
| Low angle (camera below) | Power, presence, awe | Kai's entrances, confident moments |
| High angle (camera above) | Vulnerability, smallness | Luna overwhelmed, or either character defeated |
| Slight tilt (dutch) | Unease | Arguments, shock |
| Back view | Mystery, distance | Someone leaving, someone watching |

Because Kai is taller, a slight low angle on Kai and a slight high angle on Luna in a shared frame shows the height gap naturally without extra effort.

## 6.4 Composition placement

- **Rule of thirds:** place faces and eyes on the upper third line, not dead center.
- **Leave negative space for text.** Put the subject on one side and keep the opposite top or side clear for speech bubbles. Never plan a panel and add dialogue afterward.
- **Reading order is top-left to bottom-right** inside a panel. First speaker goes top-left, reply goes lower-right.
- **Eye lines:** characters facing each other should be placed so that looking left-to-right or right-to-left stays consistent across panels (the 180-degree rule). If Luna is on the left in a scene, she stays on the left unless a camera move is shown.
- **Looking room:** leave more space in front of a character's face than behind their head.
- **Depth:** foreground blur or object, subject in the middle, simple background behind. This is cheap depth that works even with weak models.
- **Silhouette test:** each character must read from the outline alone. Luna: curls volume plus slim shoulders. Kai: broad shoulders plus afro, braids or beanie shape.

## 6.5 Emotion handling

- Romance and soft moments: close-ups, warm light, shallow background, softer line weight, pastel or warm color wash.
- Tension and drama: sharp shadows across the eyes, tighter crop, cooler palette, thicker line.
- Humor: simplified expressions, brighter flat colors, loose poses.
- Power or reveal: low angle, strong rim light, full-width panel.
- Silence or sadness: wide space around the character, desaturated colors, small character in a large frame.

Backgrounds follow emotion. Detailed backgrounds for establishing shots, blurred or gradient backgrounds for emotional close-ups.

## 6.6 Line, shading, color

- **Line art:** consistent line weight across the project. Thicker outer contour, thinner interior detail.
- **Shading:** keep to two tones of shadow (cel shading) plus one highlight. More shading steps make weak models drift.
- **Color script per scene:** pick one dominant palette per scene and keep it. Warm daytime: cream, amber, soft green. Night: deep blue with one warm light source. Emotional: muted palette with one saturated accent.
- **Skin protection:** lighting colors must not change skin tone. In colored lighting, keep the skin's base tone visible in the lit areas. Add `true skin tone` to night and golden-hour prompts.
- **Eyes:** the eyes carry the identity. Keep eye shape and eyelid type unchanged even in stylized expressions (Luna double lid, Kai single lid).

## 6.7 Expressions

| Luna | Expression |
|------|-----------|
| LUNA-EXP-01 | Neutral, soft gaze |
| LUNA-EXP-02 | Closed-mouth warm smile |
| LUNA-EXP-03 | Open joyful smile |
| LUNA-EXP-04 | Serious, focused |
| LUNA-EXP-05 | Contemplative, distant |

| Kai | Expression |
|-----|-----------|
| KAI-EXP-01 | Neutral, intense |
| KAI-EXP-02 | Slight smirk |
| KAI-EXP-03 | Serious, jaw set |
| KAI-EXP-04 | Contemplative |
| KAI-EXP-05 | Intense stare |

In the prompt, write the concrete phrase (for example "closed-mouth warm smile, soft eyes"), not the code. Weak models do not know the codes.

## 6.8 Dialogue panel template

```
PANEL [number]
SHOT: [SHOT code]
CHARACTER: [Luna / Kai]
EXPRESSION: [concrete phrase]
POSE: [description]
BUBBLE SPACE: [top-left / top-right / bottom]
DIALOGUE: "[text]"
SFX: [if any]
```

## 6.9 Chapter structure (about 40 to 60 panels, scroll format)

1. **Hook** (1 to 3 panels): a striking image or line before anything else
2. **Setup** (8 to 12 panels): place, situation, who
3. **Development** (15 to 25 panels): conversation, conflict, rhythm of shots from 6.2
4. **Peak** (3 to 6 panels): the biggest emotional or story beat, biggest panels
5. **Cooldown** (3 to 5 panels): reaction, aftermath, quiet
6. **Cliffhanger** (1 to 2 panels): reason to read the next chapter

---

# PART 7: ANTI-DRIFT HABITS

- **Never use the previous generated frame as the only reference.** Drift compounds, like a copy of a copy. Always return to the master sheet and face closeup.
- **Never describe the character in your own words.** Paste the blocks only.
- **Avoid flattery words:** "beautiful", "pretty", "handsome", "perfect", "ideal". Weak models read these as a cue to swap in a generic face.
- **Use concrete expression phrases**, not vague emotions.
- **Use a small, fixed lighting vocabulary:** `soft daylight`, `warm indoor lamp`, `cool night with blue rim light`, `golden hour`.
- **Re-attach references every new session.** The model remembers nothing.
- **Batch by scene.** Generate all frames of one scene in one session with the same settings.
- **Simple hands.** Hide them (pockets, sleeves, objects, crop) or fix separately. Do not regenerate a good face because of a bad hand.

---

# PART 8: PER-FRAME QUALITY CHECK

Put the new frame next to the face closeup and check in this order:

| # | Check | Fail sign |
|---|-------|-----------|
| 1 | Skin tone vs sheet | Lighter, greyer, more orange |
| 2 | Eyes | Wrong eyelid (Luna double, Kai single), eyes too big or sparkly |
| 3 | Hair silhouette | Wrong curl size or volume, Luna too straight or long |
| 4 | Jaw and chin | Kai's jaw rounded, Luna's chin blunt |
| 5 | Lips | Luna's cupid's bow lost, Kai's lips too thin |
| 6 | Proportions | Height gap gone, Luna's shoulders too wide |
| 7 | Outfit | Differs from the locked outfit text |
| 8 | Composition | Subject centered with no room for text, same shot three times, wrong eye line |
| 9 | Hands and edges | Extra fingers, melted background lines |

**Two or more fails: discard. One fail: repair.**
**Squint test:** shrink both images to thumbnail size. If head shape, hair mass or skin color read differently, it is drift, even if details look fine up close.

---

# PART 9: REPAIR WORKFLOW

| Problem | Fix |
|---------|-----|
| Wrong face, good pose | Inpaint the face only, face closeup as reference, character block as prompt |
| Wrong hair | Inpaint hair only, hair line plus the matching master sheet |
| Wrong skin tone | Selective color adjustment in an editor, sampled from the master sheet |
| Wrong eyes | Inpaint eyes only, small mask, high reference strength |
| Wrong outfit | Inpaint clothing with the outfit text and outfit sheet |
| Everything slightly off | Image-to-image from the master sheet at medium strength (0.5) with the same pose description |

---

# PART 10: FRAME LOG

Create `verification_logs/frame_log.md`:

```
| Frame | Characters | Hair | Outfit | Shot | Seed | Ref strength | Result | Fix |
|-------|-----------|------|--------|------|------|--------------|--------|-----|
| 001 | Luna | n/a | L-01 | SHOT-06 | 4821 | 0.8 | PASS | none |
| 002 | Kai | HAIR_01 | K-01 | SHOT-02 | 4821 | 0.8 | FAIL eyes | inpaint eyes |
```
When a frame fails, note the cause (long prompt, new reference, changed setting). The pattern shows within a few entries.

---

# PART 11: IF THE MODEL IS STILL TOO WEAK

1. Raise reference strength and shorten the prompt further.
2. Switch to a model or tool with **character reference**, **IP-adapter** or **face-ID** support. These exist for this exact problem.
3. Train a small **LoRA** per character on 15 to 30 images taken from the master sheets. This is the only truly airtight method on a weak model, because the identity is built into the model instead of described to it.
4. Use the composite method (Part 5) for every two-character scene.

---

# APPENDIX: REFERENCE VALUES (human use only, not for weak-model prompts)

| | LUNA | KAI |
|--|------|-----|
| Skin | RGB(224, 172, 140) | RGB(120, 75, 50) |
| Eyes | RGB(61, 43, 31) | RGB(43, 32, 26) |
| Hair | RGB(45, 32, 24) | RGB(28, 22, 18) |
| Lips | RGB(196, 130, 122) | RGB(140, 85, 70) |
| Hair type | 3B-3C curls | 4A-4B coils |
| Height | 165cm | 180cm |

Use these only for color correction in an editor (Part 9), never in generation prompts.

---

*Manhwa Master Production Guide v1.0*
*Merges DRIFT_PROOF_PROTOCOL.md; supersedes the prompt templates in CONSISTENCY_LOCK.md*
