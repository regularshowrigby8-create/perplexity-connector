# Chapter 1 frame list — "The Floor and the Email"

- Date: 2026-12-19
- Law used: `WORLD_BIBLE.md` v3.0 (Parts 1.2, 1.3, 4.1, 4.2), `MANHWA_MASTER_PRODUCTION_GUIDE.md` v2.0 (Parts 1–6, 10), `CONSISTENCY_LOCK.md` v2.0.
- **Status: PLANNING ONLY. No frame images exist. Do not render any frame until the reference sheets exist.**

## Frame rules for this chapter

- Canvas 800 x 1280. One character per generated frame. Rows marked **[C]** are composites made with GUIDE Part 5 Method A (each character generated alone, same camera and light, combined in an editor).
- **Usher:** `USHER-HAIR-01` + `U-01` for the whole chapter. Chapter 1 has no company or Open Floor scene, so `USHER-HAIR-02` and `U-02` are not used.
- **Manar:** `M-01` for all call frames. Manar has no hair style code; use the lock: 3B-3C dark espresso curls, shoulder-length. No scarf indoors. No glasses (`GLASSES_M` is only for `M-02`).
- **Hannah:** Part 2.1 lock: black box braids, navy / forest green / black, earphones. Medium and wide shots only; no close-up until she has a reference sheet.
- **Usher's mother:** Part 2.1 look: short natural coils with some grey, sharp eyes, about 165 cm. Medium shots only. Words, not blows.
- **Usher's father:** Part 2.1 look: short greying coils, about 184 cm, few words. Medium and wide shots only.
- Hannah, the mother and the father wear plain clothes in the scene palette. They have no `M-` or `U-` outfit code.
- **Distance rule:** Manar is in Beirut and Usher is in South Africa. No generated frame puts them in the same physical space. The call is a sequence of split panels, with one shared phone teal accent.
- **Interiors only.** There are no environment reference packs yet, so every frame stays inside the room, the family table area, the internet café or Manar's room. No skyline, no street, no airport (WORLD_BIBLE Part 3.2).
- **Care rules:** No sexual frame, no child in harm, no torture. No little brother. Usher's father is in the South Africa house, not Namibia.
- **Not in this chapter:** Hannah's "ugly lucky shirt" line, packing, the neighbourhood, the last dinner, the airport and the envelope line "Do not spend it all on her". Those belong to Chapter 2. Hussein Haidar does not appear in Chapter 1.

## Required reference sheets before frame 001

- [ ] `references/manar/MASTER_SHEET.png`
- [ ] `references/manar/FACE_CLOSEUP.png`
- [ ] `references/manar/OUTFIT_M-01.png`
- [ ] `references/usher/MASTER_SHEET_afro.png`
- [ ] `references/usher/FACE_CLOSEUP.png`
- [ ] `references/usher/OUTFIT_U-01.png`

These six sheets are part of the 14 sheets in `verification_logs/master_sheets_plan.md`. Attach the relevant sheets to every generation. Never use the previous frame as the only reference (GUIDE Part 7).

## Palettes (working swatches for colour scripting)

| ID | Use | Swatches | Source |
|----|-----|----------|--------|
| P1 | South Africa shared room, night | cool slate `#2F3B44`, deep slate `#1C252B`, hard white `#F1F3F2`, one warm lamp `#F0A64A`, phone teal `#2FA7A0` | WORLD_BIBLE Part 4.1, Part 4.2 call accent |
| P2 | South Africa family table, lamp-lit | slate `#3A464D`, hard white `#F1F3F2`, warm amber `#E8A34D`, table brown `#6B4A36`, window grey `#C9D0CF` | WORLD_BIBLE Part 4.1 |
| P3 | South Africa internet café, dusty day interior | dusty slate `#49565E`, hard white `#F3F2EC`, amber sun shaft `#E3B263`, dust tan `#B99C78`, screen teal `#2FA7A0` | WORLD_BIBLE Part 4.1 |
| P4 | Beirut apartment, night call | cream `#F2E6D4`, amber `#D9984C`, olive `#6E7A4A`, terracotta `#B55E3D`, shared teal phone `#2FA7A0` | WORLD_BIBLE Part 4.2, call accent |

Do not put RGB or hex values in generation prompts (GUIDE Appendix). They are for the editor and colour check only.

## Chapter structure check (GUIDE Part 6.9)

| Phase | Frames | Count |
|-------|--------|-------|
| Hook | 001–003 | 3 |
| Setup | 004–011 | 8 |
| Development | 012–029 | 18 |
| Peak | 030–034 | 5 |
| Cooldown | 035–039 | 5 |
| Cliffhanger | 040–041 | 2 |
| **Total** | **001–041** | **41** |

