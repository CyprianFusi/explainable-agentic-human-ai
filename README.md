<div align="center">
  <img src="https://raw.githubusercontent.com/CyprianFusi/genai-business-advisor/main/assets/binati_logo.png" alt="BINATI AI Logo" width="75"/><strong></strong>

  # Explainable Agentic AI and Human–AI Collaborative Decision Support

  _By **Cyprian Fusi @ BINATI AInalytics**_
</div>

**Independent research demonstrator for Hochschule Karlsruhe (HKA), ILIN, vacancy 6195 — Nachvollziehbare KI-Anwendungen und Mensch-KI-Teams.**

A CPU-first proof of concept for transparent AI assistance in synthetic administrative Quality, Health, Safety and Environment (QHSE) workflows. No actual workplace actions, recommendations about physical safety, or real personnel data.

# Potential research questions include:

1. How can agentic AI decisions be made understandable to employees without technical backgrounds?
2. Which explanation methods improve users' ability to detect incorrect AI recommendations?
3. Can verification agents improve the reliability of collaborative AI systems?
4. How can human feedback contribute to organisational knowledge development?
5. How can AI assistance promote learning rather than technological dependence?
6. Which mechanisms enable humans to maintain meaningful decision-making authority?

# Screenshots
<details>
<summary>Click to view application screenshots</summary>

![Case investigation overview](assets/ui_1.png)

<sub>**Figure 1 – Case investigation.** A held-out synthetic case with its extracted evidence, signal table and the headline outputs: suggested route, calibrated confidence and verification status. A plain/technical toggle sets the explanation audience.</sub>

![Explanation chart](assets/ui_2.png)

<sub>**Figure 2 – Plain-language explanation.** The model's routing recommendation is summarised in everyday wording, with a bar chart of class probabilities and a reminder that a person must confirm the result.</sub>

![Retrieved evidence and agent trace](assets/ui_3.png)

<sub>**Figure 3 – Retrieved evidence and agent trace.** Ranked synthetic policy passages with version, status and TF-IDF similarity, the proposed administrative action, and an observable trace of the knowledge, analysis, verification and human-review steps.</sub>

![Human decision form](assets/ui_4.png)

<sub>**Figure 4 – Human decision.** The reviewer records a pseudonym, a decision (approve, defer, reject or override) and a rationale. Approval is a research record only; the synthetic reference label is revealed after review.</sub>

![Microlearning: confidence vs. completeness](assets/ui_5.png)

<sub>**Figure 5 – Collaborative learning: confidence vs. completeness.** An adaptive exercise in which the model is highly confident but the evidence is incomplete, teaching that confidence does not establish completeness.</sub>

![Microlearning: archived policy](assets/ui_6.png)

<sub>**Figure 6 – Collaborative learning: policy currency.** The learner decides how to handle a retrieved policy that is archived, with feedback that a high similarity score is not proof the policy is current.</sub>

![Microlearning: model vs. reviewed evidence](assets/ui_7.png)

<sub>**Figure 7 – Collaborative learning: disagreeing with the model.** A scenario where the model's suggestion conflicts with reviewed evidence, and the learner chooses how to respond.</sub>

![Microlearning: corrective feedback](assets/ui_8.png)

<sub>**Figure 8 – Collaborative learning: corrective feedback.** After a wrong answer ("follow the model regardless"), feedback stresses documented human correction and no silent training on unverified input; the topic repeats until answered correctly.</sub>

</details>

## Quick start — Windows PowerShell

Python 3.12 recommended. No GPU, API key or internet access is needed after dependencies are installed. Suitable for an RTX 4050 laptop; GPU is not used.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open the local URL displayed by Streamlit. The precomputed model and data are included. The dashboard uses seed 42 for case investigation and both seeds for benchmarks. To reproduce:

```powershell
.\.venv\Scripts\python.exe run_experiments.py --seed 42 73 --output results
.\.venv\Scripts\python.exe -m pytest -q
```

Linux/macOS: replace the interpreter path with `.venv/bin/python`. Exact tested direct dependencies appear in `requirements-tested.txt` (not a full transitive lock). The CI workflow is included but has not been executed on GitHub or Windows by this environment.

## Architecture

```mermaid
flowchart LR
    C[Synthetic case] --> K[Knowledge agent: TF-IDF retrieval]
    C --> A[Analysis agent: calibrated logistic regression]
    K --> V[Verification agent: policy support and uncertainty]
    A --> V
    V --> H[Human review: approve / defer / reject / override]
    H --> L[Local audit log and learning feedback]
```

Three deterministic modular agents coordinate automatically. The default RAG path retrieves passages and constructs an extractive evidence-linked answer; it is not LLM-driven autonomous planning. Optional `qhse_ai.optional_llm.paraphrase` accepts an OpenAI-compatible client and model to draft a paraphrase of an explanation; output is explicitly unverified and never modifies the decision. Install `requirements-optional.txt` only if desired; live API use is not verified, and mock test covers the interface. Never send real participant/workplace data. The default dashboard makes no API calls.

## Research outputs

- `results/seed_42/`, `results/seed_73/`: case splits, fitted JSON parameters, calibration metrics, reliability plot, predictions, selective risk/coverage curves, evidence tampering challenge.
- `results/calibration_all.csv`, `results/decision_policies_all.csv`: full comparisons.
- `docs/methodology.md`: equations, protocol, research alignment and references.
- `docs/study_protocol.md`: proposed ethical human study, hypotheses, trial design, outcomes, analysis and consent checklist.
- `docs/results.md`: observed findings and limitations.
- `tests/`: automated system, review, dashboard, and mock optional integration tests.
- `reviews.sqlite`: created only locally when using review functionality; excluded from the repository.

## Dashboard

1. Case investigation: choose a held-out case or shifted case, inspect signals, switch plain/technical explanation, inspect evidence and logs, record decisions.
2. Benchmarks: inspect calibration and selective-risk results for each seed.
3. Collaborative learning: complete adaptive microlearning exercises with corrective feedback and topic repetition.
4. Review audit: export local human decision log.
5. Study protocol: inspect the proposed human experiment.

An approval is a review record only. Gated proposals cannot be approved through ordinary approval; explicit override requires a new category and rationale. All reviews require a reviewer pseudonym and reason. Fingerprints bind records to specific inputs and agent outputs; the database is not tamper-proof. There is no online learning, model retraining or automatic action. Human review feedback would require adjudication before research reuse.

## Limitations

Synthetic data, tiny policy corpus, simple lexical retriever and rule-based verification, no real domain validation. No autonomous LLM workflow, real participant study, workplace effectiveness evidence, production deployment or safety certification. See the results and study protocol for further details. Research and education only.
