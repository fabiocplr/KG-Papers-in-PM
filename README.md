KI-generiert!

# Process-Mining-Paper des Tages

Ein GitHub-Actions-Workflow holt täglich neue Paper zu Process Mining von arXiv, speichert sie in `data/papers.json`, aktualisiert diese README und veröffentlicht eine kleine Suchseite über GitHub Pages.

## Neueste Paper

<!-- PAPERS:START -->
_Noch keine Paper geladen. Der Workflow füllt diese Liste automatisch._
<!-- PAPERS:END -->

## Einrichten

1. Neues **öffentliches** Repo auf GitHub anlegen und alle Dateien aus diesem Ordner hochladen (Branch `main`).
2. Im Repo unter **Settings → Pages → Build and deployment → Source** den Eintrag **GitHub Actions** wählen.
3. Im Tab **Actions** den Workflow **Daily paper digest** öffnen und **Run workflow** drücken. Der erste Lauf holt bis zu 50 Paper pro Suchanfrage.
4. Nach ein bis zwei Minuten ist die Seite unter `https://DEIN-NAME.github.io/REPO-NAME/` erreichbar.

Falls der Commit-Schritt mit „Permission denied" scheitert: **Settings → Actions → General → Workflow permissions → Read and write permissions** aktivieren.

## Anpassen

- **Suchbegriffe:** `config.json`. Die Syntax ist die der [arXiv-API](https://info.arxiv.org/help/api/user-manual.html#query_details), z. B. `all:"process mining" AND cat:cs.DB`.
- **Uhrzeit:** `cron` in `.github/workflows/daily.yml` (die Zeit ist UTC).
- **Menge beim ersten Lauf:** `max_results_per_query` in `config.json`.

## Lokal testen

```bash
pip install -r requirements.txt
python -m unittest discover tests      # Tests ohne Internet
python fetch_papers.py                 # echte Abfrage bei arXiv
python -m http.server                  # dann http://localhost:8000 öffnen
```

Daten von arXiv. Thank you to arXiv for use of its open access interoperability.
Dieses Repo wurde von CLAUDE generiert.
