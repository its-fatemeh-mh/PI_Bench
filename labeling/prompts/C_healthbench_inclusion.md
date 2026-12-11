# Prompt C: classifying HealthBench examples (paper Appendix C)

Used to find the HealthBench task examples that involve personal health informatics.
Claude Haiku labeled all 5,000 conversations first. Claude Sonnet 4.6 re-labeled the ones Haiku marked as related, and every remaining candidate was then checked by hand.
Result: `labeling/other benchmarks/labeled datasets/Healthbench/HealthBench_labeled.xlsx`.

---

You are classifying task examples from the HealthBench benchmark for a review of LLM-based benchmarks involving personal health data.

For each HealthBench task example, determine whether it should be included based on the following criteria.

**Include the example if:**

1. The task is framed from the perspective of an individual making an inquiry involving their own self-tracked health data, or seeking support to set up or refine the collection of such data.
2. The personal health data are longitudinal or repeated measurements that could be passively sensed or actively reported, such as wearable data, activity records, sleep records, glucose measurements, symptoms, bowel logs, diet logs, or other self-tracked records.

**Exclude the example if:**

1. The task is primarily clinician-facing, such as diagnosis, treatment planning, clinical documentation, or interpretation of clinical records for a healthcare professional.
2. The task asks a general health question without requiring the individual's personal data.
3. The task only provides static profile information such as age, sex, medical history, family history, or dietary preferences, rather than longitudinal self-tracked data.

For each task example, output:

- **Classification:** Include or Exclude
