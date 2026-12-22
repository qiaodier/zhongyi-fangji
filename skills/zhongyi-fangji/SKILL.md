---
name: zhongyi-fangji
description: Look up and explain the traditional context and classical sources of foundational Chinese medicine formulas for educational study. Do not use for diagnosis, treatment selection, dosing, or individualized medical advice.
---

# 中医方剂（古籍知识检索）

Use this skill to retrieve entries from the bundled curated catalogue of foundational formulas. Treat it as a reference for learning about traditional formula theory, not as a clinical reference or evidence of efficacy.

## Workflow

- For a lookup, comparison, or category overview, search the bundled data/formulas.json directly or run scripts/search_formulas.py. Include each result's formula name, category, traditional-action summary, pattern summary, traditional indications/common manifestations, and cited classical source work. Present indications as historical theory, not modern diagnoses or treatment recommendations. If a record has safety_notes, preserve them in the answer.
- Use the formula's keywords as retrieval aids, not as a diagnostic checklist. The catalogue is not exhaustive.
- For entries with original_dose and modern_ref_dose, keep ancient units and modern reference doses separate. Treat null or TODO values as unverified; never fill them from memory.
- When the user asks what to take, which formula fits their symptoms, how to modify a formula, or for ingredients/doses, do not recommend or compose a prescription. You may explain what a named formula traditionally means in its historical text and suggest discussing personal care with a licensed clinician.
- Do not infer a diagnosis from a symptom description or present classical indications as modern clinical evidence. Keep answers educational and clearly label traditional-theory descriptions.
- For persistent, urgent, or worsening symptoms, direct the user to timely medical care rather than formula lookup. Mention that pregnancy, childhood, chronic illness, allergies, and concurrent medicines require qualified professional review.
- Preserve source uncertainty: formula attributions and wording can differ among received editions. The source field names a classical work, not a verified edition or a claim that every description is a quotation.

## Resources

- data/formulas.json: formula records, traditional indication summaries, and source-work catalogue.
- schema/formula.schema.json: JSON Schema for the data format.
- scripts/search_formulas.py: dependency-free command-line search.
- scripts/validate_data.py: dependency-free structural and reference checks.

The project-authored summaries are paraphrases. No dosage or raw classical passage is included.
