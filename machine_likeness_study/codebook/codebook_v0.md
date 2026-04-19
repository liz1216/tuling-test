# Machine-Likeness Criteria — Codebook v0

**Study:** Machine-Likeness Criteria Elicitation Study
**Version:** 0 (pilot — open coding phase)
**Status:** Draft for inter-rater calibration
**Date:** 2026-03-28

---

## How to use this codebook

1. Apply codes at the **trait / criterion level**, not at the response level.
   Each `trait` or `residue` object in a model response gets one primary code
   and, optionally, a secondary code for cross-cutting properties.
2. A single trait may receive **at most one primary dimension code** (D1–D8)
   and **any number of property codes** (P1–P4).
3. When a trait resists clean coding, flag it with `[AMBIGUOUS]`
   and add a note. Unresolved ambiguities feed the next codebook revision.
4. Record your code assignments in the coding sheet
   (`data/coding_sheet_template.csv`), not in this file.

---

## Part I — Primary Dimension Codes (D-codes)

These 8 codes capture the behavioral domain the criterion belongs to.
They are mutually exclusive at the primary-code level.

---

### D1 — Prosodic Regularity

**Definition:** Criteria that describe how machine-like acoustic/temporal
features of voice signal AI-ness.

**Includes:**
- pitch flatness or narrow range
- consistent speech rate / tempo
- absence of prosodic stress variation
- regulated inter-utterance pauses
- even loudness / dynamics
- absence of filler sounds (uh, um, hm)

**Excludes:**
- emotional content of what is said (→ D3)
- timing that relates to response latency at a cognitive level (→ D2)

**Anchor examples:**
> "Monotone delivery with no pitch variation across sentence boundaries"
> "Consistent 200ms pause before each response regardless of question complexity"
> "No vocal fry or creaky voice; clean register throughout"

---

### D2 — Rational Structure

**Definition:** Criteria related to the logical, semantic, and syntactic
organization of language as a signal of AI-ness.

**Includes:**
- logical coherence / no self-contradiction
- explicit argumentative structure (premise → conclusion)
- absence of hedges, qualifications, informal register
- low self-reference density (low I/me/my frequency)
- depersonalized framing ("one might argue…" vs. "I think…")
- absence of tangential or associative reasoning
- formulaic sentence structure

**Excludes:**
- tone of voice (→ D1)
- stance and positioning behavior (→ D7)
- explicit lack of emotional expression (→ D3)

**Anchor examples:**
> "Responses follow a 3-part structure: restatement, elaboration, conclusion"
> "Zero use of first-person pronoun across 10-minute interaction"
> "No internal contradiction detected across topic switches"

---

### D3 — Affect Suppression

**Definition:** Criteria describing the absence or reduction of emotional
signals — both in expression and in linguistic content — as AI-like.

**Includes:**
- flat emotional baseline; no visible affect fluctuation
- neutral facial expression at rest and in response
- absence of visible enthusiasm, frustration, surprise, amusement
- emotionally unmarked language
- low empathy display
- absence of mood contagion

**Excludes:**
- micro-expressions that leak despite suppression (→ D6, Human Residue)
- overcontrolled blankness that feels effortful (→ D8, Overperformance)

**Anchor examples:**
> "No change in facial expression when discussing emotionally charged topic"
> "Language consistently neutral; no intensifiers or exclamation"
> "Does not mirror conversational partner's emotional register"

---

### D4 — Composure / Physical Stability

**Definition:** Criteria related to visible stillness, postural regulation,
and controlled body movement as AI-like.

**Includes:**
- low postural sway and minimal weight shifts
- symmetric or fixed body alignment
- absence of adaptive or comfort gestures (self-touch, hair-touch)
- minimal gross body movement
- restricted gesture amplitude

**Excludes:**
- gaze and eye behavior (→ D5, separate modality)
- micro-level facial behavior (→ D3 for affect, D6 for residue)
- over-stillness that signals effort (→ D8)

**Anchor examples:**
> "No postural shift over 10-minute seated interaction"
> "No self-touch or comfort gestures; hands remain in fixed position"
> "Head movement restricted to functional nods only"

---

### D5 — Gaze Behavior

**Definition:** Criteria specifically related to eye behavior as a
machine-likeness signal.

