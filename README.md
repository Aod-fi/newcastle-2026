# Newcastle im Sommer

Seite mit Karte, 52 Orten, Öffnungszeiten über die Feiertage, Ebbe-Zeiten und Merkliste. Technik von der Phuket-Seite übernommen.

- `index.html` ist das fertige Ergebnis. Nicht von Hand ändern. Inhalte: `bau/build.js`, Aussehen: `bau/tpl.html`, danach `node bau/build.js`.
- Prüfen: `node bau/test.js <voller Pfad zu diesem Ordner>`. Bei jeder Version den Cache-Namen in `sw.js` hochzählen, bei neuen Fotos dort die Liste ergänzen.
- Orte ab 4,4 Sternen und mehr als 50 Google-Bewertungen, Pubs und Restaurants ab 4,1.
- Keine Unterkünfte, Adressen oder Reisedaten von Personen eintragen.
- Karte neu erzeugen: Skripte in `bau/karte/` der Reihe nach in einem leeren Ordner (Skript 1 je einmal mit segment, land, land_use, land_cover, water). Satellitenbild: Sentinel-2 vom 20.09. und 11.10.2026.
- Fotos: Wikimedia Commons, Nachweise in `bau/fotos.json` und auf der Seite.
