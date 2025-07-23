# map-exporter

## Inhaltsverzeichnis

* [Über dieses Skript](#über-dieses-skript)
* [Funktionen](#funktionen)
* [Voraussetzungen](#voraussetzungen)
* [Installation](#installation)
* [Verwendung](#verwendung)
* [Wie es funktioniert](#wie-es-funktioniert)
* [Lizenz](#lizenz)

---

## Über dieses Skript

Dieses Python-Skript, `map-exporter.py`, wurde entwickelt, um Karten, die auf [jsonbix.com](https://www.jsonbix.com) mit Leafmap erstellt wurden, zu extrahieren und für die lokale Verwendung zu "lokalisieren". Es ruft eine spezifische jsonbix.com-Karten-URL ab, identifiziert den HTML-Container der Karte und bettet alle relevanten CSS- und JavaScript-Ressourcen inline in diesen HTML-Abschnitt ein. Das Ergebnis ist eine eigenständige HTML-Datei, die die Karte enthält und lokal in einem `<iframe>` geladen werden kann, ohne weitere externe Abhängigkeiten.

Dies ist besonders nützlich, wenn Sie Ihre jsonbix.com-Karten in eine Offline-Umgebung integrieren oder die Ladezeiten optimieren möchten, indem Sie die Inhalte direkt von Ihrem Server bereitstellen.

## Funktionen

* **Extraktion spezifischer Karten:** Zieht den HTML-Container Ihrer Leafmap-Karte anhand seiner ID von einer jsonbix.com-URL.
* **Automatische Inline-Einbettung:** Erkennt und bettet alle verknüpften CSS-Stylesheets und externen JavaScript-Dateien direkt in die resultierende HTML-Datei ein.
* **Eigenständige HTML-Ausgabe:** Erstellt eine einzelne HTML-Datei, die die gesamte Karte und ihre Abhängigkeiten enthält, bereit für die lokale Einbettung.
* **Kommandozeilen-Interface (CLI):** Einfache Steuerung über die Kommandozeile mit der `click`-Bibliothek für `--url`, `--map-id` und `--output` Parameter.

## Voraussetzungen

* Python 3.x
* Git (zum Klonen des Repositories)
* Internetverbindung (zum ersten Abrufen der Karte von jsonbix.com)

## Installation

Um das Skript auszuführen, wird dringend empfohlen, eine virtuelle Python-Umgebung (`venv`) zu verwenden, um Konflikte mit anderen Python-Projekten zu vermeiden.

1.  **Repository klonen:** Öffnen Sie Ihr Terminal oder Ihre Kommandozeile und klonen Sie das `map-exporter` Repository:

    ```bash
    git clone [https://github.com/YOUR_GITHUB_USERNAME/map-exporter.git](https://github.com/YOUR_GITHUB_USERNAME/map-exporter.git)
    cd map-exporter
    ```
    (Ersetzen Sie `YOUR_GITHUB_USERNAME` durch Ihren tatsächlichen GitHub-Benutzernamen oder den korrekten Pfad zum Repository.)

2.  **Virtuelle Umgebung erstellen:** Erstellen Sie im Repository-Verzeichnis die virtuelle Umgebung:

    ```bash
    python -m venv venv
    ```

3.  **Virtuelle Umgebung aktivieren:**
    * **Windows:**
        ```bash
        .\venv\Scripts\activate
        ```
    * **macOS / Linux:**
        ```bash
        source venv/bin/activate
        ```
    Sie sollten nun `(venv)` vor Ihrer Kommandozeile sehen, was anzeigt, dass die virtuelle Umgebung aktiv ist.

4.  **Abhängigkeiten installieren:** Installieren Sie die benötigten Bibliotheken aus der `requirements.txt`-Datei:

    ```bash
    pip install -r requirements.txt
    ```

## Verwendung

Das Skript wird über die Kommandozeile ausgeführt und benötigt die URL der jsonbix.com-Karten-Seite und die ID des Karten-Elements.

### Befehlsstruktur

Stellen Sie sicher, dass Ihre virtuelle Umgebung aktiviert ist (siehe "Installation" Schritt 3).

```bash
python map-exporter.py --url <KARTEN_URL> --map-id <KARTEN_ELEMENT_ID> [--output <AUSGABEDATEI>]