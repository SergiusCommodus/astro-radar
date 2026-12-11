# Spanish review: the 40 strings people see most

For a native speaker of Latin American Spanish to read. The site uses tú and natural wording, translated whole, never word by word (`docs/ESPANOL.md`).
Each line is what the English page shows and what the Spanish twin under `/es/` shows today (from `data/es/*.json`, through `python es_site.py --tr`).

How to mark: put **ok** in the last column, or write the better Spanish there. A short note is welcome when something sounds machine made, too formal, or wrong for a rocket launch.

Context: Look Up is the site's answer to "can I see this launch from my ZIP code?". A verdict is one word; its reason is one sentence under it. The home page and the launch page word the daylight reasons slightly differently ("Es de día" on the home page, "Luz del día" on a launch page); both are listed in `data/es/10-home.json` and `data/es/20-launch.json`.

## Navigation

| # | English | Spanish now | Your mark |
|---|---|---|---|
| 1 | Next | Próximo | |
| 2 | Launches | Lanzamientos | |
| 3 | Go watch | Ir a verlo | |
| 4 | Space now | El espacio ahora | |
| 5 | More | Más | |
| 6 | Your launches | Tus lanzamientos | |
| 7 | What was that in the sky? | ¿Qué fue eso en el cielo? | |
| 8 | Data sources | Fuentes de datos | |

## The next launch (home)

| # | English | Spanish now | Your mark |
|---|---|---|---|
| 9 | Can you see it? | ¿Lo puedes ver? | |
| 10 | Set reminder | Crear recordatorio | |
| 11 | Watch live | Ver en vivo | |
| 12 | Watch page | Página de la transmisión | |
| 13 | Launch details | Detalles del lanzamiento | |
| 14 | What's launching | Qué se lanza | |
| 15 | All launches | Todos los lanzamientos | |
| 16 | Kept only in this browser. | Se guarda solo en este navegador. | |
| 17 | Change | Cambiar | |
| 18 | Why? | ¿Por qué? | |
| 19 | Forget | Olvidar | |

## Look Up verdicts

| # | English | Spanish now | Your mark |
|---|---|---|---|
| 20 | Yes | Sí | |
| 21 | Likely | Probable | |
| 22 | Maybe | Quizás | |
| 23 | Unlikely | Poco probable | |
| 24 | Below horizon | Bajo el horizonte | |

## Look Up reasons

| # | English | Spanish now | Your mark |
|---|---|---|---|
| 25 | Daylight: the rocket climbs above your horizon, but in a bright sky it is only a faint trail. | Luz del día: el cohete sube sobre tu horizonte, pero en un cielo claro es solo una estela tenue. | |
| 26 | Daylight: it is close enough that its trail may show, but a bright sky makes it easy to miss. | Luz del día: está lo bastante cerca como para que se vea su estela, pero con el cielo claro es fácil no verla. | |
| 27 | It stays below your horizon from here, because the Earth curves away. | Desde aquí se queda bajo tu horizonte, porque la Tierra se curva. | |
| 28 | Its engine flame should stand out against the dark sky. | La llama de su motor debería destacar contra el cielo oscuro. | |
| 29 | It climbs into sunlight above a dark sky, so the plume may glow like a jellyfish. | Sube hasta la luz del sol sobre un cielo oscuro, así que el penacho puede brillar como una medusa. | |
| 30 | It is far away, so it will look small and faint. | Está lejos, así que se verá pequeño y tenue. | |

## A launch page

| # | English | Spanish now | Your mark |
|---|---|---|---|
| 31 | Plan your trip | Planea tu viaje | |
| 32 | The mission | La misión | |
| 33 | Arrive by | Llega antes de las | |
| 34 | Will it go? | ¿Saldrá? | |
| 35 | The sound | El sonido | |
| 36 | Share to Astro | Compartir en Astro | |
| 37 | Copy link | Copiar enlace | |
| 38 | Add to calendar | Agregar al calendario | |
| 39 | Watch the replay | Ver la repetición | |
| 40 | Time TBC | Hora por confirmar | |

When the marks are back, the builder changes `data/es/90-overrides.json` (the last file read, so it wins) and runs `tests/test_espanol.py` and `tests/espanol.cjs`.
