# Proposed human–AI collaboration study (not conducted)

**Draft for institutional ethics review; no recruitment or participant data collection has occurred.**
Research setting: ILIN, Hochschule Karlsruhe, vacancy 6195. All tasks involve fictional administrative records, not actual workplace safety or environmental decisions.

## Questions and hypotheses

- RQ1: Does evidence-linked, audience-adaptive explanation improve correct routing and appropriate reliance relative to a model-only interface?
- RQ2: Does explicit verification and a human decision workflow improve error detection without excessive time or workload?
- RQ3: Does brief feedback improve knowledge retention and transfer to new synthetic cases?
- H1: Evidence-linked explanation increases comprehension. H2: Verification increases appropriate rejection of incorrect recommendations. H3: Microlearning improves later transfer scores. These are hypotheses, not results.

## Design

Within-participant randomized, counterbalanced crossover with three matched task blocks:
A: model suggestion and confidence only; B: suggestion, source passages, audience-adaptive explanation; C: B plus verification state and explicit approve/reject/request/override controls. All conditions collect a final routing decision and rationale in a separate research form; no action executes. The dashboard demonstrates C; a dedicated study interface for A/B/C and data collection is future work. Do not use the benchmark dashboard as a participant trial interface without hiding ground truth, metrics, and audit history.

Use different, difficulty-matched case sets with balanced correct/incorrect model suggestions and complete/incomplete evidence; stratify by class and confidence. Randomize condition order using six permutations; rotate equivalent case blocks separately. Include a short practice block and washout/rest periods. Avoid reusing the same cases across conditions. Record order, prior AI/QHSE familiarity and chosen explanation audience. A pilot of 8–12 consenting adults estimates variance, timing, readability and feasibility; it is not confirmatory. Determine confirmatory sample size from preregistered smallest meaningful effect, within-person variance/correlation and simulation of the primary mixed model; no unsubstantiated power claim. Recruit adults with and without QHSE familiarity, including nontechnical users; avoid recruiting direct reports through managers.

## Task and measures

Participants choose the records category or request further evidence, indicate whether they relied on the AI suggestion, and give a brief reason. Separate synthetic reference routing from a second adjudicated evidence-sufficiency reference. Two independent QHSE-informed reviewers should adjudicate task cases; resolve disagreements before the trial. 
- Primary: appropriate reliance on AI (accept correct, reject or correct incorrect; analyze separately). Report routing accuracy and evidence-sufficiency decisions separately, with abstentions explicitly counted and denominators stated.
- Secondary: comprehension of rationale/source/uncertainty (scored objective questions), time on task, override frequency, subjective trust (pre/post, avoid interpreting trust as correctness), perceived workload (e.g. NASA-TLX if licensed/appropriate), usability and confidence.
- Learning: pretest, immediate posttest, and optional one-week delayed novel-case transfer. Randomize feedback versus equivalent no-feedback practice in a separate exploratory phase, balance condition exposure; use new items and preregister scoring.
- Qualitative: optional interview about barriers and accessibility. Never infer worker competence or evaluate job performance from study data.

## Analysis plan

Preregister primary outcome, exclusion rules (withdrawal, technical failure, incomplete task), minimum meaningful effect and planned contrasts B–A and C–B. Fit mixed-effects logistic regression with condition, case difficulty, correctness of AI, order and prior familiarity as fixed effects, participant and case random intercepts; add random slopes if identifiable. Analyze time on log scale or robust paired summaries. Report effect sizes and 95% confidence intervals, multiplicity adjustment (Holm for two primary contrasts), missing-data sensitivity, and distinguish exploratory subgroup analyses. Report participant flow and uncertainty, not only p-values. Avoid treating every repeated trial as an independent participant. Share only aggregate results or explicitly consented de-identified material.

## Ethics and governance

Obtain approval from the responsible institutional ethics/data-protection processes before recruitment. Use plain-language information, informed consent, voluntary participation, withdrawal without penalty, equitable compensation independent of performance, accessibility accommodations and breaks. Make clear that AI can err, cases are synthetic, and no suggestions are real safety advice. No deception or undisclosed recording. Avoid collecting employer names, actual incidents, health data, real personnel data or actual workplace records. Use random participant IDs, keep contact/consent records separately under restricted access, encrypt research storage, and define role-based permissions. Discuss applicable data protection law and retention with the institution; propose deleting identifiable contact data once follow-up/withdrawal closes and retaining pseudonymized study data only for the institution-approved period. Define withdrawal cutoff before irreversible anonymization and explain it in consent. Provide participant contact and complaint channels in approved documents. No external LLM calls with participant input.

## Draft participant information and consent checklist

Purpose: investigate how different AI explanations and review workflows affect decisions on fictional records. Approximate session duration: 45–60 minutes, refined after pilot. Risks: task frustration, fatigue or discomfort with AI errors. No employment consequences. Participants can skip a question or stop at any time. Provide institution-approved investigator and ethics contact, compensation, data-retention and withdrawal details before signing. Consent separately to participation, optional interview/recording, optional follow-up, and any sharing of anonymized quotations. Do not launch until approval and accessible study materials are in place.

## Proposed pseudonymized trial CSV fields

participant_id, condition, block_order, case_id, reference_route, ai_route_correct, evidence_sufficient, final_route, reliance_decision, task_correct, rationale_code, comprehension_score, duration_seconds, confidence_rating, workload_rating, audience, feedback_arm, session_phase

The local review database is illustrative, not a validated research-data platform; it does not implement consent, authentication, anonymization or trial randomization.
