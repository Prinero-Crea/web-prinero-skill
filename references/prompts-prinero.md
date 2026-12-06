# Prompts listos (versión Prinero de la guía de Master Web)

Efectos por sección (ya adaptados): `efectos-web.md`.

## Crear una web (cada vez)
Carpeta del cliente con `FOTOS/`, maqueta y material. Abre Claude Code ahí y pega:
```
/web-prinero
Quiero una web para <negocio>, <a qué se dedica>, en <ciudad>.
Es para: <mi negocio / un cliente (quién aprueba)>.
WhatsApp: <número con código de país>.
Instagram: <enlaces>. Ficha de Google: <enlace>.
Lo que tengo: revisa la carpeta.
Referente: <url, captura o "ninguno">.
Publicar: GitHub + Cloudflare <sí / no todavía>.

Antes de diseñar haz el onboarding: lee la carpeta, llena la ficha y hazme en un solo mensaje solo lo que falte.
Si digo "no sé" o "decide tú", decide y sigue. Recomiéndame un efecto y su prompt por sección.
```

## Onboarding a fondo (opcional)
```
Antes de la web, entrevístame para llenar ficha-negocio.md completa, por bloques de máximo 5 preguntas
(negocio, cliente, oferta, acción, marca, estilo, contenido real, proyecto), con ejemplos, y espera entre
bloques. Lee la carpeta y mis redes para no preguntar lo que ya está. Al final, la ficha en 10 líneas.
```

## Que no se detenga
```
/goal la web pasa audita_web.py con 0 graves, el crítico independiente da promedio ≥ 4 sin criterios < 3 y la web está subida a GitHub con el enlace de Cloudflare verificado
```
```
/loop corre mw-critico sobre la web; si no pasa, pásale sus 5 peores momentos a mw-constructor (o a mw-motion si es movimiento) y repite. Para al pasar o a la 3.ª vuelta.
```

## Estilos
```
Usa el estilo <número o nombre> de references/estilos.md, adaptado a mi negocio. Antes de construir,
muéstrame en 3 líneas paleta, tipografías y momento firma.
```
```
Propón 3 estilos distintos del catálogo y genera con ChatGPT Work, en un solo lote, una imagen del hero de
cada uno en <carpeta>/insumos/chatgpt/estilos/. Espera a que elija.
```
Catálogo: 1 producto oscuro de estudio · 2 editorial de revista · 3 lujo minimal · 4 artesanal / material ·
5 popular latino / rótulo · 6 retícula suiza · 7 brutalista · 8 collage / zine · 9 cinematográfico · 10 claro y preciso.

## Videos de efecto (Firefly, gratis)
```
Para la sección <sección> haz el video de <efecto>: pide a ChatGPT Work la pareja de fotos inicial y final
(misma composición, 16:9), genera en Firefly con Ray3.14 a 720p con Primer y Último (revisa que no cobre
créditos), compara, descárgalo, comprímelo a menos de 2 MB con póster y conéctalo a la web.
```

## Publicar (solo con OK del dueño)
```
El dueño aprobó publicar. Corre la auditoría; si está en 0 graves, crea el repo privado Prinero-Crea/<nombre>,
súbelo y dime los pasos para conectarlo a Cloudflare Pages. Luego verifica la URL .pages.dev.
```
