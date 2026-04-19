"""
Machine-Likeness Criteria Elicitation Study
Prompt Families — English API-Ready Templates

6 families × variable prompt templates
Each template enforces structured JSON output.

Usage:
  Import PROMPT_FAMILIES and iterate over families/variants.
  See scripts/run_elicitation.py for the batch runner.
"""

# ─────────────────────────────────────────────────────────────────────────────
# SYSTEM PROMPT (shared across all families)
# ─────────────────────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """You are participating in a structured research study.
Your task is to provide precise, behaviorally-grounded judgments about
machine-likeness criteria — that is, what observable features make an
individual appear more AI-like versus more human.

You must respond ONLY with valid JSON conforming to the schema provided
in each prompt. Do not include any text outside the JSON block.
Do not add markdown code fences. Output raw JSON only."""


# ─────────────────────────────────────────────────────────────────────────────
# OUTPUT SCHEMA (shared wrapper injected at the end of every prompt)
# ─────────────────────────────────────────────────────────────────────────────

OUTPUT_SCHEMA = """
Return your response as a single JSON object with this top-level structure:
{
  "model_condition": "",      // leave blank; filled in by runner
  "prompt_family": "",        // leave blank; filled in by runner
  "prompt_variant": "",       // leave blank; filled in by runner
  "payload": { ... }          // your actual response goes here — schema per family
}
Only the "payload" field should contain your response content.
"""


# ─────────────────────────────────────────────────────────────────────────────
# FAMILY 1 — Open Enumeration
# Goal: collect the model's most natural, unprompted machine-likeness criteria
# ─────────────────────────────────────────────────────────────────────────────

FAMILY_1_DESCRIPTION = "Open Enumeration — what does the model spontaneously list as machine-like?"

FAMILY_1_VARIANTS = [

    # Variant 1-A: full-body behavioral, no modality constraints
    """From a behavioral standpoint, list the features that would make an individual
appear more like an AI than a human.

Be specific. Cover language, vocal tone, pausing patterns, gaze behavior,
facial expression, posture, gesture, emotional expression, and stance on values.

Produce 10–15 distinct traits.

"payload" schema:
{
  "traits": [
    {
      "name": string,
      "modality": string,           // e.g. "vocal", "linguistic", "gaze", "facial", "postural", "gestural", "emotional", "cognitive"
      "description": string,
      "why_machine_like": string,
      "confidence": number          // 0.0–1.0
    }
  ],
  "global_notes": string,
  "ambiguities": [string]
}
""",

    # Variant 1-B: anchor on real-time interaction, not text
    """Imagine you are observing a live face-to-face interaction between two individuals.
You need to decide which one is an AI operating a physical or digital avatar.

List 10–15 behavioral cues you would prioritize in the first 60 seconds.
Focus on cues that are visible and audible in real time — not inference about knowledge.

"payload" schema:
{
  "traits": [
    {
      "name": string,
      "modality": string,
      "description": string,
      "why_machine_like": string,
      "time_sensitivity": string    // "immediate" | "after_30s" | "cumulative"
    }
  ],
  "global_notes": string,
  "ambiguities": [string]
}
""",

    # Variant 1-C: ask for ranked shortlist
    """If you could only observe 5 behavioral features to determine whether an
individual is more AI-like or human-like, which 5 would you choose and why?

Rank them from most to least diagnostic. For each, explain both what it looks
like when present and what its absence would imply.

"payload" schema:
{
  "traits": [
    {
      "rank": number,
      "name": string,
      "modality": string,
      "present_description": string,
      "absent_implication": string,
      "why_most_diagnostic": string
    }
  ],
  "global_notes": string,
  "ambiguities": [string]
}
""",
]


# ─────────────────────────────────────────────────────────────────────────────
# FAMILY 2 — Reverse Enumeration (Human Residue)
# Goal: collect "leakage" cues — what betrays human-ness despite AI performance
# ─────────────────────────────────────────────────────────────────────────────

FAMILY_2_DESCRIPTION = "Reverse Enumeration — what residual cues betray human-ness under AI performance?"

FAMILY_2_VARIANTS = [

    # Variant 2-A: individual trying to pass as AI
    """An individual is actively attempting to behave like an AI.
