#!/usr/bin/env python3
"""master-web · despliega.py — publica la web en Vercel y verifica que la URL sirva la página.

  python despliega.py <carpeta>            preview (por defecto)
  python despliega.py <carpeta> --prod     producción: SOLO con el OK explícito del dueño
  python despliega.py <carpeta> --sin-cuenta   sin sesión de Vercel: despliegue reclamable (ver abajo)
  Opciones: --raiz <proyecto> (estado), --nombre <proyecto-vercel> (por defecto, el negocio),
           --equipo <scope de Vercel> (obligatorio si la cuenta tiene varios equipos; lo elige la persona), --seco (no publica, solo revisa)

Reglas:
- No publica si la última auditoría tiene fallos graves (y el mod master-web bloquea --prod igual).
- Next.js: si la carpeta tiene package.json, corre `npm run build` y publica out/ (output: 'export').
- Ruta principal: la CLI de Vercel con la sesión de la persona (`vercel login` lo hace ella, nunca el agente).
- --sin-cuenta usa el endpoint de despliegue reclamable que usan las skills de Vercel para agentes
  (no documentado como API pública: puede cambiar). Devuelve una URL de preview y un enlace para
  reclamarlo en una cuenta gratis. Úsalo solo si la persona no tiene cuenta y lo autoriza.
- Verifica: status 200 y que el <title> servido sea el de la carpeta. Un 401 = protección de despliegue
  de Vercel (la URL existe, se ve con la sesión del dueño).
"""
import argparse, io, json, os, re, shutil, subprocess, sys, tarfile, time, urllib.error, urllib.request, uuid
from pathlib import Path

RECLAMABLE = "https://codex-deploy-skills.vercel.sh/api/deploy"
EXCLUIR = {"node_modules", ".git", ".next", ".claude", ".master-web", ".vercel", "piezas.json", "__pycache__"}


def titulo_de(carpeta):
    idx = Path(carpeta) / "index.html"
    if not idx.exists(): return ""
    m = re.search(r"<title[^>]*>(.*?)</title>", idx.read_text(encoding="utf-8", errors="ignore"), re.S | re.I)
    return re.sub(r"\s+", " ", m.group(1)).strip() if m else ""


def publicable(carpeta, seco):
    c = Path(carpeta)
    if (c / "package.json").exists():
        if not seco:
            print("Next.js/Node: npm run build …")
            npm = shutil.which("npm") or shutil.which("npm.cmd")
            if not npm: raise SystemExit("No encontré npm para compilar el proyecto.")
            r = subprocess.run([npm, "run", "build"], cwd=c)
            if r.returncode: raise SystemExit("El build falló: corrígelo antes de publicar.")
        for sub in ("out", "dist", "build"):
            if (c / sub / "index.html").exists(): return c / sub
        raise SystemExit("No encontré out/index.html: en next.config pon output: 'export'.")
    if not (c / "index.html").exists():
        raise SystemExit(f"{c} no tiene index.html")
    return c


def revisar_auditoria(raiz, carpeta):
    sys.path.insert(0, str(Path(__file__).parent))
    import estado, audita_web
    aud = estado.leer(raiz).get("auditoria")
    if not aud:
        raise SystemExit("No hay auditoría registrada: corre audita_web.py <carpeta> primero.")
    if not isinstance(aud.get("graves"), int) or aud["graves"] != 0:
        raise SystemExit(f"La última auditoría no está en 0 graves: {aud.get('graves_detalle', [])[:3]}")
    if Path(aud.get("carpeta", "")).resolve() != Path(carpeta).resolve():
        raise SystemExit(f"La auditoría es de otra carpeta ({aud.get('carpeta')}): audita {carpeta} antes de publicar.")
    if aud.get("huella") != audita_web.huella(carpeta):
        raise SystemExit("La carpeta cambió después de la auditoría: vuelve a correr audita_web.py antes de publicar.")
    return aud


def vercel_cli():
    exe = shutil.which("vercel") or shutil.which("vercel.cmd")
    if not exe: return None, "no está instalada (npm i -g vercel, con permiso de la persona)"
    r = subprocess.run([exe, "whoami"], capture_output=True, text=True, timeout=60)
    if r.returncode != 0: return None, "no hay sesión: la persona debe correr `vercel login`"
    return exe, (r.stdout.strip().splitlines() or ["?"])[-1]


def slug(texto):
    import unicodedata
    t = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:52] or "master-web"


def preparar(carpeta, raiz, nombre):
    """Copia limpia en <raiz>/.master-web/publicar/<nombre>: sin piezas.json, .claude ni .env.
    El nombre de esa carpeta es el nombre del proyecto en Vercel; su .vercel se conserva entre despliegues."""
    destino = Path(raiz) / ".master-web" / "publicar" / nombre
    destino.mkdir(parents=True, exist_ok=True)
    for f in destino.iterdir():
        if f.name == ".vercel": continue
        shutil.rmtree(f) if f.is_dir() else f.unlink()
    for f in Path(carpeta).rglob("*"):
        rel = f.relative_to(carpeta)
        if f.is_file() and not (set(rel.parts) & EXCLUIR) and not f.name.startswith(".env"):
            (destino / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, destino / rel)
    return destino


