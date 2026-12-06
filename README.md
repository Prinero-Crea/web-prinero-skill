# Web Prinero Skill

Toolkit de Claude Code para diseñar, construir, auditar y publicar sitios web profesionales.

## Instalación

```bash
git clone https://github.com/Prinero-Crea/web-prinero-skill.git ~/.claude/skills/web-prinero-skill
```

Consulta [SKILL.md](SKILL.md) para el flujo de trabajo. Incluye agentes, plantillas de movimiento, administración y comercio, scripts y guías técnicas. El [ejemplo ficticio](ejemplo/prinero/index.html) no utiliza datos de clientes.

## Requisitos

Python 3.9+, Pillow, ffmpeg y GitHub CLI según el flujo elegido. Las integraciones externas requieren cuentas y configuración propias. Nunca almacenes secretos en Git.

## Estado

Versión preliminar: las integraciones y pruebas de extremo a extremo están pendientes. Algunos recursos externos no se distribuyen en esta copia.

## Atribución

Basada en Master Web de El Master IA. Consulta [la licencia MIT original](THIRD-PARTY-LICENSE.txt). Las marcas de servicios externos pertenecen a sus respectivos titulares.

## Compatibilidad y límites

La publicación principal usa Cloudflare Pages. Los scripts y plantillas de pagos heredados requieren Vercel y no son compatibles directamente con Cloudflare Pages; no activar pagos hasta adaptar y probar la integración. El recorrido de video requiere implementar un motor de scroll propio o incorporar uno con licencia verificada. No se incluye código externo sin autorización comprobada.
