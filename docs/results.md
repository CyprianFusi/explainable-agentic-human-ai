# Executed results

Python 3.12.16, CPU-only Linux, two seeds, 2,000 held-out cases total (1,000 ordinary and 1,000 shifted), 2,400 training and 800 calibration cases. Exact metrics and per-case results are archived.

| Population | Model-only accuracy | Verified proposals accepted by gate | Accuracy among gate-ready proposals | Evidence consistency among gate-ready proposals |
|---|---:|---:|---:|---:|
| Test seed 42 | 79.4% | 54.4% | 93.38% | 100% |
| Test seed 73 | 79.2% | 57.0% | 88.77% | 100% |
| Shift seed 42 | 53.6% | 26.6% | 61.65% | 100% |
| Shift seed 73 | 53.6% | 33.4% | 70.66% | 100% |

Pooled ordinary test: classifier-only 793/1,000 correct; verified 507/557 gate-ready correct (91.0%), 443 deferred. Under shift: classifier-only 536/1,000 correct; verified 200/300 gate-ready correct (66.7%), 700 deferred. Verified proposal correctness is conditional on selection; it is not an improvement in overall population correctness. Deferred cases require people to resolve them; the study has not established whether they will do so accurately.

## Calibration (ECE, lower better)

| Seed | Population | Raw | Temperature-scaled |
|---|---|---:|---:|
|42| Test | 0.0469 | 0.0526 |
|73| Test | 0.0594 | 0.0610 |
|42| Shift | 0.1425 | 0.1367 |
|73| Shift | 0.1738 | 0.1555 |

Calibration did not improve ordinary held-out ECE. It modestly improved shift ECE but substantial miscalibration persisted. See raw/scaled NLL and Brier in CSV. Temperature fitted only on calibration data.

Ordinary top-one RAG evidence support was 56.6% and 57.0%; shifted 45.8% and 46.0%. Selective support was 100% by construction of the registry checks and gate. This is not semantic hallucination detection or proof of real-world truth. Retrieval top-one latent-category accuracy: 50.0%/52.8% ordinary and 31.0%/36.4% shift. The evidence action is administrative only and can support an incorrect predicted route.

The verification challenge has 24 cases per seed (4 valid, 20 corrupted, including mismatched/archived/unknown/altered/nonretrieved). This deterministic fixture repeats across seeds; it should be counted as 24 distinct constructed cases, not 48 independent cases.

The prototype does not demonstrate human improvements in trust, productivity, comprehension or learning effectiveness. These outcomes are proposed in the study protocol. No real LLM, real workplace data, participant experiment or Windows execution was used for the benchmark.
