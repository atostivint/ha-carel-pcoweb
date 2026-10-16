#!/usr/bin/env python3
"""Copie locale (lecture seule) du contenu de la carte Carel pCOWeb / NWPM
du WPM 2006 plus — analyse du programme embarqué et des journaux.

Usage :
  fetch-pcoweb-fs.py list                  # arborescence + tailles (LIST seul)
  fetch-pcoweb-fs.py get <chemin> [...]    # télécharge les sous-arbres indiqués

Lecture seule : LIST + RETR uniquement (aucun STOR/DELE/MKD/RNFR).
Identifiants lus dans ~/.netrc (machine 192.168.59.230).
"""
import ftplib, netrc, pathlib, sys, time

HOST = '192.168.59.230'
OUT = pathlib.Path('/root/workspace/Alexandre/Perso/chauffage-dimplex/nwpm-fs')
OUT.mkdir(parents=True, exist_ok=True)
SKIP = ('/dev', '/proc', '/sys', '/rom', '/tmp/.X11', '/initrd/dev', '/initrd/var_old', '/bin', '/sbin', '/lib', '/usr/bin', '/usr/sbin', '/usr/lib', '/usr/share')
auth = netrc.netrc().authenticators(HOST)

def connect():
    f = ftplib.FTP(HOST, timeout=45)
    f.login(auth[0], auth[2])
    f.encoding = 'latin-1'
    return f

ftp = connect()
listing, nfiles, nbytes = [], 0, 0

def entries_of(path):
    """Le serveur FTP de la carte (2006) n'implémente pas MLSD : on parse LIST."""
    global ftp
    for essai in (1, 2, 3):
        try:
            lignes = []
            ftp.retrlines(f'LIST {path}', lignes.append)
            out = []
            for l in lignes:
                parts = l.split(None, 8)
                if len(parts) < 9:
                    continue
                perms, size, nom = parts[0], parts[4], parts[8]
                if nom in ('.', '..'):
                    continue
                typ = 'dir' if perms.startswith('d') else 'file' if perms.startswith('-') else 'other'
                out.append((nom, {'type': typ, 'size': size}))
            return out
        except Exception as e:
            if essai == 3:
                print(f"  ! LIST {path}: {e}")
                return []
            time.sleep(2); ftp = connect()
    return []

def walk(path, mode, roots):
    global ftp, nfiles, nbytes
    if any(path == s or path.startswith(s + '/') for s in SKIP):
        return
    for name, facts in sorted(entries_of(path)):
        full = path.rstrip('/') + '/' + name
        typ, size = facts.get('type', ''), int(facts.get('size', 0) or 0)
        if typ == 'dir':
            listing.append(f"DIR            {full}")
            walk(full, mode, roots)
        elif typ == 'file':
            listing.append(f"{size:>10}  {full}")
            if mode == 'get' and any(full.startswith(r) for r in roots):
                local = OUT / full.lstrip('/')
                local.parent.mkdir(parents=True, exist_ok=True)
                for essai in (1, 2):
                    try:
                        with open(local, 'wb') as f:
                            ftp.retrbinary(f'RETR {full}', f.write)
                        nfiles += 1; nbytes += size
                        break
                    except Exception as e:
                        if essai == 2:
                            print(f"  ! RETR {full}: {e}")
                        else:
                            time.sleep(2); ftp = connect()
        else:
            listing.append(f"?{typ:<11} {full}")

mode = sys.argv[1] if len(sys.argv) > 1 else 'list'
roots = sys.argv[2:] if mode == 'get' else []
walk('/', mode, roots)
try:
    ftp.quit()
except Exception:
    pass
(OUT / ('_listing.txt' if mode == 'list' else '_listing-get.txt')).write_text('\n'.join(listing))
print(f"{len(listing)} entrées ; {nfiles} fichiers copiés ({nbytes/1024/1024:.2f} Mio)")
if mode == 'list':
    print('\n'.join(listing))
