# Dominios: dónde comprar barato y cómo conectarlos a Cloudflare Pages

Los precios cambian: vuelve a revisarlos antes de recomendar.
La usuaria compra y paga el dominio (cuentas y pagos los hace ella). La renovación la paga el cliente.

## Dónde comprar un .com
Lo que busca la usuaria: un .com que cueste 1 USD o menos el primer año y que al renovar no pase de 20 USD.

| Dónde | 1er año | Renovación | Ojo |
|---|---|---|---|
| **IONOS EE. UU. (ionos.com)** | **1 USD por 1 año** | **20 USD** | El único que cumple. Al pagar, **quita Domain Guard** (15 USD al año) y el paquete de .info, .org y .store "gratis" (luego 20–84 USD). El precio de 1 USD es para un solo dominio por compra. Acepta Colombia con Visa, Mastercard o PayPal. |
| Cloudflare Registrar | ~11 USD | ~11 USD | Lo más barato a largo plazo, sin subidas. |
| Porkbun / Dynadot / Spaceship | 3,7–11,8 USD | 10,9–11,8 USD | Precio limpio. |
| GoDaddy / Hostinger | "1 peso" | 18–25 USD | **Obligan a comprar 3 años juntos.** |
| Namecheap | 6,5 USD con código | ~20 USD | Más de 1 USD el primer año. |
| XServer (Japón) | gratis | ~12 USD | Todo en japonés, pide dirección y teléfono de Japón. No usar. |

- .online, .site, .store y .shop cuestan alrededor de 1 USD, pero renuevan a 28–84 USD al año. Para un negocio, mejor un .com.
- Truco para pagar menos: comprar a 1 USD y, **pasados 60 días** (regla de ICANN), trasladarlo a Cloudflare
  (~11 USD, que suman un año).
- Ejemplo ficticio: prinero.example. Confirma el dominio exacto antes de configurar.

## Comprobar que la compra terminó
`curl https://rdap.verisign.com/com/v1/domain/<dominio>`: **404 = no está registrado**, aunque el cliente diga
que pagó (la compra pudo quedar a medias, esperando pago o correo). Si responde, mira el registrador, la fecha y los
nameservers. Si todavía son los de IONOS, terminan en `ui-dns`.

## Conectar a Cloudflare Pages (conector, `execute`)
1. Zona: `POST /zones {name, account:{id}, type:'full'}` → da los **nameservers** (en esta cuenta salieron
   `jimmy.ns.cloudflare.com` y `ulla.ns.cloudflare.com`; usa siempre los que responda la API).
2. Dominio en el proyecto: `POST /accounts/{id}/pages/projects/<proyecto>/domains {name}` para el dominio y para
   `www.` del dominio.
3. DNS: `CNAME` del dominio y de `www` a `<proyecto>.pages.dev` con proxy activado.
4. Dile a la usuaria qué hacer en IONOS: entrar a Dominios y SSL → el dominio → Servidores de nombres →
   personalizados, poner los 2 de Cloudflare, borrar los `ui-dns` y **desactivar DNSSEC**.
5. Cuando diga que ya: revisa con RDAP o `nslookup -type=ns <dominio> 1.1.1.1`. Luego
   `PUT /zones/{id}/activation_check`. La zona pasa a `active` casi enseguida, pero el **certificado tarda unos
   minutos**. Espéralo con un bucle `curl` en segundo plano (llamadas largas al conector se cortan).
6. Cuando abra con candado: `REDIRIGIR_PAGES_DEV = true` en `functions/_middleware.js`. El `www` ya redirige solo.
   Verifica las 4 direcciones (dominio 200; www, `.pages.dev` y `.pages.dev/administra` con 301 al dominio).
7. SEO: cambia canonical, `og:url`, JSON-LD, sitemap, robots y llms.txt al dominio (o usa
   `seo.py --dominio … --aplicar`). Quita del proyecto los dominios viejos que no se compraron.
8. La usuaria hace: Search Console (enviar sitemap), sitio web en la ficha de Google Maps y en Instagram.
