# DEEPDIG

Web app per il digging di vinili house, deep house, minimal e deep tech.
Player basato su YouTube (con l'app aperta), coda continua, voti, Piaciuti, Carrello.

- `index.html`, `app.js`, `style.css`: l'app (statica, nessun build).
- `queue.json`: la coda dei brani, aggiornata da Claude in base ai voti.
- `data/deepdig-db.json`: storico completo delle valutazioni (sessioni 001–008).
- `test-airpods.html`: pagina di prova dei comandi delle cuffie su iPhone.
- `prova/`: nuova interfaccia in prova (EP completo dal brano più affine, preascolto, scaffale a box). Legge `queue.json`, `prova/eps.json` e `prova/dead.json` (video YouTube non più disponibili), non tocca l'app principale. Lo scaffale `prova/shelf.webp` viene da `tools/render/shelf.py` (Blender, `bpy`).
