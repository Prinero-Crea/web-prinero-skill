# Publicar: GitHub + Cloudflare Pages (nunca Vercel)

Necesita el OK explícito de la usuaria.

1. `gh` tiene sesión como **Prinero-Crea**. Crea el repo privado con el nombre del sitio:
   `gh repo create Prinero-Crea/<nombre> --private --source <carpeta web> --push`
   (añade `.gitignore` con `.claude/`, `*.zip`, insumos pesados).
2. Crear el proyecto de Pages por API (conector de Cloudflare, `execute`):
   `POST /accounts/{id}/pages/projects` con `source: {type:'github', config:{owner:'Prinero-Crea', repo_name, production_branch:'main'}}`,
   `build_config: {build_command:'', destination_dir:''}`. Mira antes `GET .../pages/projects` para copiar la
   forma de las otras webs.
   - Error 8000012 "linked to a repository that no longer exists" = la app de Cloudflare en GitHub no ve el repo
     nuevo (acceso a repos seleccionados). La usuaria, con sesión en GitHub, va a
     github.com/settings/installations → Cloudflare Workers and Pages → Configure → añade el repo → Save.
     Luego se repite el POST.
   Si no, la usuaria conecta el repo en el panel de Cloudflare → Workers & Pages → Crear → Pages → Conectar a Git
   (sin comando de build, carpeta de salida `/`). URL: `<nombre>.pages.dev`.
3. Verifica con el conector de Cloudflare y abriendo la URL (200 y título correcto).
   - Si el despliegue falla con "unable to submit build job": `POST .../deployments/{id}/retry`.
   - Si git no tiene identidad en el equipo, commitea con
     `git -c user.name="Prinero-Crea" -c user.email="TU_CORREO_NOREPLY_DE_GITHUB" commit ...` (usa tu identidad de GitHub configurada).
   - Cada cambio de JS o CSS: sube el `?v=N` en las etiquetas del index para que el navegador no use la versión vieja.
   - Con panel de administración, la web vive en `public/` → `destination_dir: 'public'` y bindings D1/KV
     (ver `references/panel-admin.md`).
4. Con dominio propio: sigue `references/dominios.md` (zona, nameservers, certificado, redirecciones) y
   `python <skill>/scripts/seo.py <web> --dominio https://... --aplicar`, vuelve a auditar y sube el cambio.
