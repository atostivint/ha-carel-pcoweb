#!/usr/bin/env python3
"""Construit le dictionnaire des variables du régulateur Dimplex WPM 2006 plus
à partir des tableaux du wiki constructeur (NWPM Modbus TCP) + du relevé SNMP live.

Entrées :
  docs/nwpm-raw-tables.json      (tableaux extraits du wiki Atlassian, format listes)
  snmp/full_walk.txt             (snmpbulkwalk complet de l'arbre Carel 9839)
Sorties :
  docs/dictionnaire/wpm_h_analog.csv     (table SNMP .2 — Float 16 bit, index = adresse H)
  docs/dictionnaire/wpm_h_digital.csv    (table SNMP .1 — boolean/Coil,  index = adresse H)
  docs/dictionnaire/wpm_h_integer.csv    (table SNMP .3 — uint16,        index = adresse H)
  docs/dictionnaire/wpm_h_settings.csv   (réglages, adresses 5xxx : non accessibles en SNMP)
  docs/dictionnaire/wpm_h_codes.json     (tables de décodage : états, défauts, sondes)
  docs/dictionnaire/inventaire_snmp.csv  (621 emplacements + valeur live + nom documenté)
"""
import csv, json, pathlib, re, datetime

BASE = pathlib.Path('/root/workspace/Alexandre/Perso/chauffage-dimplex')
OUT = BASE / 'docs/dictionnaire'
OUT.mkdir(parents=True, exist_ok=True)

raw = json.load(open(BASE / 'docs/nwpm-raw-tables.json'))
T = {t['i']: t['rows'] for t in raw}

def num(s):
    s = (s or '').strip().replace(',', '.')
    return s if re.fullmatch(r'-?\d+(\.\d+)?', s) else ''

def small_h(s):
    """adresse H utilisable dans une table SNMP (1..207)"""
    n = num(s)
    return int(n) if n and 1 <= int(n) <= 207 else ''

analog, digital, integer, settings = [], [], [], []

# --- table 5 : Betriebsdaten (Float 16 bit) -> table SNMP .2 -------------------
for r in T[5][2:]:
    if len(r) < 7 or not r[0] or r[0] in ('Passiv Kühlen', 'Passiv/Aktiv Kühlen', 'Solar', 'Lüftung'):
        continue
    h = small_h(r[2])
    if h:
        analog.append(dict(h=h, nom=r[0], type=r[3], acces=r[5], unite=r[6],
                           section='Mesures / Betriebsdaten'))

# --- table 6 : Historie (uint16, heures & énergies) --------------------------
for r in T[6][2:]:
    if len(r) < 7 or not r[0]:
        continue
    h = small_h(r[2])
    row = dict(h=h or r[2], nom=r[0], type=r[3], acces=r[5], unite=r[6], section='Historie')
    (integer if h else settings).append(row)

# --- table 22 : Eingänge (Coil) ---------------------------------------------
for r in T[22][4:]:
    if len(r) < 6 or not num(r[2]):
        continue
    h = small_h(r[2])
    digital.append(dict(h=h if h else r[2], nom=r[0], type=r[3], acces=r[5],
                        section='Entrées (Eingänge)', snmp='oui' if h else 'non'))

# --- table 23 : Ausgänge (Coil) ---------------------------------------------
for r in T[23][2:]:
    if len(r) < 6:
        continue
    h = small_h(r[2])
    digital.append(dict(h=h if h else r[2], nom=r[0], type=r[3], acces=r[5],
                        section='Sorties (Ausgänge)', snmp='oui' if h else 'non'))

# --- table 17 : Displayanzeigen (uint16 : état, défauts, sondes) -------------
# lignes : [nom, L/M, J, H, type, COIL/REG, R/W, min, max]
for r in T[17][2:]:
    if len(r) < 7 or not r[0]:
        continue
    h = small_h(r[3])
    integer.append(dict(h=h if h else r[3], nom=r[0], type=r[4], acces=r[6],
                        section='Affichage (Displayanzeigen)', snmp='oui' if h else 'non'))