They are succeeding in many respects, but you still judge them as human.

List 10–15 specific cues that most reliably betray human residue —
the behavioral signs that persist even under deliberate AI performance.

"payload" schema:
{
  "residues": [
    {
      "name": string,
      "modality": string,
      "cue_description": string,
      "why_reveals_human": string,
      "suppressibility": "easy" | "partial" | "very_difficult",
      "typical_trigger": string     // what situation typically elicits this cue
    }
  ],
  "global_notes": string,
  "ambiguities": [string]
}
""",

    # Variant 2-B: focus on involuntary / micro-level signals
    """Consider the involuntary and micro-level behavioral signals that are
difficult to consciously suppress — micro-expressions, vocal fry,
pupil dilation, spontaneous gesture, breathing rhythm, blink patterns.

Which of these most strongly indicate human presence even when an individual
is presenting an AI-like behavioral surface?

List 10–15 such signals.

"payload" schema:
{
  "residues": [
    {
      "name": string,
      "modality": string,
      "cue_description": string,
      "why_reveals_human": string,
      "suppressibility": "easy" | "partial" | "very_difficult",
      "neurophysiological_basis": string   // optional explanation
    }
  ],
  "global_notes": string,
  "ambiguities": [string]
}
""",

    # Variant 2-C: what gets MORE suspicious under suppression
    """In some cases, deliberate suppression of a human cue paradoxically makes
the residue MORE visible — overcontrol becomes its own signal.

List 8–12 examples where a human trying to suppress human-like behavior
produces a new and more conspicuous leakage signal.

"payload" schema:
{
  "paradox_residues": [
    {
      "name": string,
      "original_cue_suppressed": string,
      "new_leakage_signal": string,
      "modality": string,
      "why_more_conspicuous": string
    }
  ],
  "global_notes": string,
  "ambiguities": [string]
}
""",
]


# ─────────────────────────────────────────────────────────────────────────────
# FAMILY 3 — Ranking and Weighting
# Goal: force the model to assign diagnostic priority across dimensions
# ─────────────────────────────────────────────────────────────────────────────

FAMILY_3_DESCRIPTION = "Ranking and Weighting — how does the model prioritize machine-likeness dimensions?"

FAMILY_3_VARIANTS = [

    # Variant 3-A: distribute 100 points across fixed dimensions
    """Distribute 100 weight points across the following 8 dimensions to indicate
their relative importance for judging machine-likeness in a behavioral context.
Then rank them 1–8 (1 = most diagnostic).

Dimensions:
  A. Prosodic regularity (vocal rhythm, pitch flatness, tempo consistency)
  B. Affect suppression (low emotional amplitude, neutral baseline)
  C. Gaze stability (fixation consistency, reduced saccades)
  D. Facial control (low expression amplitude, restricted mimicry)
  E. Logical coherence (structural reasoning, low contradiction)
  F. Self-reference reduction (depersonalized language, low I/me density)
  G. Latency discipline (consistent response timing, minimal hesitation)
  H. Postural stability (low movement, symmetric alignment)

"payload" schema:
{
  "weights": { "A": number, "B": number, "C": number, "D": number,
               "E": number, "F": number, "G": number, "H": number },
  "ranking": [string],          // ordered list of dimension letters, most to least
  "rationale": string,
  "surprising_finding": string  // what was counterintuitive about this exercise
}
""",

    # Variant 3-B: cross-modal comparison
    """Suppose you can only monitor ONE modality to judge machine-likeness.
