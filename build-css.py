#!/usr/bin/env python3
"""
Zet assets/css/style.css ingelijnd in elke HTML-pagina.

WAAROM
Een <link rel="stylesheet"> blokkeert het renderen: de browser moet eerst
een extra verzoek doen en het antwoord afwachten voor hij iets kan tonen.
Bij ~150 ms latency kost dat merkbaar tijd op de score van PageSpeed.
Gezipt is deze CSS maar ~5 KB, dus ingelijnd weegt ze nauwelijks.

BRON EN AFGELEIDE
assets/css/style.css blijft de enige plek om op te passen. Dit script
kopieert ze (zonder commentaar) tussen de merktekens in elke pagina.
Na elke wijziging aan style.css dit script opnieuw draaien, en daarna
alle zes de HTML-bestanden mee uploaden.

    python3 build-css.py
"""
import re, glob, pathlib

BEGIN = "<!--css-->"
EIND  = "<!--/css-->"

css = pathlib.Path("assets/css/style.css").read_text(encoding="utf-8")
# commentaar eruit; de bron houdt het bij, de afgeleide heeft het niet nodig
kaal = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
kaal = re.sub(r"\n{2,}", "\n", kaal).strip()

# Paden herschrijven. In assets/css/style.css staan ze relatief tot die map
# ("../fonts/x.woff2"). Ingelijnd in een pagina in de hoofdmap rekent de
# browser ze vanaf de PAGINA, waardoor "../fonts/" buiten de site zou wijzen
# en het font stil faalt. Daarom hier omzetten naar een pad vanaf de hoofdmap.
kaal = re.sub(r"url\(\s*['\"]?\.\./([^'\")]+)['\"]?\s*\)",
              lambda m: f"url('assets/{m.group(1)}')", kaal)
assert "../" not in kaal, "er staat nog een relatief pad in de ingelijnde css"

blok = f"{BEGIN}<style>{kaal}</style>{EIND}"

link = '<link rel="stylesheet" href="assets/css/style.css">'
patroon = re.compile(re.escape(BEGIN) + ".*?" + re.escape(EIND), re.S)

for f in sorted(glob.glob("*.html")):
    s = pathlib.Path(f).read_text(encoding="utf-8")
    if patroon.search(s):
        s = patroon.sub(lambda _: blok, s)          # al ingelijnd: vervangen
    elif link in s:
        s = s.replace(link, blok, 1)                # eerste keer: link vervangen
    else:
        print(f"  OVERGESLAGEN {f} — geen link en geen merkteken gevonden")
        continue
    pathlib.Path(f).write_text(s, encoding="utf-8")
    print(f"  {f:18s} css ingelijnd ({len(kaal)/1024:.1f} KB)")
