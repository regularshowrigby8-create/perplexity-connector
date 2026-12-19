# QUICK START: AI GENERATION COMMANDS — LAW (DERIVED)
### Version 2.0 | Canon: Manar and Usher

**STATUS: Derived quick reference.** It adds no new rules. If this file and a higher law file differ, the higher law file wins (`CONSISTENCY_LOCK.md` > `WORLD_BIBLE.md` > `MANHWA_MASTER_PRODUCTION_GUIDE.md` > `TOOLS_AND_LICENSES.md`).

For production prompts, always paste the locked blocks from `MANHWA_MASTER_PRODUCTION_GUIDE.md` Part 3 word for word. The templates below are short recall aids.

---

## SCENE GENERATION TEMPLATE

```
GENERATE MANHWA FRAME - STRICT MODE (LAW v2.0)

CHARACTERS PRESENT: [Manar / Usher / Both]
SCENE: [Description]
MOOD: [Lighting / atmosphere]

CHARACTER LOCKS (pasted from MANHWA_MASTER_PRODUCTION_GUIDE.md):
- Manar: warm golden-beige skin, 3B-3C dark espresso curls to shoulders, large double-lid dark brown eyes, full cupid's bow lips, 165 cm
- Usher: deep brown skin, 4A-4B black tight coils [STYLE: USHER-HAIR-01..05], hooded dark brown eyes, squared jaw, 180 cm

OUTFIT: [M-01..M-03 / U-01..U-03]
SHOT: [SHOT-01..SHOT-06]
REFERENCE IMAGES: [Attach master sheet + face closeup + outfit sheet]

CONSTRAINTS:
- Zero deviation from character specs
- Maintain height difference (15 cm)
- Consistent with previous PASS frames
- Manhwa style, clean line art, cel shading, soft flat colors

GENERATE FRAME #[Number]
```

---

## VERIFICATION COMMAND

```
VERIFY FRAME #[Number] AGAINST CONSISTENCY_LOCK.md (LAW v2.0)

Check:
[ ] Manar skin tone = RGB(224, 172, 140) +/-5
[ ] Usher skin tone = RGB(120, 75, 50) +/-5
[ ] Manar hair = 3B-3C spiral curls, dark espresso brown
[ ] Usher hair = 4A-4B coils [correct style lock]
[ ] Manar eyes = large almond, double lid
[ ] Usher eyes = medium almond, hooded
[ ] Height difference = 15 cm maintained (only when both are in the same frame)
[ ] Faces match reference sheet exactly
[ ] Outfit matches locked outfit text
[ ] Composition obeys guide Part 6 and 8

VERDICT: [PASS / FAIL - repair or regenerate if FAIL]
```

---

## ERROR RECOVERY COMMAND

```
FRAME #[Number] FAILED VERIFICATION

ISSUE: [Describe deviation]

CORRECTION:
Re-anchor to reference sheet [filename] (not only the previous frame)
Regenerate with STRICT REPLICATION MODE
Feature to correct: [Specific feature]
Expected: [Specification from CONSISTENCY_LOCK.md]

DO NOT proceed until PASS is achieved.
```

---

## HAIR STYLE CODES (USHER)

| Code | Style | Use When |
|------|-------|----------|
| USHER-HAIR-01 | Freeform afro | Casual, relaxed scenes |
| USHER-HAIR-02 | Box braids | Formal, academic settings |
| USHER-HAIR-03 | Under black knit beanie | Cold weather, guarded mood |
| USHER-HAIR-04 | Short starter locs | Character growth moments |
| USHER-HAIR-05 | Tapered / braided back | Clean, simple look |

---

## OUTFIT CODES

| Code | Character | Use |
|------|-----------|-----|
| M-01 | Manar | Casual / daily life |
| M-02 | Manar | Academic / formal (optional GLASSES_M) |
| M-03 | Manar | Cold weather / evening |
| U-01 | Usher | Casual / daily life |
| U-02 | Usher | Academic / formal |
| U-03 | Usher | Cold weather / guarded |

---

## EXPRESSION CODES

### MANAR

| Code | Expression |
|------|------------|
| MANAR-EXP-01 | Neutral, soft gaze |
| MANAR-EXP-02 | Closed-mouth warm smile |
| MANAR-EXP-03 | Open joyful smile |
| MANAR-EXP-04 | Serious, focused |
| MANAR-EXP-05 | Contemplative, distant |

### USHER

| Code | Expression |
|------|------------|
| USHER-EXP-01 | Neutral, intense |
| USHER-EXP-02 | Slight smirk |
| USHER-EXP-03 | Serious, jaw set |
| USHER-EXP-04 | Contemplative |
| USHER-EXP-05 | Intense stare |

---

## DIALOGUE FORMAT

```
PANEL [Number]
CHARACTER: [Manar / Usher / secondary cast]
EXPRESSION: [concrete phrase or EXP code]
POSE: [Description]
DIALOGUE: "[Text]"
SFX: [Sound effect if any]
NOTES: [Camera angle, focus, etc.]
```

---

## COMPOSITION CODES

| Code | Shot Type |
|------|-----------|
| SHOT-01 | Close-up (face) |
| SHOT-02 | Medium shot (waist up) |
| SHOT-03 | Full body |
| SHOT-04 | Over-shoulder |
| SHOT-05 | Two-shot (both characters) |
| SHOT-06 | Establishing (environment) |

---

*Quick Reference v2.0 — LAW (derived)*
*Canon: Manar and Usher*
