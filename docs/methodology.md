# Scientific methods and research alignment

## Alignment with HKA ILIN 6195

Role: Wissenschaftlicher Mitarbeiter (m/w/d) zu „Nachvollziehbaren KI-Anwendungen und Mensch-KI-Teams“.
[Official vacancy](https://stellenangebote.extern-hs-karlsruhe.de/jobposting/be707e61c1e950a082426852b43f9726d040f0cd0). The demonstrator explores understandable AI for nontechnical users, collaborative agent workflows, workplace knowledge and learning, and human decision authority. It is independent work, not an institutional product.

| Research emphasis | Implemented evidence |
|---|---|
| Explainable AI | Plain vs technical explanations, exact top-vs-runner linear logit decomposition |
| Agentic collaboration | Knowledge retrieval, analysis, verification, explicit human gate, observable trace |
| Knowledge work | Versioned policy corpus, extractive RAG, evidence-linked proposed action |
| Workplace learning | Adaptive Adaptive appropriate-reliance exercisess with corrective feedback, human review audit |
| Experimental research | Independent splits, repeat seeds, calibration and shift tests, tampering challenge |
| Human–AI teams | Review, deferral, override and ethical study protocol; no human outcomes claimed |

## Data and modelling

Four administrative routing categories with overlapping Poisson signals, random secondary issue, and missingness indicator. Label is the latent simulated issue; not a real expert annotation. Text comes from the two observed strongest signals, with occasional misleading order under shift. Model only consumes four counts; retrieval consumes narrative separately. Missingness affects verification, not model fit. Seeds 42 and 73 each generate 1,200 training, 400 calibration, 500 test and 500 shifted cases. Split IDs are unique within each run. No real personal or workplace data.

Logistic regression on standardized counts; multiclass softmax. Temperature T fitted by minimising negative log-likelihood on calibration set only. The prediction class is unchanged by positive scalar T. Exact explanation is (w_top − w_runner)·standardized_x/T plus intercept difference/T, not causal attribution. Confidence is estimated class probability, not verified probability of actual workplace safety.

TF-IDF with unigram/bigram cosine ranking over five fictional documents. Archive is deliberately indexed to expose retrieval risk. The coordinator uses top-three hits and chooses a current document matching the predicted category; action is copied from that document (extractive RAG). The verifier checks against the local registry, including version, retrieved provenance, category and exact action. This is rule-based consistency, not independent factual verification or proof the prediction is correct. Optional LLM paraphrase is separate, untrusted, and disabled in the default workflow.

Pre-specified 0.70 confidence threshold, nonempty aligned current supporting evidence and complete case record required for review-ready status. Human decisions are recorded (not executed). Classifier-only and top-one RAG baselines emit all routes. The selective agent emits only review-ready proposals; the dashboard can display a tentative route even when deferred. Compare coverage and conditional accuracy jointly; report full population fraction both correct and emitted. Evidence support means registry/claim consistency, not real-world factual validity. Top-one retrieval metric is latent category match, even if an archived document is retrieved.

NLL and Brier (sum across classes, range 0–2) are lower-is-better. ECE uses 10 equal-width bins and is descriptive, sensitive to binning and sample size. Reliability diagrams show only nonempty bins. Coverage/risk curves vary threshold retrospectively for illustration; do not choose post-hoc thresholds and report them as held-out performance. Two seeds offer replication, not comprehensive statistical uncertainty. Shift increases background noise, decreases class signal strength, increases incomplete records and occasionally scrambles text signal order. It is synthetic distribution shift, not a real deployment estimate.

Controlled verifier challenge includes valid, wrong-category, invented, archived, altered-action, and non-retrieved sources. These are deliberately simple adversarial fixtures; passing them is not a guarantee against prompt injection, semantic hallucinations or sophisticated manipulation.

## References

- Guo et al. (2017), *On Calibration of Modern Neural Networks*, https://proceedings.mlr.press/v70/guo17a.html — temperature scaling.
- Amershi et al. (2019), *Guidelines for Human-AI Interaction*, https://www.microsoft.com/en-us/research/publication/guidelines-for-human-ai-interaction/ — user control, explanation, correction and interaction design.
- Lewis et al. (2020), *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*, https://arxiv.org/abs/2005.11401 — conceptual RAG reference; this implementation uses extraction rather than neural generation.