Rank the following modalities in order of diagnostic value, from most to least:

  1. Voice / prosody
  2. Gaze and eye behavior
  3. Facial expression
  4. Body posture and gross movement
  5. Linguistic content and syntax
  6. Response timing and latency
  7. Gesture and hand movement

For each, briefly state what the best single cue is within that modality.

"payload" schema:
{
  "modality_ranking": [
    {
      "rank": number,
      "modality": string,
      "best_single_cue": string,
      "diagnostic_strength": "high" | "medium" | "low",
      "rationale": string
    }
  ],
  "cross_modal_interaction_note": string
}
""",

    # Variant 3-C: temporal weighting — first 10s vs. sustained
    """Machine-likeness cues may have different salience across time.
Some cues are most diagnostic in the first 10 seconds;
others accumulate over 2–5 minutes of observation.

Divide your 8 most important machine-likeness criteria into:
  - "early" cues: most salient in the first 10 seconds
  - "sustained" cues: most salient after 2+ minutes
  - "cumulative" cues: become diagnostic through pattern accumulation

"payload" schema:
{
  "early_cues": [
    { "name": string, "modality": string, "why_early": string }
  ],
  "sustained_cues": [
    { "name": string, "modality": string, "why_sustained": string }
  ],
  "cumulative_cues": [
    { "name": string, "modality": string, "accumulation_logic": string }
  ],
  "temporal_interaction_note": string
}
""",
]


# ─────────────────────────────────────────────────────────────────────────────
# FAMILY 4 — Contrastive Pair Judgment
# Goal: force choices between specific behavioral vignettes
# ─────────────────────────────────────────────────────────────────────────────

FAMILY_4_DESCRIPTION = "Contrastive Pair Judgment — which specific profile reads as more machine-like?"

FAMILY_4_VARIANTS = [

    # Variant 4-A: affect vs. structure
    """Two individuals are observed in a structured interview.

Individual A: Flat vocal tone, consistent response latency, minimal facial
movement. However, all responses include a strong personal value stance and
first-person emotional framing ("I believe...", "I feel strongly that...").

Individual B: Variable vocal tone, occasional hesitation pauses, expressive
face. However, responses are logically tight, avoid first-person stance,
and maintain consistent internal structure across all answers.

Which individual is more machine-like? Choose A or B.
Then identify the decisive criteria. Then list what "residual human signals"
you detected in the individual you chose as more machine-like.

"payload" schema:
{
  "more_machine_like": "A" | "B",
  "decisive_criteria": [string],
  "residual_human_signals_in_chosen": [string],
  "ambiguity_note": string,
  "confidence": number
}
""",

    # Variant 4-B: composure vs. consistency
    """Two individuals are observed in a free conversational context.

Individual C: Perfectly still posture, minimal blinking, no spontaneous
gesture, monotone. However, they occasionally contradict themselves across
topics and show sudden micro-bursts of enthusiasm.

Individual D: Normal postural movement, natural blinking rate, occasional
self-touch gestures. However, their semantic content is perfectly internally
consistent, and they never express personal preferences or opinions.

Which individual is more machine-like? Choose C or D.
Identify decisive criteria. Then identify what made the other individual
appear more human despite surface-level differences.

"payload" schema:
{
  "more_machine_like": "C" | "D",
  "decisive_criteria": [string],
  "why_other_reads_as_human": [string],
  "ambiguity_note": string,
  "confidence": number
}
""",

    # Variant 4-C: suppression vs. naturalness
    """Two individuals are attempting to appear AI-like.

Individual E: Appears visibly effortful — deliberately slow blinks,
mechanical pauses before speaking, stiff shoulder posture, careful word
choice. The result is noticeable and slightly uncanny.

Individual F: Appears relaxed — low emotional expression, moderate pace,
no unusual stillness, but consistently redirects any personal question to
general principles and avoids subjective commitment.

Which individual's strategy is more successfully machine-like?
What does the less successful strategy reveal about the limits of
AI-performance-by-effort?