def proyecto_existe(exe, nombre, equipo=""):
    cmd = [exe, "project", "inspect", nombre] + (["--scope", equipo] if equipo else [])
    return subprocess.run(cmd, capture_output=True, text=True, timeout=120).returncode == 0


def deploy_cli(exe, carpeta, prod, equipo="", primer_despliegue=False):
    if equipo and not EQUIPO_OK.match(equipo):
        raise SystemExit(f"Nombre de equipo no válido: {equipo!r} (solo minúsculas, números y guiones)")
    # Vercel publica en PRODUCCIÓN el primer despliegue de un proyecto nuevo, aunque se pida --target=preview
    # (verificado el 30-nov-2026). Por eso un proyecto nuevo necesita el OK explícito del dueño.
    if not prod and not proyecto_existe(exe, Path(carpeta).name, equipo) and not primer_despliegue:
        raise SystemExit(
            f"El proyecto '{Path(carpeta).name}' no existe en Vercel: su primer despliegue sale en PRODUCCIÓN (pública), "
            "aunque se pida preview. Pídele OK al dueño y repite con --primer-despliegue, o usa un proyecto existente con --nombre.")
    cmd = [exe, "deploy", str(carpeta), "--yes", "--prod" if prod else "--target=preview"]
    if equipo: cmd += ["--scope", equipo]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=900)
    salida = (r.stdout or "") + "\n" + (r.stderr or "")
    if '"choices"' in salida and not equipo:
        nombres = re.findall(r'"name":\s*"([^"]+)"', salida)
        print("La cuenta de Vercel tiene varios equipos: " + ", ".join(nombres), file=sys.stderr)
        print("Pregúntale a la persona cuál usar y repite con --equipo <nombre>. No lo elijas tú.", file=sys.stderr)
        raise SystemExit(3)
    urls = re.findall(r"https://[\w.-]+\.vercel\.app", salida)
    if r.returncode != 0 or not urls:
        raise SystemExit("Vercel falló:\n" + salida[-1500:])
    # stdout de `vercel deploy` es la URL única del despliegue; el alias corto (<proyecto>.vercel.app) es producción.
    lineas = [l.strip() for l in (r.stdout or "").splitlines() if l.strip().startswith("https://")]
    unicas = [u for u in urls if not u.endswith(f"//{Path(carpeta).name}.vercel.app")]
    url = lineas[-1] if lineas else (unicas or urls)[-1]
    return {"url": url, "tipo": "producción" if prod else "preview", "via": "vercel cli"}


def deploy_reclamable(carpeta):
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tar:
        for f in Path(carpeta).rglob("*"):
            rel = f.relative_to(carpeta)
            if f.is_file() and not (set(rel.parts) & EXCLUIR) and not f.name.startswith(".env"):
                tar.add(f, arcname=str(rel).replace(os.sep, "/"))
    datos = buf.getvalue()
    if len(datos) > 40_000_000: raise SystemExit("El paquete pasa de 40 MB: optimiza imágenes y video.")
    frontera = uuid.uuid4().hex
    cuerpo = (f"--{frontera}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"web.tgz\"\r\n"
              f"Content-Type: application/gzip\r\n\r\n").encode() + datos + f"\r\n--{frontera}--\r\n".encode()
    req = urllib.request.Request(RECLAMABLE, data=cuerpo, method="POST",
                                 headers={"Content-Type": f"multipart/form-data; boundary={frontera}", "User-Agent": "master-web"})
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            resp = json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raise SystemExit(f"El despliegue reclamable falló ({e.code}): {e.read()[:300]!r}")
    if "error" in resp or not resp.get("previewUrl"):
        raise SystemExit(f"Respuesta inesperada: {str(resp)[:300]}")
    return {"url": resp["previewUrl"], "reclamar": resp.get("claimUrl", ""), "tipo": "preview reclamable", "via": "sin cuenta"}


URL_VERCEL = re.compile(r"^https://[a-z0-9-]+(\.[a-z0-9-]+)*\.vercel\.app/?$")
EQUIPO_OK = re.compile(r"^[a-z0-9][a-z0-9-]{0,62}$")