# --- réglages (tables 7..16, 24) : adresses 5xxx ou petites -------------------
for i in range(7, 17):
    for r in T.get(i, [])[2:]:
        if len(r) < 6 or not r[0] or not num(r[1]):
            continue
        h = num(r[2]) if len(r) > 2 else ''
        settings.append(dict(section=f'réglages (table {i})', nom=r[0], adr_jlm=num(r[1]),
                             adr_h=h, type=r[3], acces=r[5] if len(r) > 5 else '',
                             min=r[6] if len(r) > 6 else '', max=r[7] if len(r) > 7 else '',
                             unite=r[8] if len(r) > 8 else ''))

# --- tables de décodage ------------------------------------------------------
codes = {}
for i, nom in ((18, 'Statusmeldungen'), (19, 'Sperren (Wärmepumpe)'),
               (20, 'Störmeldungen (défauts)'), (21, 'Sensorik (sondes)')):
    rows = T.get(i, [])
    if not rows:
        continue
    head = rows[0]
    codes[nom] = {'entetes': head,
                  'valeurs': [dict(zip(head + ['x'] * 4, r)) for r in rows[1:]]}

# --- valeurs live SNMP -------------------------------------------------------
live = {'1': {}, '2': {}, '3': {}}
for l in (BASE / 'snmp/full_walk.txt').read_text(errors='ignore').splitlines():
    m = re.match(r'^\.1\.3\.6\.1\.4\.1\.9839\.2\.1\.(\d)\.(\d+)\.\d+ = INTEGER: (-?\d+)$', l)
    if m:
        live[m.group(1)][int(m.group(2))] = int(m.group(3))

SCALE = {'2': 0.1}          # table analogique : dixièmes d'unité
FILL = -858993460           # 0xCCCCCCCC = emplacement non initialisé

nom_analog = {a['h']: a for a in analog if isinstance(a['h'], int)}
nom_digital = {d['h']: d for d in digital if isinstance(d['h'], int)}
nom_integer = {i['h']: i for i in integer if isinstance(i['h'], int)}

TS = datetime.datetime.now().astimezone().isoformat(timespec='seconds')
inv = []
for tab, label in (('1', 'digital'), ('2', 'analogique'), ('3', 'entier')):
    for idx in sorted(live[tab]):
        raw_v = live[tab][idx]
        abs_, src = '', ''
        if tab == '2':
            abs_ = round(raw_v * SCALE['2'], 1)
        if tab == '1':
            abs_, src = ('actif' if raw_v == 1 else 'inactif'), 'hypothèse (H=adresse)'
        nom = (nom_analog if tab == '2' else nom_digital if tab == '1' else nom_integer).get(idx, {})
        if nom:
            src = 'wiki Dimplex (colonne WPM-Software H)'
        inv.append(dict(table=tab, index=idx, valeur_brute=raw_v, valeur=abs_,
                        nom=nom.get('nom', ''), unite=nom.get('unite', nom.get('unit', '')),
                        section=nom.get('section', ''), source=src,
                        actif=('non' if raw_v == FILL else 'oui'),
                        releve=TS))

def dump(path, rows, champs):
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=champs, extrasaction='ignore')
        w.writeheader(); w.writerows(rows)

dump(OUT / 'wpm_h_analog.csv', analog, ['h', 'nom', 'type', 'acces', 'unite', 'section'])
dump(OUT / 'wpm_h_digital.csv', digital, ['h', 'nom', 'type', 'acces', 'section', 'snmp'])
dump(OUT / 'wpm_h_integer.csv', integer, ['h', 'nom', 'type', 'acces', 'section', 'snmp'])
dump(OUT / 'wpm_h_settings.csv', settings,
     ['section', 'nom', 'adr_jlm', 'adr_h', 'type', 'acces', 'min', 'max', 'unite'])
dump(OUT / 'inventaire_snmp.csv', inv,
     ['table', 'index', 'nom', 'unite', 'section', 'valeur_brute', 'valeur', 'actif', 'source', 'releve'])
json.dump(codes, open(OUT / 'wpm_h_codes.json', 'w'), ensure_ascii=False, indent=1)

doc_ok = sum(1 for r in inv if r['source'].startswith('wiki'))
print(f"analog={len(analog)} digital={len(digital)} integer={len(integer)} settings={len(settings)}")
print(f"inventaire SNMP={len(inv)} lignes ; nommées (doc wiki)={doc_ok}")
print("actifs:", {t: sum(1 for r in inv if r['table'] == t and r['actif'] == 'oui') for t in '123'})
print("sorties ->", OUT)
