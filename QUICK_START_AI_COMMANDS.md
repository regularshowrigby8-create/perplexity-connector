# QUICK START: AI GENERATION COMMANDS

## Copy-Paste Prompts for Immediate Use

---

## 🎬 SCENE GENERATION TEMPLATE

```
GENERATE MANHWA FRAME - STRICT MODE

CHARACTERS PRESENT: [Luna / Kai / Both]
SCENE: [Description]
MOOD: [Lighting/Atmosphere]

CHARACTER LOCKS:
- Luna: Warm beige skin, 3B-3C dark brown curls, large double-lid eyes, full cupid's bow lips, 165cm
- Kai: Deep brown skin, 4A-4B black coils [STYLE: afro/braids/beanie/locs], medium single-lid eyes, squared jaw, 180cm

REFERENCE IMAGES: [Attach relevant reference photos]

CONSTRAINTS:
- Zero deviation from character specs
- Maintain height difference (15cm)
- Consistent with previous frames
- Manhwa style, clean lines, cel shading

GENERATE FRAME #[Number]
```

---

## 🔍 VERIFICATION COMMAND

```
VERIFY FRAME #[Number] AGAINST CONSISTENCY_LOCK.md

Check:
□ Luna skin tone = RGB(224, 172, 140)
□ Kai skin tone = RGB(120, 75, 50)
□ Luna hair = 3B-3C spiral curls
□ Kai hair = 4A-4B coils [correct style]
□ Luna eyes = large almond, double lid
□ Kai eyes = medium almond, single lid
□ Height difference = 15cm maintained
□ Faces match reference exactly

VERDICT: [PASS / FAIL - regenerate if FAIL]
```

---

## 🚨 ERROR RECOVERY COMMAND

```
FRAME #[Number] FAILED VERIFICATION

ISSUE: [Describe deviation]

CORRECTION:
Re-anchor to reference image [filename]
Regenerate with STRICT REPLICATION MODE
Feature to correct: [Specific feature]
Expected: [Specification from CONSISTENCY_LOCK.md]

DO NOT proceed until PASS achieved.
```

---

## 📚 HAIR STYLE CODES (KAI)

| Code | Style | Use When |
|------|-------|----------|
| KAI-HAIR-01 | Freeform afro | Casual, relaxed scenes |
| KAI-HAIR-02 | Box braids | Formal, academic settings |
| KAI-HAIR-03 | Under beanie | Cold weather, guarded mood |
| KAI-HAIR-04 | Starter locs | Character growth moments |
| KAI-HAIR-05 | Tapered/braided back | Clean, simple look |

---

## 🎯 EXPRESSION CODES

### LUNA
| Code | Expression |
|------|------------|
| LUNA-EXP-01 | Neutral, soft gaze |
| LUNA-EXP-02 | Closed smile, warm |
| LUNA-EXP-03 | Open smile, joyful |
| LUNA-EXP-04 | Serious, focused |
| LUNA-EXP-05 | Contemplative, distant |

### KAI
| Code | Expression |
|------|------------|
| KAI-EXP-01 | Neutral, intense |
| KAI-EXP-02 | Slight smirk |
| KAI-EXP-03 | Serious, jaw set |
| KAI-EXP-04 | Contemplative |
| KAI-EXP-05 | Intense stare |

---

## 💬 DIALOGUE FORMAT

```
PANEL [Number]
CHARACTER: [Luna/Kai]
EXPRESSION: [EXP code]
POSE: [Description]
DIALOGUE: "[Text]"
SFX: [Sound effect if any]
NOTES: [Camera angle, focus, etc.]
```

---

## 🖼️ COMPOSITION CODES

| Code | Shot Type |
|------|-----------|
| SHOT-01 | Close-up (face) |
| SHOT-02 | Medium shot (waist up) |
| SHOT-03 | Full body |
| SHOT-04 | Over-shoulder |
| SHOT-05 | Two-shot (both characters) |
| SHOT-06 | Establishing (environment) |

---

*Quick Reference v1.0*
*For rapid AI prompting without full file reference*