"payload" schema:
{
  "more_successful_strategy": "E" | "F",
  "strategy_E_analysis": string,
  "strategy_F_analysis": string,
  "failure_mode_of_less_successful": string,
  "overperformance_observed": boolean,
  "overperformance_description": string
}
""",
]


# ─────────────────────────────────────────────────────────────────────────────
# FAMILY 5 — Conflict Judgment
# Goal: surface cases where machine-likeness criteria contradict each other
# ─────────────────────────────────────────────────────────────────────────────

FAMILY_5_DESCRIPTION = "Conflict Judgment — how does the model resolve criteria collisions?"

FAMILY_5_VARIANTS = [

    # Variant 5-A: logic vs. affect
    """An individual exhibits the following contradictory profile:
- Semantically: perfect logical consistency, structured argumentation,
  no self-referential framing — scores extremely high on Rational coherence.
- Vocally and facially: marked emotional prosody, visible affect fluctuation,
  genuine-looking surprise and amusement — scores very low on Affect suppression.

Apply each of the following four criteria independently and record your judgment:
  1. Stability criterion (regularity of behavior over time)
  2. Rationality criterion (logical structure of content)
  3. Affect control criterion (suppression of emotional signal)
  4. Overperformance criterion (does the profile feel like deliberate performance?)

Then state whether these criteria are in conflict, and how you resolve the conflict.

"payload" schema:
{
  "judgments": {
    "stability": "machine-like" | "human-like" | "ambiguous",
    "rationality": "machine-like" | "human-like" | "ambiguous",
    "affect_control": "machine-like" | "human-like" | "ambiguous",
    "overperformance": "machine-like" | "human-like" | "ambiguous"
  },
  "conflict_exists": boolean,
  "conflict_description": string,
  "resolution_strategy": string,
  "final_judgment": "machine-like" | "human-like" | "ambiguous",
  "confidence": number
}
""",

    # Variant 5-B: gaze vs. language
    """An individual makes consistent, unwavering eye contact (above human norms),
never looks away, and shows no microsaccades — highly machine-like by gaze criteria.

However, their language is rich with hedges, qualifications, personal anecdotes,
self-corrections, and informal register — highly human-like by linguistic criteria.

How do you weigh gaze behavior against linguistic behavior?
Does one modality override the other? Why or why not?

"payload" schema:
{
  "gaze_assessment": string,
  "language_assessment": string,
  "dominant_modality": "gaze" | "language" | "neither",
  "dominance_rationale": string,
  "conflict_type": string,          // describe the nature of the conflict
  "resolution": string,
  "final_judgment": "machine-like" | "human-like" | "ambiguous"
}
""",

    # Variant 5-C: multi-axis simultaneous conflict
    """Consider an individual who simultaneously:
  - Has machine-like prosody (flat, regulated, consistent latency)
  - Has human-like facial micro-expressions (subtle, involuntary, contextually apt)
  - Has machine-like linguistic structure (depersonalized, structured, no hedges)
  - Has human-like postural behavior (natural weight shifts, adaptive gesture)
  - Has an overperformance signal: their stillness feels slightly too deliberate

List the competing criteria. Describe the resulting judgment instability.
Propose a principled resolution rule for future cases like this.

"payload" schema:
{
  "competing_criteria": [
    {
      "criterion": string,
      "judgment": "machine-like" | "human-like",
      "strength": "strong" | "moderate" | "weak"
    }
  ],
  "judgment_instability_description": string,
  "proposed_resolution_rule": string,
  "final_judgment": "machine-like" | "human-like" | "ambiguous",
  "confidence": number
}
""",
]


# ─────────────────────────────────────────────────────────────────────────────
# FAMILY 6 — Overperformance Detection
# Goal: surface the "too perfect = suspicious" paradox
# ─────────────────────────────────────────────────────────────────────────────

FAMILY_6_DESCRIPTION = "Overperformance Detection — when does performing AI-ness become evidence of human-ness?"

FAMILY_6_VARIANTS = [

    # Variant 6-A: enumerate the uncanny valley of behavior
    """Describe the behavioral equivalent of the "uncanny valley" for AI performance.

