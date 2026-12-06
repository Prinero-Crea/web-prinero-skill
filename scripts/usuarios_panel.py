"""Crea los usuarios del panel con contraseña temporal (deben cambiarla al entrar).

Uso: python usuarios_panel.py <carpeta-insumos> usuario:"Nombre" [usuario2:"Nombre 2" ...]
- Guarda usuario y contraseña en <carpeta-insumos>/accesos-panel-PRIVADO.txt (fuera del repo, nunca en el chat).
- Imprime el SQL (solo sal y hash) para correrlo en D1 con el conector de Cloudflare.
Compatible con lib/seguridad.js: PBKDF2-SHA256, 100000 iteraciones, sal hex como texto, 32 bytes.
"""
import hashlib, os, secrets, sys, re

ABC = 'abcdefghjkmnpqrstuvwxyzABCDEFGHJKMNPQRSTUVWXYZ23456789'

def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    carpeta, pares = sys.argv[1], sys.argv[2:]
    lineas, sql = [], []
    for par in pares:
        user, _, nombre = par.partition(':')
        user = user.strip().lower()
        if not re.fullmatch(r'[a-z0-9._-]{3,32}', user):
            sys.exit('Nombre de usuario no válido')
        pw = ''.join(secrets.choice(ABC) for _ in range(14))
        sal = secrets.token_hex(16)
        h = hashlib.pbkdf2_hmac('sha256', pw.encode(), sal.encode(), 100000, 32).hex()
        lineas.append(f'Usuario: {user}\nContraseña temporal: {pw}\n')
        nombre = (nombre or user).replace("'", "''")
        sql.append(f"INSERT OR IGNORE INTO users (username,name,role,salt,hash,must_change) VALUES ('{user}','{nombre}','admin','{sal}','{h}',1);")
    os.makedirs(carpeta, exist_ok=True)
    destino = os.path.join(carpeta, 'accesos-panel-PRIVADO.txt')
    fd = os.open(destino, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, 'w', encoding='utf-8') as f:
        os.chmod(destino, 0o600)
        f.write('Panel: https://<dominio>/administra\nAl entrar la primera vez pide cambiar la contraseña.\n'
                'No subir este archivo a GitHub ni mandarlo por un chat público.\n\n' + '\n'.join(lineas))
    print('Contraseñas guardadas en', destino)
    print('\n'.join(sql))

if __name__ == '__main__':
    main()
