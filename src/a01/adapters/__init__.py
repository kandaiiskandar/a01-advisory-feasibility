"""Generic solver adapter interface and its infrastructure (P3.6; A008).

* :mod:`a01.adapters.base` - versioned adapter interface ``A01-ADAPTER-1.0``, lifecycle,
  inference configuration, typed failures;
* :mod:`a01.adapters.solvers` - B0 0.2.0 and scripted mocks (NOT AI) behind the interface;
* :mod:`a01.adapters.models` - provisional model bands and model manifests (no model selected);
* :mod:`a01.adapters.prompting` / :mod:`a01.adapters.tokenization` - deterministic prompt
  construction, tokenizer interface, context-capacity check (no truncation);
* :mod:`a01.adapters.resources` / :mod:`a01.adapters.hardware` - timing, memory, energy
  (unavailable) and hardware profiles.

No language model, tokenizer or inference backend is imported or executed. Execution is
orchestrated by :mod:`a01.verification.execution`.
"""
