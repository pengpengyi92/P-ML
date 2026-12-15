# P-ML: The Open ML, DL & RL Research Lab

<p align="center">
  <img src="../assets/p-ml-research-lab.webp" alt="Xiao G the cat and the ML, DL, and RL robot agents working together at a research table" width="100%">
</p>

An ongoing public workspace for machine learning research, reproducible experiments, and learning from first principles. Formerly **ML-Architectures**.

## New application: Kaggle Competition Matcher v0.1.0

Match a Kaggle competition to a learning paradigm, a first model to try, a validation
plan, and a CPU/GPU/RAM budget. Use one of six built-in competition URLs or paste a
new task description in English or Chinese. Runs offline with Python 3.11+, no installs.

```sh
python ml-project/kaggle-matcher/matcher.py https://www.kaggle.com/competitions/titanic
```

[Quickstart and output guide](../ml-project/kaggle-matcher/README.md) ·
[EADB acceptance and benchmark](../report/2026-11-19-kaggle-matcher-eadb.md).
Two Kaggle pilots ran without competition submissions: **Titanic CPU** took 5.35 s
(181 MiB peak process RAM); **Digit Recognizer T4 CNN** took 29.88 s (1.49 GiB RAM,
215 MiB sampled VRAM). These are fixed-workload measurements, not runtime promises.

## From ML-Architectures to P-ML: An Open Machine Learning Research Statement

**Published:** `2026-11-14T03:16:18+08:00` (Asia/Shanghai, UTC+08:00)

ML-Architectures began in April 2025 as a small teaching and learning project about what happens inside machine learning models. P-ML keeps those foundations and expands them into an ongoing public home for learning, original ML research, reproductions, and curated resources. We will publish what we try, what we measure, what fails, and what remains open to question.

P University is a **private** research initiative. P-ML may cite or adapt selected material from its Department of CSDSAI when it has been cleared for public release. This does not open the private workspace or its underlying materials. P-ML also conducts research directly in public, independently of that source.

Bring your own algorithms, research questions, replication attempts, negative results, or useful ML resources. Use Discussions to explore ideas, Issues to propose submissions or track concrete work, and pull requests to add entries or reproducible research.

[Archived statement](../update/2026-11-14-p-ml-research-statement.md)

## Explore the repository

**Priority expansion · [CV / DL / RL:43 new primary repositories](../ml-repo/cv-dl-rl/README.md)**
adds16 computer-vision,11 deep-learning and16 reinforcement-learning projects. The
combined canonical catalog now has116 unique projects. Deep learning is a continuing
focus: gradients, training state, fine-tuning, parallelism and reliable evaluation.
[Focus report](../report/2026-11-15-cv-dl-rl.md). Source/rights checks are not model execution.

**2026-11-15 · [ML ecosystem map:73 primary repositories /15 routes](../ml-repo/ecosystem/README.md)**
covers frameworks, supervised/unsupervised/self-supervised learning, RL, vision, audio,
probabilistic/time-series/graph learning, evaluation and serving. Source pins, rights,
archives and task-specific experiment protocols accompany the catalog.
[Investigation report](../report/2026-11-15-ml-ecosystem.md). This is a bounded curated map,
not all ML software or a claim to have run every library. Prior10 detailed cards remain.

Start with the [10-repository ML reading guide](../ml-repo/README.md): classical
models, deep learning, LLM tools, data and evaluation. Each card states why it
belongs in P-ML, pinned source entry points, learning questions and unrun exercises.
[repo/](../repo/README.md) is a navigation alias; ml-repo/ remains canonical.

| Area | What belongs here |
| --- | --- |
| [`ml-paper/`](../ml-paper/) | Papers, reading notes, and replication leads |
| [`ml-project/`](../ml-project/) | Original experiments, reproductions, and runnable learning projects |
| [`ml-repo/`](../ml-repo/) | Curated ML code repositories, with notes on what to inspect or run |
| [`ml-website/`](../ml-website/) | Public courses, documentation, tutorials, and other learning sites |
| [`models/`](../models/) | Legacy architecture notes, starting with [linear regression](../models/linear_regression/readme.md) |
| [`update/`](../update/) | Dated statements and changes to the research direction |

No installation is needed to read the notes or indexes. The [first experiment](../ml-project/linear-regression-feature-scaling/) runs with Python 3.11+ and the standard library. Check each future project's README for its own requirements.

## Contribute

- [Share your ML / DL / RL work (#2)](https://github.com/pengpengyi92/P-ML/issues/2): submit a repo, public paper, research idea, replication or negative result. Choose **ML / DL / RL / Combined**.
- [Research Exchange (#3)](https://github.com/pengpengyi92/P-ML/discussions/3): discuss the work and find the credited, curated community index. One original thread per work; cross-link instead of reposting.
- [General call for contributions (#1)](https://github.com/pengpengyi92/P-ML/issues/1) stays open for broader suggestions. Use [Issues](https://github.com/pengpengyi92/P-ML/issues) for corrections or concrete experiment proposals.
- Pull requests: follow [CONTRIBUTING.md](../CONTRIBUTING.md). Both maintainer-curated and community submissions are welcome.

P-ML welcomes AI-native collaboration: agents can help document, verify and
draft contributions with disclosure, human review and authorization before posting.

### Kaggle community

Share a public Kaggle notebook, competition solution, research write-up or
project collection in [Kaggle intake #4](https://github.com/pengpengyi92/P-ML/issues/4).
Discuss it and browse the curated index in the [Kaggle Community Hub #5](https://github.com/pengpengyi92/P-ML/discussions/5).
Classical ML, DL, RL, LLMs, generative AI and agents are all welcome.
Start on Kaggle: [Competitions](https://www.kaggle.com/competitions) · [Notebooks](https://www.kaggle.com/code) · [Discussions](https://www.kaggle.com/discussions).

See [AGENTS.md](../AGENTS.md) for project history, evidence standards, and the public/private boundary; [TODO.md](../TODO.md) for the research backlog; and [LICENSE](../LICENSE) for repository terms. Linked third-party resources retain their own terms.
