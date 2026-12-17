# phoenix-progression-site

Statische Seite, die das Arbeitssystem „Phönix-Progression“ und die Werkzeuge dahinter erklärt. Alle Beispiele sind erfunden.

## Nutzung

`index.html` im Browser öffnen. Kein Build nötig.

Das Zoom-Diagramm oben auf der Seite erzeugt `scripts/zoom.py` und schreibt es zwischen die Marker `<!-- zoom:start -->` und `<!-- zoom:end -->` in `index.html`:

```sh
python3 scripts/zoom.py
```