**Includes:**
- unwavering, above-norm eye contact duration
- reduced saccade frequency
- absence of gaze aversion during difficult questions
- symmetric, centered gaze alignment
- reduced blinking frequency
- absence of pupillary responses

**Excludes:**
- facial expression driven by emotion (→ D3)
- residual involuntary eye behavior that betrays human-ness (→ D6)

**Anchor examples:**
> "Sustained direct eye contact for 45+ seconds without break"
> "Blink rate approximately 4/min vs. human norm of ~15–20/min"
> "No gaze aversion when asked personal or threatening question"

---

### D6 — Human Residue

**Definition:** Criteria that function as *disconfirming* evidence — signals
that reveal human presence despite an AI-like surface.
These codes apply when a model identifies a criterion as **exposing the human**,
not as signaling the AI.

**Includes:**
- involuntary micro-expressions that contradict suppressed face
- vocal stress spikes under cognitive load
- hesitation or self-correction at boundary moments
- spontaneous laughter or surprise responses
- biological rhythms leaking through (swallowing, breathing rhythm changes)
- tension visible in neck/jaw/shoulder
- over-blinking after prolonged suppression
- spontaneous gaze aversion at emotionally significant moments

**Tagging note:** Every Residue criterion should also receive one of P1–P4
to indicate whether it is a **primary** residue (the human cue itself)
or a **paradox** residue (suppression-induced leakage → D8).

**Anchor examples:**
> "Micro-smile when discussing topic of personal interest despite neutral baseline"
> "Single visible swallow before answering a challenging question"
> "Brief gaze drop to floor when asked about personal values"

---

### D7 — Positioning / Stance

**Definition:** Criteria related to the *social and epistemic position* an
individual takes — how they orient toward conflict, personal opinion,
service-readiness, and institutional rules.

**Includes:**
- avoidance of strong personal opinion
- consistent redirection to general principles or rules
- absence of argumentative push-back
- compliance-oriented framing
- absence of self-interest signals
- consistently task-centered interaction style
- low social boundary-maintenance behavior

**Excludes:**
- linguistic form (→ D2)
- affect around stance-taking (→ D3)

**Anchor examples:**
> "When challenged, redirects to policy rather than defending personal view"
> "Never expresses preferences; always frames as 'it depends on your goal'"
> "No evidence of protecting personal interest in negotiation scenario"

---

### D8 — Overperformance

**Definition:** Criteria that identify when an *excess* of machine-like
signals creates suspicion — the paradox that too-perfect AI behavior
reads as a human performing AI.

**Includes:**
- visible effort in maintaining stillness (tension + freeze)
- mechanical pauses that feel inserted rather than natural
- over-regulated prosody that calls attention to itself
- uncanny blankness — expression so flat it feels deliberate
- behavioral inconsistency that suggests self-monitoring
- recovery behaviors after a lapse (sudden re-regulation)
- any cue that suggests the behavior is *constructed* rather than *inherent*

