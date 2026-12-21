KI-generiert!

# Knowledge Graphs & Ontologien im Process Mining

Ein GitHub-Actions-Workflow holt täglich neue Paper zu Knowledge Graphs und Ontologien (mit Schwerpunkt Process Mining und Business Process Management) von arXiv, ordnet sie Themen zu, speichert sie in `data/papers.json`, aktualisiert diese README und veröffentlicht eine kleine Suchseite über GitHub Pages.

**Relevanzfilter:** Behalten wird nur, was in Titel oder Abstract zu *Knowledge Graph* oder *Ontologie* passt. Die Themen (Knowledge Graph, Ontologie, LLM, Process Mining, Literatur & SLR) werden per Stichwortliste erkannt und auf der Seite als Filter angeboten.

## Neueste Paper

<!-- PAPERS:START -->
- **[CAUSA: Tracing Uncertainty Requirements to Source Revisions in Multi-Model Architectures](https://arxiv.org/abs/2612.28661)** – Johannes Mäkelburg, Maribel Acosta (2026-12-17)
- **[GlassVM: Negotiated and Bounded Experimental Evidence for Heterogeneous Virtual Machines](https://arxiv.org/abs/2612.20952)** – Simone Cirillo (2026-12-13)
- **[Data-Aware Inductive Miner (Extended Version)](https://arxiv.org/abs/2612.11704)** – Margarida Ferreira, Inês Lynce, Ruben Martins et al. (2026-12-07)
- **[DecisionDiff: Versioned Change Control for AI-Influenced Conference Decisions](https://arxiv.org/abs/2612.06879)** – Md Manjurul Ahsan, Nishat Sarker, Azmine Toushik Wasi et al. (2026-12-04)
- **[Creating Synthetic Event Logs With Business Process Simulations](https://arxiv.org/abs/2612.02218)** – Nicholas Saloufakos, Karla Giacinti Mora, Christian Muise et al. (2026-12-01)
- **[Knowledge Graph-Guided Temporal Behavior Interpretation with a Local LLM Agent in Smart Homes](https://arxiv.org/abs/2611.35363)** – Tianle Hu, Hong Chen, Yenjou Wang (2026-11-26)
- **[Collaborative Language Models for Semantic IoT Data Processing: Validation through Zero-Shot Human Activity Recognition](https://arxiv.org/abs/2611.33411)** – Mohsen Shirali, Kean Ooi, Anna Knab et al. (2026-11-24)
- **[On the Creation of Object-Centric Event Logs from Patient Journeys](https://arxiv.org/abs/2611.33074)** – Saimir Bala, Neven Borak, Maximilian König et al. (2026-11-24)
- **[Leveraging Fast Healthcare Interoperability Resources (FHIR) for the Exchange of Wearable Inertial Sensor Data: Design and Development Study](https://arxiv.org/abs/2611.30956)** – Gabriela Ciortuz, Joshua Wiedekopf, Hannes Ulrich et al. (2026-11-23)
- **[Predicting Process-Level Behavior: A Benchmarking Study](https://arxiv.org/abs/2611.24425)** – Michael Grohs, Lukas Kirchdorfer, Jana-Rebecca Rehse (2026-11-18)
<!-- PAPERS:END -->

## Einrichten

1. Neues **öffentliches** Repo auf GitHub anlegen und alle Dateien aus diesem Ordner hochladen (Branch `main`).
2. Im Repo unter **Settings → Pages → Build and deployment → Source** den Eintrag **GitHub Actions** wählen.
3. Im Tab **Actions** den Workflow **Daily paper digest** öffnen und **Run workflow** drücken. Der erste Lauf holt bis zu 50 Paper pro Suchanfrage.
4. Nach ein bis zwei Minuten ist die Seite unter `[https://DEIN-NAME.github.io/REPO-NAME/](https://fabiocplr.github.io/KG-Papers-in-PM/)` erreichbar.

Falls der Commit-Schritt mit „Permission denied" scheitert: **Settings → Actions → General → Workflow permissions → Read and write permissions** aktivieren.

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