## Frame list

### Hook — 001–003

| Frame | Beat / action | SHOT / angle | Character (one per generated frame) | Hair code | Outfit | Palette | Notes |
|-------|---------------|--------------|-------------------------------------|-----------|--------|---------|-------|
| 001 | Hook: phone light finds Usher's face in the dark room | SHOT-01 close-up, eye level | Usher | `USHER-HAIR-01` | `U-01` | P1 — slate / hard white / lamp amber / phone teal | Intense stare; top-right space clear for text. |
| 002 | The word "Congratulations" on the phone screen | INSERT (phone screen) | None (Usher's thumb only) | n/a | `U-01` sleeve only | P1 — dark slate, hard white screen, teal glow | Clear English word "Congratulations". Blur all other text. No logos. |
| 003 | The thin mat on the floor; Hannah on the bed; one warm lamp | SHOT-06 establishing, wide interior | Hannah (on bed in background; no close-up) | n/a — Part 2.1 black box braids | Part 2.1: navy, forest green, black; earphones | P1 — slate / hard white / lamp amber | Mat in foreground. Kettle on a crate. No skyline. |

### Setup — 004–011

| Frame | Beat / action | SHOT / angle | Character (one per generated frame) | Hair code | Outfit | Palette | Notes |
|-------|---------------|--------------|-------------------------------------|-----------|--------|---------|-------|
| 004 | Usher sits up on the mat, phone in hand | SHOT-02 medium, eye level | Usher | `USHER-HAIR-01` | `U-01` | P1 — slate / hard white / lamp amber / phone teal | Blanket at his waist. Calm, thinking. |
| 005 | Hannah stirs on the bed, earphones in, dry look | SHOT-02 medium, slightly high | Hannah | n/a — Part 2.1 black box braids | Part 2.1: navy, forest green, black; earphones | P1 — slate / hard white / lamp amber | No close-up. Dry mouth. One eye open. |
| 006 | Hannah speaks from the bed; Usher listens on the mat | SHOT-05 two-shot **[C]** | Usher + Hannah | Usher: `USHER-HAIR-01`; Hannah: n/a (Part 2.1 black box braids) | Usher: `U-01`; Hannah: Part 2.1 | P1 — slate / hard white / lamp amber | Method A composite. Keep Hannah left, Usher right, same light and eye line. |
| 007 | Usher holds up the phone; the email is still on screen | SHOT-04 over-shoulder | Usher (back of head and shoulder) | `USHER-HAIR-01` | `U-01` | P1 — slate / hard white / phone teal | Single figure only. Email "Congratulations" readable. |
| 008 | Hannah turns to the wall, earphones back in | SHOT-02 medium, back three-quarter | Hannah | n/a — Part 2.1 black box braids | Part 2.1: navy, forest green, black; earphones | P1 — slate / hard white / lamp amber | Dry, uninterested. No close-up. |
| 009 | Usher alone on the mat, listening to the family house | SHOT-02 medium, slight low angle | Usher | `USHER-HAIR-01` | `U-01` | P1 — slate / hard white / lamp amber | Neutral, intense. One lamp rim. Silence. |
| 010 | Usher opens Manar's contact; thumb over her name | INSERT (phone screen) | None (Usher's hand) | n/a | `U-01` sleeve only | P1 — dark slate / teal highlight / hard white | Caller name "Manar". Simple hand pose. |
| 011 | Usher presses call, phone to ear | SHOT-02 medium, side | Usher | `USHER-HAIR-01` | `U-01` | P1 — slate / hard white / lamp amber / phone teal | He looks toward the door. Teal light on cheek; keep true skin tone. |

### Development — 012–029

Call sequence, split panels: Usher is P1, Manar is P4. No shared frame.