def verificar_cli(url, titulo, equipo="", cwd=None):
    """Despliegue protegido: lo lee con la sesión del dueño (`vercel curl`) y compara el título.
    En Windows `vercel` es un .cmd: solo recibe URL y equipo que pasen las listas blancas de arriba."""
    if not URL_VERCEL.match(url) or (equipo and not EQUIPO_OK.match(equipo)):
        return "protegida por Vercel (URL o equipo con formato no válido: no se verifica por la CLI)"
    exe = shutil.which("vercel") or shutil.which("vercel.cmd")
    if not exe:
        return "protegida por Vercel (no pude leerla sin la CLI)"
    cmd = [exe, "curl", "/", "--deployment", url, "--yes"] + (["--scope", equipo] if equipo else [])
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore", timeout=120, cwd=cwd)
    if titulo and titulo.lower()[:40] not in (r.stdout or "").lower():  # el primer curl puede enlazar el proyecto: un reintento
        time.sleep(5)
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore", timeout=120, cwd=cwd)
    if titulo and titulo.lower()[:40] in (r.stdout or "").lower():
        return "ok (protegida por Vercel; verificada con la sesión del dueño)"
    return "protegida por Vercel (no pude confirmar el título con vercel curl)"


def verificar(url, titulo, equipo="", cwd=None, intentos=36, usar_cli=True):
    for _ in range(intentos):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "master-web"}), timeout=20) as r:
                if "vercel.com/sso" in r.geturl() or "vercel.com/login" in r.geturl():
                    return (verificar_cli(url, titulo, equipo, cwd) if usar_cli else "protegida por Vercel (sin cuenta: ábrela con el enlace de reclamar)"), 401
                html = r.read().decode("utf-8", errors="ignore")
                if "Protected by Vercel Authentication" in html or "vercel.com/sso-api" in html:
                    return (verificar_cli(url, titulo, equipo, cwd) if usar_cli else "protegida por Vercel (sin cuenta: ábrela con el enlace de reclamar)"), 401
                ok_titulo = (not titulo) or (titulo.lower()[:40] in html.lower())
                return ("ok" if ok_titulo else "sirve otra página (título distinto)"), r.status
        except urllib.error.HTTPError as e:
            if e.code in (401, 403): return (verificar_cli(url, titulo, equipo, cwd) if usar_cli else "protegida por Vercel (sin cuenta: ábrela con el enlace de reclamar)"), e.code
            if e.code in (404,) or e.code >= 500: time.sleep(5); continue
            return f"error {e.code}", e.code
        except Exception:
            time.sleep(5)
    return "no respondió en 3 minutos", 0


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("carpeta"); ap.add_argument("--prod", action="store_true"); ap.add_argument("--sin-cuenta", action="store_true")
    ap.add_argument("--raiz", default="."); ap.add_argument("--nombre", default=""); ap.add_argument("--equipo", default="", help="equipo (scope) de Vercel"); ap.add_argument("--seco", action="store_true")
    ap.add_argument("--primer-despliegue", action="store_true", help="proyecto nuevo: su primer despliegue sale en producción; solo con OK del dueño")
    a = ap.parse_args()
    if a.prod and a.sin_cuenta: raise SystemExit("--prod necesita la cuenta del dueño; no se combina con --sin-cuenta.")
    aud = revisar_auditoria(a.raiz, a.carpeta)
    carpeta = publicable(a.carpeta, a.seco)
    titulo = titulo_de(carpeta)
    print(f"Auditoría: 0 graves, {aud.get('avisos', 0)} avisos · carpeta: {carpeta} · título: {titulo!r}")
    exe, quien = (None, "") if a.sin_cuenta else vercel_cli()
    if a.seco:
        print(f"Modo seco: publicaría como {'producción' if a.prod else 'preview'} vía "
              f"{'vercel cli (' + quien + ')' if exe else ('sin cuenta' if a.sin_cuenta else 'nada: ' + quien)}")
        return
    if a.sin_cuenta:
        res = deploy_reclamable(carpeta)
    elif exe:
        sys.path.insert(0, str(Path(__file__).parent))
        import estado
        nombre = slug(a.nombre or estado.leer(a.raiz).get("negocio", "") or Path(a.carpeta).resolve().name)
        publicada = preparar(carpeta, a.raiz, nombre)
        res = deploy_cli(exe, publicada, a.prod, a.equipo, a.primer_despliegue)
        res["carpeta_publicada"] = str(publicada)
        res["proyecto"] = nombre
    else:
        raise SystemExit(f"Vercel CLI {quien}. Opción sin cuenta: --sin-cuenta (con autorización).")
    estado_v, codigo = verificar(res["url"], titulo, a.equipo, res.get("carpeta_publicada"), usar_cli=not a.sin_cuenta)
    res.update({"verificacion": estado_v, "status": codigo})
    sys.path.insert(0, str(Path(__file__).parent))
    import estado
    pares = [f"url={res['url']}", f"publicacion={res['tipo']} · {estado_v}"]
    if res.get("reclamar"): pares.append(f"reclamar={res['reclamar']}")
    estado.fijar(pares, a.raiz)
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
