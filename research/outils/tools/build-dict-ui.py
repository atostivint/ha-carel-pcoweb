#!/usr/bin/env python3
"""Extrait la table des variables du WPM depuis l'interface web Dimplex (plugin NWPM).

Les pages du plugin référencent chaque donnée par une balise <%var(0,TYPE,INDEX)%>
où TYPE = 1 (digital) | 2 (analogique) | 3 (entier) — même espace d'index que les
tables SNMP .1/.2/.3 de la carte (9839.2.1.TYPE.INDEX.0).

Sortie : docs/dictionnaire/ui_tags_<paquet>.csv  (page, type, index, cle, label_fr, label_de)
"""
import csv, pathlib, re, sys, unicodedata

BASE = pathlib.Path('/root/workspace/Alexandre/Perso/chauffage-dimplex')
OUT = BASE / 'docs/dictionnaire'
OUT.mkdir(parents=True, exist_ok=True)

TAG = re.compile(r"var\(0,(\d),(\d+)(?:,(\d+),(\d+))?\)")
WRITE = re.compile(r"script:var\(0,(\d),(\d+)")
LBL = re.compile(r"(?:document\.write\(([A-Za-z_][A-Za-z0-9_]*)\)|CurrUnit\.([A-Za-z_][A-Za-z0-9_]*)|GetLabel\('([^']+)'\)|id=['\"]([A-Za-z_][A-Za-z0-9_]*)['\"])")
LANG = re.compile(r"var\s+([A-Za-z_][A-Za-z0-9_]*)\s*=\s*'([^']*)'")

def read(p):
    return p.read_text(encoding='latin-1', errors='ignore')

def labels(pkg):
    """clé -> libellé, pour toutes les langues disponibles"""
    out = {}
    for code in ('fr', 'de', 'en'):
        f = pkg / f'flash/http/lang/{code}_language.js'
        if not f.exists():
            continue
        d = {}
        for k, v in LANG.findall(read(f)):
            d[k] = v.strip()
        out[code] = d
    return out

def scan(pkg, nom):
    langs = labels(pkg)
    rows, pages = [], 0
    for page in sorted((pkg / 'flash/http').rglob('*.html')):
        pages += 1
        lignes = read(page).replace('\r', '').split('\n')
        # balise -> clés candidates (libellé JS repéré dans un voisinage de 8 lignes)
        for n, ligne in enumerate(lignes):
            if 'var(0,' not in ligne:
                continue
            for m in TAG.finditer(ligne) or []:
                pass
            for m in TAG.finditer(ligne):
                typ, idx = int(m.group(1)), int(m.group(2))
                cle = ''
                for k in range(n, max(-1, n - 8), -1):
                    lm = LBL.search(lignes[k])
                    if lm:
                        cle = next(g for g in lm.groups() if g)
                        break
                if not cle:
                    # repli : première clé sur la même ligne
                    sm = re.search(r"([A-Z][A-Za-z0-9_]{3,})", ligne)
                    cle = sm.group(1) if sm else ''
                rows.append(dict(paquet=nom, page=str(page.relative_to(pkg)), type=typ, index=idx,
                                 cle=cle,
                                 label_fr=langs.get('fr', {}).get(cle, ''),
                                 label_de=langs.get('de', {}).get(cle, ''),
                                 label_en=langs.get('en', {}).get(cle, ''),
                                 balise=m.group(0)))
    return rows, pages

if __name__ == '__main__':
    paquets = {
        'h12_A149_2013': BASE / 'docs/plugins/x/nwpm_h12_a149',
        'h13_Hx_2021': BASE / 'docs/plugins/x/install-plug-NWPM_h13_Hx-Software',
    }
    for nom, pkg in paquets.items():
        if not pkg.exists():
            continue
        rows, pages = scan(pkg, nom)
        dest = OUT / f'ui_tags_{nom}.csv'
        with open(dest, 'w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else
                               ['paquet', 'page', 'type', 'index', 'cle', 'label_fr', 'label_de', 'label_en', 'balise'])
            w.writeheader(); w.writerows(rows)
        par_type = {t: len({r['index'] for r in rows if r['type'] == t}) for t in (1, 2, 3)}
        nommes = len({(r['type'], r['index']) for r in rows if r['label_fr']})
        print(f"{nom}: {pages} pages, {len(rows)} balises, index distincts par type={par_type}, dont nommés FR={nommes} -> {dest.name}")
