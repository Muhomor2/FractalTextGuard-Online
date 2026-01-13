# Method Limitations (Practical)

- DFA/Hurst/LRD estimates are **time-series estimators**. They require long sequences; short texts have high variance and bias.
- For single-document triage, treat outputs as **weak signals**.
- Expect false positives on:
  - very formal writing,
  - repetitive templates,
  - non-native writing,
  - neurodivergent styles,
  - code-like text and bullet-heavy documents.
