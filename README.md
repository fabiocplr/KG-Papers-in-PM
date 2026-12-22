KI-generiert!

# Knowledge Graphs & Ontologien im Process Mining

Ein GitHub-Actions-Workflow holt täglich neue Paper zu Knowledge Graphs und Ontologien (mit Schwerpunkt Process Mining und Business Process Management) von arXiv, ordnet sie Themen zu, speichert sie in `data/papers.json`, aktualisiert diese README und veröffentlicht eine kleine Suchseite über GitHub Pages.

**Relevanzfilter:** Behalten wird nur, was in Titel oder Abstract zu *Knowledge Graph* oder *Ontologie* passt. Die Themen (Knowledge Graph, Ontologie, LLM, Process Mining, Literatur & SLR) werden per Stichwortliste erkannt und auf der Seite als Filter angeboten.

## Neueste Paper

<!-- PAPERS:START -->
- **[Enhancing 3D Medical MLLM via Reverse Chain-of-Thought Reasoning](https://arxiv.org/abs/2612.28370)** – Weiwei Cao, Jianqin Liu, Shiyuan Ma et al. (2026-12-17) · _Knowledge Graph, LLM_
- **[BioScout: Agentic Evidence Navigation for Biomedical Knowledge Graph Link Prediction](https://arxiv.org/abs/2612.20542)** – Pengcheng Wu, Jiahua Rao, Yuedong Yang (2026-12-13) · _Knowledge Graph, LLM_
- **[Predicting the Unexpected: Importance Surprises in Scholarly Knowledge Graphs](https://arxiv.org/abs/2612.17916)** – Seojun Heo, Doyoung Heo (2026-12-11) · _Knowledge Graph, Ontologie, Literatur & SLR_
- **[Analyzing and Clarifying Software Change Intentions via Project Asset Dependency Mining](https://arxiv.org/abs/2612.02053)** – Yingtao Fang, Zhi Jin, Tiankuo Zhao et al. (2026-12-01) · _Knowledge Graph, LLM_
- **[Hybridizing Large Language Models and Ontologies for the Automated Generation of XR Learning Scenarios](https://arxiv.org/abs/2612.01304)** – Gabrielle Caneval, Alex Gabriel (2026-12-01) · _Knowledge Graph, Ontologie, LLM_
- **[Knowledge Graph-Guided Temporal Behavior Interpretation with a Local LLM Agent in Smart Homes](https://arxiv.org/abs/2611.35363)** – Tianle Hu, Hong Chen, Yenjou Wang (2026-11-26) · _Knowledge Graph, LLM, Process Mining_
- **[AeroPoint: Agentic AI for Intent-Driven Point Cloud Inspection in UAV-Edge Systems](https://arxiv.org/abs/2611.31671)** – Reza Farahani, Zoha Azimi, Naser Hossein Motlagh et al. (2026-11-23) · _Knowledge Graph, LLM_
- **[Coherence by Construction: Synthesizing CTI Knowledge Graphs and the Formal Limits of Coherence Validation](https://arxiv.org/abs/2611.26717)** – Tanzimul Alam Fahim, Mohammad Arif Hossain (2026-11-19) · _Knowledge Graph, LLM_
- **[Verifiable Logic in Medical LLMs: A Critical Review of Agentic Clinical Reasoning Optimization and Neuro-Symbolic Grounding](https://arxiv.org/abs/2611.25898)** – Youssef ElNahas, Adel Ammar, Soumaya Chaffar et al. (2026-11-19) · _Knowledge Graph, Ontologie, LLM_
- **[LSP-RAG: Latent Scoring Perspectives for Knowledge Graph Retrieval-Augmented Generation](https://arxiv.org/abs/2611.25229)** – Haochen Liu, Guanghui Min, Song Wang et al. (2026-11-18) · _Knowledge Graph, LLM_
<!-- PAPERS:END -->

## Einrichten

1. Neues **öffentliches** Repo auf GitHub anlegen und alle Dateien aus diesem Ordner hochladen (Branch `main`).
2. Im Repo unter **Settings → Pages → Build and deployment → Source** den Eintrag **GitHub Actions** wählen.
3. Im Tab **Actions** den Workflow **Daily paper digest** öffnen und **Run workflow** drücken. Der erste Lauf holt bis zu 50 Paper pro Suchanfrage.
4. Nach ein bis zwei Minuten ist die Seite unter [fabiocplr.github.io/KG-Papers-in-PM](https://fabiocplr.github.io/KG-Papers-in-PM/) erreichbar.

Falls der Commit-Schritt mit „Permission denied" scheitert: **Settings → Actions → General → Workflow permissions → Read and write permissions** aktivieren.

## Fehlersuche

- **Im Tab Actions steht „Get started with GitHub Actions":** GitHub findet keine Workflow-Datei. Sie muss genau unter `.github/workflows/daily.yml` liegen. Ordner mit einem Punkt am Anfang werden beim Hochladen im Browser oft übersehen oder ohne Punkt angelegt (`github` statt `.github`). Abhilfe: auf GitHub über **Add file → Create new file** die Datei mit dem Pfad `.github/workflows/daily.yml` anlegen.
- **Deploy-Schritt meldet „Found 0 artifact(s)" oder „No artifacts named github-pages":** Das ist ein Timing-Problem auf GitHub-Seite direkt nach dem Hochladen. Deshalb ist der Workflow in zwei Jobs aufgeteilt (Bauen und Hochladen, danach Veröffentlichen mit kurzer Wartezeit).
- **Fehlgeschlagenen Lauf wiederholen:** Am sichersten ist im Tab Actions **Run workflow**, das startet einen frischen Lauf. Ein „Re-run" lädt das Artefakt `github-pages` unter Umständen ein zweites Mal hoch, und der Deploy bricht dann mit „Multiple artifacts named github-pages" ab.
- **An manchen Tagen gibt es keinen Commit:** Das ist Absicht. Es wird nur committet, wenn arXiv neue passende Paper liefert, bei den aktuellen Filtern an etwa zwei Tagen pro Woche.

## Anpassen

- **Suchbegriffe:** `config.json`. Die Syntax ist die der [arXiv-API](https://info.arxiv.org/help/api/user-manual.html#query_details), z. B. `all:"process mining" AND cat:cs.DB`.
- **Uhrzeit:** `cron` in `.github/workflows/daily.yml` (die Zeit ist UTC).
- **Menge beim ersten Lauf:** `max_results_per_query` in `config.json`.
- **Themen und Filter:** `topics` in `config.json` sind Stichwortlisten (ganze Wörter, mit `*` am Ende gilt der Wortanfang, also `ontolog*` findet „ontology“ und „ontologies“). `require_topics` legt fest, welche Themen ein Paper mindestens haben muss. Leer lassen (`[]`), um alles zu behalten. Paper, die nach einer Änderung nicht mehr passen, fliegen beim nächsten Lauf aus `data/papers.json` (die Git-Historie behält sie).

## Lokal testen

```bash
pip install -r requirements.txt
python -m unittest discover tests      # Tests ohne Internet
python fetch_papers.py                 # echte Abfrage bei arXiv
python -m http.server                  # dann http://localhost:8000 öffnen
```

Daten von arXiv. Thank you to arXiv for use of its open access interoperability.
Dieses Repo wurde von CLAUDE generiert.