| Frame | Beat / action | SHOT / angle | Character (one per generated frame) | Hair code | Outfit | Palette | Notes |
|-------|---------------|--------------|-------------------------------------|-----------|--------|---------|-------|
| 012 | Manar at her desk; phone buzzes beside law notes | SHOT-02 medium, eye level | Manar | n/a — Manar lock: 3B-3C dark espresso curls, shoulder-length | `M-01` | P4 — cream / amber / olive / terracotta / teal phone | Beirut apartment interior, night. No scarf indoors. Law books and notes. |
| 013 | Manar reads the caller ID; a warm smile starts | SHOT-01 close-up | Manar | n/a — Manar lock | `M-01` | P4 — cream / amber / olive / terracotta / teal phone | Closed-mouth warm smile, soft eyes. Warm lamp on face. |
| 014 | Usher on the mat, phone to ear | SHOT-02 medium, eye level | Usher | `USHER-HAIR-01` | `U-01` | P1 — slate / hard white / lamp amber / phone teal | Legs crossed on the mat. Cool slate room. |
| 015 | Manar with phone to ear, pen still in hand | SHOT-02 medium, side | Manar | n/a — Manar lock | `M-01` | P4 — cream / amber / olive / terracotta / teal phone | Same phone teal as Usher's frames. No physical two-shot. |
| 016 | Usher tells her he got the job | SHOT-01 close-up | Usher | `USHER-HAIR-01` | `U-01` | P1 — slate / hard white / lamp amber / phone teal | Slight smirk, soft eyes. Leave looking room. |
| 017 | Manar reacts; hand to mouth | SHOT-01 close-up | Manar | n/a — Manar lock | `M-01` | P4 — cream / amber / olive / terracotta / teal phone | Open joyful smile, bright eyes. Warm amber rim. |
| 018 | Manar's hand on her mug; phone teal light on the notes | INSERT (hand and desk) | Manar (hand only) | n/a | `M-01` sleeve | P4 — cream / amber / olive / terracotta / teal phone | Steam. Notes blurred. No gibberish text. |
| 019 | Usher leans back on the wall, phone to ear | SHOT-02 medium | Usher | `USHER-HAIR-01` | `U-01` | P1 — slate / hard white / lamp amber / phone teal | Relaxed shoulders. Quiet, thinking. |
| 020 | Manar twists a curl; looks toward the curtained window | SHOT-02 medium, three-quarter | Manar | n/a — Manar lock | `M-01` | P4 — cream / amber / olive / terracotta / teal phone | Curls stay 3B-3C and shoulder-length. Curtain and night glass only, no skyline. |
| 021 | Usher says "Beirut" | SHOT-01 close-up | Usher | `USHER-HAIR-01` | `U-01` | P1 — slate / hard white / lamp amber / phone teal | Serious, jaw set. Teal underlight; keep true skin tone. |
| 022 | Manar asks when he flies | SHOT-02 medium, slight high angle | Manar | n/a — Manar lock | `M-01` | P4 — cream / amber / olive / terracotta / teal phone | Serious, focused. Space for text top-left. |
| 023 | Insert: the email start date | INSERT (phone screen) | None (Usher's hand) | n/a | `U-01` sleeve only | P1 — dark slate / hard white / phone teal | Date and "Beirut" legible. No logos. |
| 024 | Interior establishing: family table, kettle, cash tin, one lamp | SHOT-06 establishing, wide interior | Father (at table; no close-up) | n/a — Part 2.1 short greying coils | Part 2.1 look; plain shirt and trousers in P2 | P2 — slate / hard white / amber lamp / table brown | Door frame and table. Mother's cup on the table. No skyline. |
| 025 | Usher enters the doorway | SHOT-03 full body, slight low angle | Usher | `USHER-HAIR-01` | `U-01` | P2 — slate / hard white / amber lamp / table brown | Silhouette test: broad shoulders plus afro. Space top-left. Serious jaw. |
| 026 | Mother at the table, sharp look | SHOT-02 medium, eye level | Usher's mother | n/a — Part 2.1 short natural coils with some grey | Part 2.1 look; slate blouse and dark skirt in P2 | P2 — slate / hard white / amber lamp / table brown | No close-up. Sharp eyes. Words, not blows. |
| 027 | Mother speaks; Usher stands across the table | SHOT-05 two-shot **[C]** | Usher + Mother | Usher: `USHER-HAIR-01`; Mother: n/a (short natural coils with grey) | Usher: `U-01`; Mother: Part 2.1 | P2 — slate / hard white / amber lamp / table brown | Method A. Mother left, Usher right. Same camera and lamp. |
| 028 | Father counts cash from a tin | SHOT-02 medium, slightly high | Usher's father | n/a — Part 2.1 short greying coils | Part 2.1 look; plain shirt in P2 | P2 — slate / hard white / amber lamp / table brown | No close-up. Simple hands. Cash inside the lamp pool. |
| 029 | Father's hand on cash and a small notebook marked "LOAN" | INSERT (hand and table) | Usher's father (hand only) | n/a | Part 2.1 sleeve | P2 — slate / hard white / amber lamp / table brown | One clear word "LOAN". No gibberish. |

### Peak — 030–034

| Frame | Beat / action | SHOT / angle | Character (one per generated frame) | Hair code | Outfit | Palette | Notes |
|-------|---------------|--------------|-------------------------------------|-----------|--------|---------|-------|
| 030 | Father slides the fare money across the table to Usher | SHOT-05 two-shot **[C]** | Usher + Usher's father | Usher: `USHER-HAIR-01`; Father: n/a (short greying coils) | Usher: `U-01`; Father: Part 2.1 | P2 — slate / hard white / amber lamp / table brown | Peak image. Method A. Father's hand on the cash. Usher still. |
| 031 | Usher looks at the money, then at his father | SHOT-01 close-up | Usher | `USHER-HAIR-01` | `U-01` | P2 — slate / hard white / amber lamp / table brown | Serious, jaw set. Warm side light; true skin tone. |
| 032 | Hannah watches from the doorway, earphones around her neck | SHOT-02 medium, three-quarter | Hannah | n/a — Part 2.1 black box braids | Part 2.1: navy, forest green, black; earphones | P2 — slate / hard white / amber lamp / table brown | No close-up. She stays out of the talk. |
| 033 | Usher's hand closes over the loan money | INSERT (hand and table) | Usher (hand only) | n/a | `U-01` sleeve | P2 — slate / hard white / amber lamp / table brown | If the hand fails, crop to sleeve and cash (GUIDE Part 7). |
| 034 | Father returns to his cup | SHOT-02 medium, back three-quarter | Usher's father | n/a — Part 2.1 short greying coils | Part 2.1 look; plain shirt in P2 | P2 — slate / hard white / amber lamp / table brown | Beat: "It is a loan." He does not look up. |

### Cooldown — 035–039

Internet café, interior. Usher buys the ticket.

| Frame | Beat / action | SHOT / angle | Character (one per generated frame) | Hair code | Outfit | Palette | Notes |
|-------|---------------|--------------|-------------------------------------|-----------|--------|---------|-------|
| 035 | Interior establishing: dusty internet café; Usher at a monitor, back view | SHOT-06 establishing, wide interior | Usher (back view; single figure) | `USHER-HAIR-01` | `U-01` | P3 — dusty slate / hard white / amber sun / dust tan / screen teal | No street or skyline. Dust in the sun shaft. Fan and old monitors. |
| 036 | Usher leans toward the monitor | SHOT-02 medium, side | Usher | `USHER-HAIR-01` | `U-01` | P3 — dusty slate / hard white / amber sun / dust tan / screen teal | Hard white screen on face. Calm, focused. |
| 037 | Ticket confirmation on screen | SHOT-04 over-shoulder | Usher (back of head and shoulder) | `USHER-HAIR-01` | `U-01` | P3 — dusty slate / hard white / amber sun / dust tan / screen teal | Screen shows "Ticket confirmed" and "Beirut". No airline logos. |
| 038 | Usher sits back; quiet relief | SHOT-01 close-up | Usher | `USHER-HAIR-01` | `U-01` | P3 — dusty slate / hard white / amber sun / dust tan / screen teal | Slight smirk. Teal screen glow; keep true skin tone. |
| 039 | Printed ticket in his hand | INSERT (hand and ticket) | Usher (hand only) | n/a | `U-01` sleeve | P3 — dusty slate / hard white / amber sun / dust tan / screen teal | Ticket shows "Beirut" and the date. Blur the rest. |

### Cliffhanger — 040–041

| Frame | Beat / action | SHOT / angle | Character (one per generated frame) | Hair code | Outfit | Palette | Notes |
|-------|---------------|--------------|-------------------------------------|-----------|--------|---------|-------|
| 040 | Later that night: Usher on the mat, ticket in hand | SHOT-02 medium, high angle | Usher | `USHER-HAIR-01` | `U-01` | P1 — slate / hard white / lamp amber / phone teal | Small in frame. Silence. Intense stare. Call-back to frame 003. |
| 041 | The ticket on the thin mat; phone buzzes with Manar's name | FULL-SCREEN INSERT (one tall panel) | None | n/a | n/a | P1 — dark slate / hard white ticket / lamp amber / teal phone | The chapter stop. Ticket and phone only. Space for one narration line. |

## Hand-off notes for the render stage

1. Wait until the sheets in "Required reference sheets" exist and pass `CONSISTENCY_LOCK.md`.
2. Render in frame order, one scene at a time. Use the same settings for all frames (GUIDE Part 5).
3. Frame 001, 013, 016, 017, 021, 031, 038 and 040 are the face anchors for Usher and Manar. Check these first against the face closeups.
4. Add each finished frame to `verification_logs/frame_log.md` with the seed, reference strength and PASS/FAIL result.
5. This list does not authorize frame generation before the reference sheets exist.