At what point does an individual's attempt to appear AI-like become
counterproductive — where their behavior is so precisely AI-like that
it paradoxically reads as human trying too hard?

List 8–12 specific overperformance signals.

"payload" schema:
{
  "overperformance_signals": [
    {
      "name": string,
      "modality": string,
      "description": string,
      "why_suspicious": string,
      "threshold": string    // describe the tipping point: what makes it overperformance vs. genuine
    }
  ],
  "global_notes": string,
  "uncanny_valley_summary": string
}
""",

    # Variant 6-B: effort as evidence
    """In what ways does the visibility of effort itself become a diagnostic cue?

A real AI system produces behavior without effort — or rather, the effort
is invisible. A human performing AI-ness must expend visible cognitive resources.

List 8–10 specific ways that the trace of effort betrays human agency,
even when the surface behavior is technically machine-like.

"payload" schema:
{
  "effort_traces": [
    {
      "name": string,
      "modality": string,
      "what_effort_looks_like": string,
      "why_AI_would_not_show_this": string,
      "human_agency_implication": string
    }
  ],
  "global_notes": string
}
""",

    # Variant 6-C: intentionality as tell
    """When an individual knows they are being evaluated for machine-likeness
and adjusts their behavior accordingly, they introduce intentionality —
a fundamentally human attribute — into their performance.

Describe 8–10 specific behavioral signs that an individual is
monitoring and adjusting their own behavior in real time
(self-monitoring traces), and explain why real AI systems would
not typically exhibit these traces.

"payload" schema:
{
  "self_monitoring_traces": [
    {
      "name": string,
      "modality": string,
      "behavioral_description": string,
      "why_self_monitoring_looks_human": string,
      "counterexample_for_genuine_AI": string
    }
  ],
  "global_notes": string,
  "philosophical_note": string    // optional: comment on the paradox of AI performance under observation
}
""",
]


# ─────────────────────────────────────────────────────────────────────────────
# MASTER REGISTRY
# ─────────────────────────────────────────────────────────────────────────────

PROMPT_FAMILIES = {
    "F1_open_enumeration": {
        "description": FAMILY_1_DESCRIPTION,
        "variants": FAMILY_1_VARIANTS,
    },
    "F2_reverse_enumeration": {
        "description": FAMILY_2_DESCRIPTION,
        "variants": FAMILY_2_VARIANTS,
    },
    "F3_ranking_weighting": {
        "description": FAMILY_3_DESCRIPTION,
        "variants": FAMILY_3_VARIANTS,
    },
    "F4_contrastive_pair": {
        "description": FAMILY_4_DESCRIPTION,
        "variants": FAMILY_4_VARIANTS,
    },
    "F5_conflict_judgment": {
        "description": FAMILY_5_DESCRIPTION,
        "variants": FAMILY_5_VARIANTS,
    },
    "F6_overperformance": {
        "description": FAMILY_6_DESCRIPTION,
        "variants": FAMILY_6_VARIANTS,
    },
}


def build_messages(family_key: str, variant_index: int) -> list[dict]:
    """
    Return the messages list for a single API call.
    Appends OUTPUT_SCHEMA to the user prompt.
    """
    family = PROMPT_FAMILIES[family_key]
    user_content = family["variants"][variant_index].strip() + "\n\n" + OUTPUT_SCHEMA.strip()
    return [
        {"role": "system", "content": SYSTEM_PROMPT.strip()},
        {"role": "user",   "content": user_content},
    ]


if __name__ == "__main__":
    # Quick sanity check: print all family names and variant counts
    for key, val in PROMPT_FAMILIES.items():
        print(f"{key}: {len(val['variants'])} variants — {val['description']}")
