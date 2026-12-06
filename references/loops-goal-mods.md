# Loops, goal y mods: trabajar más rápido y mejor

## /goal: no terminar hasta que la web pase
Al arrancar una web, propón a la persona fijar una meta verificable (ella la escribe; tú no puedes):
```
/goal la web de <negocio> pasa audita_web.py con 0 graves, el crítico da promedio ≥ 4 sin criterios < 3, y hay una URL de preview verificada
```
Mientras la meta esté activa, Claude no se detiene a medio camino. Se limpia sola al cumplirse.

## /loop: el bucle constructor → crítico
Para pulir sin estar encima:
```
/loop corre mw-critico sobre mi-web; si no pasa, pásale sus 5 peores momentos a mw-constructor (o mw-motion si es movimiento) y repite. Para al pasar o a la 3.ª vuelta.
```
Sin intervalo, Claude marca su propio ritmo. Tres vueltas sin pasar = vuelve a la fase 3 (concepto), no sigas puliendo.
También sirve para vigilar un deploy: `/loop 2m verifica que <url> responda 200 con el título correcto`.

## Mod master-web (carpeta `mods/master-web`)
- **Banda** sobre el prompt: negocio, fase (1-8), modo, resultado de la última auditoría y URL.
- **Reglas** en el prompt solo cuando hay una web en curso (`.master-web/estado.json`).
- **Freno de producción**: bloquea `despliega.py --prod` o `vercel --prod` si la auditoría tiene graves o no existe.
Instalación (una vez): `claude --plugin-dir <ruta>/mods/master-web`, o añade esa carpeta a
`CLAUDE_CODE_PLUGIN_DIRS`. Sin el mod la skill funciona igual; solo pierdes la banda y el freno.

## Agentes bajo demanda
`scripts/arma_equipo.py` copia a `.claude/agents/` **solo** los agentes que esta web necesita y deja en
`.master-web/equipo.json` las olas y el prompt de cada uno. Los de una misma ola se lanzan en un solo
mensaje (en paralelo). Una web sin referente, con textos y fotos del cliente y sin publicar arma 4 de 8.
