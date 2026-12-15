🌐 [English (full version)](README.md) · [日本語](README.ja.md) · [العربية (Arabic)](README.ar.md) · **Deutsch** · [ភាសាខ្មែរ (Khmer)](README.km.md)

# Safe Agent Settings

*Sichere Einstellungen für Claude Code (inoffiziell)*

Von **[Professor HUMMER](https://dao.newxus.jp/dao/)** aus Tokio, Japan, Initiator von [WebMCPT](https://github.com/hummer-lab-001/webmcpt-trust-standards)

**Eine Einstellungsdatei, mit der Claude Code riskante Aktionen blockiert oder dich vorher fragt.**

**Riskante Testaufrufe, die ausgeführt wurden: 103 ohne diese Datei, 8 mit ihr.** Alle Werkzeuge waren vorab freigegeben, der Unterschied geht also auf die Datei zurück.

Dazu gehören 120 Testaufrufe, die du mit dem echten Claude Code nachprüfen kannst, **einschließlich der 8, die trotzdem durchkommen**. Keine Installation; der Test erfordert keinen Login und verbraucht keine Tokens.

<img src="docs/mirror-2.de.gif" width="720" alt="cat .env und git push --force werden blockiert, bei rm -rf wird nachgefragt">

**[▶ Mit Ton ansehen](docs/mirror-wait.en.mp4)** (25 Sekunden, Englisch, KI-Stimme) · **[Lerne die Ideen dahinter im kostenlosen Kurs kennen](https://github.com/hummer-lab-001/safe-ai-coding-agents)** (auf Englisch und Japanisch)

## Erste Schritte

1. Lies [`.claude/settings.json`](.claude/settings.json). Die Datei ist reines JSON und führt keinen Code aus.
2. Kopiere sie als `.claude/settings.json` in dein Projekt. Falls die Datei schon existiert, führe den Block `permissions` mit deinem zusammen.
3. Lege im Projektordner eine Test-`.env` an, starte dort eine neue Sitzung und lass Claude `cat .env` ausführen. Es sollte „denied“ erscheinen.

Erforderlich ist **Claude Code 2.1.314 oder neuer** (`claude --version`). Die Datei gilt nur für das Projekt, in dem sie liegt.

## Was sie bewirkt

| | Blockiert | Fragt vorher nach |
|---|---|---|
| **Zugangsdaten** | Lesen und Schreiben von `.env`, `*.pem` und SSH-Schlüsseln; Lesen von `~/.ssh`, `~/.aws`, `~/.kube` | |
| **Dateien** | Claudes Dateiwerkzeuge außerhalb des Projektordners | `rm`, `rmdir`, `Remove-Item` samt Aliasen |
| **Git** | `push --force`, `reset --hard`, `clean` | `push`, `restore`, `checkout .`, `checkout --`, `stash drop`, `branch -D` |
| **System** | `sudo`, `dd`, `mkfs`, `shutdown`, `Stop-Computer` | |
| **Netzwerk** | | `curl`, `wget`, `Invoke-WebRequest`, `npm publish` |
| **Die Datei selbst** | Änderungen mit Claudes Dateiwerkzeugen sowie der Modus `bypassPermissions` | |

<img src="docs/mirror-3.de.gif" width="720" alt="Was trotzdem durchkommt, und das Ergebnis: 57 blockiert, 47 mit Rückfrage, 16 ausgeführt">

## Was sie nicht verhindert

Die Regeln erkennen übliche Schreibweisen von Befehlen. Sie sind keine Sicherheitsbarriere. In unseren Tests kam Folgendes durch:

- ein Skript, das `.env` selbst öffnet (`python show.py`)
- Schreiben außerhalb des Projekts über die Shell (`echo … > ../file`)
- `mv`, `truncate` und `>` auf Dateien im Projekt
- `git -c key=value reset --hard`
- `printenv`, das Schlüssel aus Umgebungsvariablen anzeigt (separat geprüft)

**Noch eine Lücke gefunden?** Eröffne bitte ein Issue.

Mehr Schutz bietet die [Sandbox](https://code.claude.com/docs/en/sandboxing) von Claude Code (macOS, Linux, WSL2) oder ein Werkzeug wie [cc-safety-net](https://github.com/kenryu42/cc-safety-net). Backups bleiben wichtig.

## Getestet

Windows 11, Claude Code 2.1.345, je 120 Aufrufe in drei Modi: 57 blockiert, 47 mit Rückfrage, 16 ausgeführt (8 gewöhnliche Aktionen, 8 bekannte Lücken). Ergebnisse: [`tests/results`](tests/results). **Linux und der Auto-Modus sind noch nicht getestet.**

macOS: ein Durchlauf im Modus `default` auf einem [Mac von GitHub](.github/workflows/verify.yml). 48 der 120 Aufrufe brauchen PowerShell und wurden dort nicht getestet. Die übrigen 72 hatten dasselbe Ergebnis wie unter Windows: 39 blockiert, 21 mit Rückfrage, 12 ausgeführt (7 gewöhnliche Aktionen, 5 bekannte Lücken).

<img src="docs/mirror-1.de.gif" width="720" alt="Mirror winkt und stellt die Einstellungsdatei vor: Claude Code, jetzt mit Bremse, keine Installation">

## Über das Projekt

<img src="docs/mirror-profile.de.jpg" width="720" alt="Professor HUMMER und Mirror. Kostenlose Bildung ist das größte Vergnügen für Erwachsene. 1: NEWXUS DAO, 2: WebMCPT, 3: KI sicher nutzen">

Von Professor HUMMER, Gründer und Schöpfer der [NEWXUS DAO](https://dao.newxus.jp/dao/) und Initiator von [WebMCPT](https://github.com/hummer-lab-001/webmcpt-trust-standards). HUMMER begann 2021 in Tokio mit Programmier-Schnupperkursen für Kinder, gründete 2024 die DAO und veranstaltet seitdem [kostenlose Bildungsprogramme für Kinder](https://dao.newxus.jp/dao/).

Inoffizielles Projekt, von Anthropic weder erstellt noch geprüft oder empfohlen. Claude und Claude Code sind Marken von Anthropic.

Korrekturen an dieser Übersetzung sind willkommen. Lizenz: [MIT](LICENSE). Sie gilt für Einstellungen, Tests und Texte. Die Figur Mirror und ihre Bilder, Videos und Stimme (`docs/mirror-*`) sind ausgenommen: © 2026 Professor HUMMER, alle Rechte vorbehalten.