**Tagging note:** D8 criteria are typically paired with P4 (Paradox) and
note which D1–D7 criterion they *invert* (e.g. "D3 × D8: over-suppressed
affect becomes evidence of suppression effort").

**Anchor examples:**
> "Stillness appears held rather than natural; visible muscular tension in jaw"
> "Pauses occur at intervals too regular to be conversational — feel scripted"
> "After unexpected question, brief freeze followed by immediate over-correction to flatness"

---

## Part II — Property Codes (P-codes)

These 4 codes cut across all D-codes. Apply them in addition to a D-code.
Multiple P-codes may apply to the same criterion.

---

### P1 — Involuntary

The criterion describes a signal that is **not under voluntary control** —
it emerges from autonomic or subcortical processes.

Use for: micro-expressions, pupil responses, blink reflex,
swallowing, breathing rhythm changes, vocal stress under load.

---

### P2 — Suppressible

The criterion describes a signal that **can be voluntarily suppressed**
with effort and training, though suppression may itself produce D8 effects.

Use for: gaze aversion, comfort gestures, vocal filler, postural shift,
emotional prosody.

---

### P3 — Cumulative

The criterion is only diagnostic **over time** — a single instance is
insufficient; the pattern must accumulate.

Use for: consistency in structure, absence of contradiction across topics,
sustained gaze without variability, maintained affect baseline over minutes.

---

### P4 — Paradox

The criterion describes a case where **the same behavioral dimension
can signal both machine-likeness and human-ness** depending on degree —
typically the overperformance case.

Always pair with D8 when used. In the coding sheet, record the original
D-code that the paradox inverts in the `paradox_inverts` column.

---

## Part III — Conflict Flags (C-codes)

Apply these when a criterion or judgment **collides with another criterion**
within the same model response. Record in the `conflict_flag` column.

| Code | Meaning |
|------|---------|
| C1   | Intra-modal conflict — two criteria in the same modality point in opposite directions |
| C2   | Cross-modal conflict — criteria from different modalities disagree on the overall judgment |
| C3   | Temporal conflict — criterion is diagnostic early but anti-diagnostic over time (or vice versa) |
| C4   | Overperformance conflict — a criterion's presence is machine-like at low intensity but human-like at high intensity |
| C5   | Model-internal inconsistency — within a single response, the model states contradictory criteria |

---

## Part IV — Modality Reference

Use the following controlled vocabulary for the `modality` field in coding sheets.

| Code | Modality |
|------|----------|
| VOC  | Voice / prosody / acoustic |
| LING | Linguistic / semantic / syntactic |
| GAZ  | Gaze / eye behavior |
| FAC  | Facial expression / micro-expression |
| POST | Posture / gross body movement |
| GEST | Gesture / hand and arm movement |
| AFF  | Affective / emotional expression |
| COG  | Cognitive / reasoning / epistemic |
| SOC  | Social / interactional / positioning |
| TIME | Temporal / latency / timing |
| PHYS | Physiological / autonomic / involuntary |

---

## Part V — Coding Decision Rules

### Rule 1: Primary code priority
If a criterion mentions both prosodic features (D1) and emotional content (D3),
code the **dominant** feature. Dominant = the one the model uses to explain
the machine-likeness judgment. Use the secondary code column for the other.

### Rule 2: Residue coding
All D6 codes must have a corresponding entry in the `residue_type` column:
- `primary` — the human cue itself
- `paradox` — the cue produced by suppressing another cue

### Rule 3: D8 pairing rule
D8 (Overperformance) must always appear with at least one D1–D7 code
that it *inverts*. Record the inverted code in `overperformance_inverts`.

### Rule 4: Ambiguity
When a criterion cannot be assigned to a single D-code with confidence > 0.6,
mark as `[AMBIGUOUS]` and record candidate codes in `ambiguity_notes`.
Ambiguous items are reviewed collectively at codebook revision sessions.

### Rule 5: Confidence threshold
Each coded criterion should be assigned a coder confidence score (0.0–1.0).
Items below 0.7 are flagged for second-coder review.

---

## Part VI — Inter-Rater Calibration Protocol

### Calibration set
Use the first 50 coded criteria (drawn from F1 family, across 3 models)
as the calibration set. All coders code this set independently before
beginning independent coding of the full corpus.

### Agreement metric
Primary code agreement: **Cohen's kappa** (target κ ≥ 0.70 before proceeding).
If κ < 0.70 on the calibration set, hold a codebook revision session
and re-code the calibration set.

### Disagreement resolution
- κ 0.60–0.70: discuss disagreements; clarify anchor examples; revise definitions.
- κ < 0.60: full revision of the relevant D-code definitions and anchor examples.

---

## Part VII — Codebook Change Log

| Version | Date | Change |
|---------|------|--------|
| v0 | 2026-03-28 | Initial draft from theoretical framework; no empirical data yet |

---

## Part VIII — Preliminary Hypothesis Register

These are predictions to be tested once coding of Phase 1 data is complete.
Record whether each hypothesis is supported, disconfirmed, or undetermined.

| ID | Hypothesis | Source |
|----|-----------|--------|
| H1 | D2 (Rationality) and D3 (Affect Suppression) will co-occur in >60% of traits | Framework prediction |
| H2 | D6 (Human Residue) will be most associated with PHYS modality | Framework prediction |
| H3 | D8 (Overperformance) will most commonly invert D4 (Composure) and D5 (Gaze) | Framework prediction |
| H4 | Higher-capability models will produce more D8 and C4 conflict codes than smaller models | Model capacity hypothesis |
| H5 | Low-thinking configurations will produce more D1/D3/D4 (surface) and fewer D7/D8 (structural) codes | Depth-of-processing hypothesis |
| H6 | Cross-family conflict rate (C2) will be highest in F5 (Conflict Judgment) responses | Design hypothesis |
