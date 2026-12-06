# Master Web · guía de uso a mano

Skill para que tu agente (Claude Code; Codex con limitaciones) haga **webs profesionales con concepto
propio**, con o sin referente, piezas gráficas con IA, movimiento con oficio, auditoría, crítica y
publicación en Vercel. Escrita por El Master IA.

## Instalación
**Claude Code:** abre la carpeta del proyecto (la skill vive en `.claude/skills/master-web`) o cópiala:
```
cp -R .claude/skills/master-web ~/.claude/skills/master-web
```
**Codex:** cópiala a `~/.agents/skills/master-web`. Los agentes `mw-*` se usan como instrucciones para
subagentes; los conectores de imagen dependen de lo que tenga tu Codex.
Requisitos: Python 3.9+ y Pillow (`pip install pillow`). Chrome o Edge para capturas. Vercel CLI para publicar.

## Uso
En tu agente: `hazme la web de mi panadería en Envigado, mi WhatsApp es <NUMERO_CON_INDICATIVO>, referente: <url>`.

Scripts a mano (desde la carpeta del proyecto, `S=.claude/skills/master-web/scripts`):
```
python $S/nuevo_brief.py --negocio "Mi negocio" --ciudad Medellín --oficio taller --whatsapp <NUMERO_CON_INDICATIVO>
python $S/arma_equipo.py --web mi-web --piezas --publicar [--referente URL] [--sin-textos] [--stack next]
python $S/estado.py fase 4
python $S/piezas.py plan mi-web --negocio "Mi negocio"     # luego: optimiza / verifica
python $S/audita_web.py mi-web                              # código 1 si hay graves
python $S/capturas.py mi-web                                # 375, 768 y 1280 px
python $S/despliega.py mi-web --seco                        # revisa sin publicar
python $S/despliega.py mi-web                               # preview en Vercel, verificado
python $S/despliega.py mi-web --prod                        # solo con el OK del dueño
```

## Límites
- La auditoría mide señales objetivas; el crítico y tus ojos ponen el criterio.
- No garantiza premios, posición en Google ni ventas.
- `--sin-cuenta` usa un endpoint de Vercel para agentes que no es API pública.

*El Máster IA*
