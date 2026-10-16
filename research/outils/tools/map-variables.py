#!/usr/bin/env python3
"""Cartographie des variables du WPM 2006 plus (H_55) exposées par le NWPM/pCOWeb.

Méthode :
  1. les pages HTML du plugin Dimplex référencent chaque donnée par
     <%var(0,TYPE,INDEX)%> (lecture) ou ?script:var(0,TYPE,INDEX,MIN,MAX) (écriture),
     TYPE = 1 digital | 2 analogique (×0,1) | 3 entier
  2. ces mêmes (TYPE,INDEX) sont l'arbre SNMP 1.3.6.1.4.1.9839.2.1.TYPE.INDEX.0
     de la carte (une seule et même table de variables pCO)
  3. on associe donc libellé (langue FR/DE) + bornes + valeur live

Sorties dans docs/dictionnaire/ :
  registre-variables.csv   — TYPE,INDEX,libellé FR/DE,min,max,page,unité,valeur live
  registre-variables.json  — idem en JSON
  rapport-controle.txt     — taux de remplissage, valeurs hors bornes, index inconnus
"""
import csv, json, pathlib, re, subprocess, sys, collections

BASE = pathlib.Path('/root/workspace/Alexandre/Perso/chauffage-dimplex')
# (priorité, racine web) — priorité 1 = interface la plus récente (Hx, 2021) pour H_50+
UI_ROOTS = [
    (1, BASE / 'docs/plugins/x/nwpm_gd0_v16/http'),
    (2, BASE / 'docs/plugins/x/install-plug-NWPM_h13_Hx-Software/http'),
    (3, BASE / 'docs/plugins/x/nwpm_h12_a149/flash/http'),
]
OUT = BASE / 'docs/dictionnaire'
HOST, COMM = '192.168.59.230', 'public'

TAG = re.compile(r"var\(0,(\d),(\d+)(?:,(-?\d+),(-?\d+))?\)")
WRITE_TAG = re.compile(r"script:var\(0,(\d),(\d+),(-?\d+),(-?\d+)\)")
DOCWRITE = re.compile(r"(?:document\.writeln|document\.write)\s*\(\s*([A-Za-z_][A-Za-z0-9_.]*)|CurrUnit\.([A-Za-z_][A-Za-z0-9_.]*)")
LANGDEF = re.compile(r"var\s+([A-Za-z_][A-Za-z0-9_]*)\s*=\s*'([^']*)'")

def load_lang(root, code):
    f = root / f'lang/{code}_language.js'
    if not f.exists():
        return {}
    return {k: v.strip() for k, v in LANGDEF.findall(f.read_text(encoding='latin-1', errors='ignore'))}

def clean(txt):
    txt = re.sub(r"<script.*?</script>", " ", txt, flags=re.S | re.I)
    txt = re.sub(r"<[^>]+>", " ", txt)
    txt = txt.replace('&nbsp;', ' ').replace('&amp;', '&')
    return re.sub(r"\s+", " ", txt).strip()

UNITES = ('°C', '&deg;C', 'K', 'min', 'h', 's', '%', 'bar', 'l', 'l/min', 'l/h', 'kW', 'kWh', 'Hz', 'V', 'mA',
          'ppm', '°', 'ohm', 'Imp', 'lmp', 'Stk', 'W', 'A', 'm3/h', 'Jahr', 'Tag', 'Monat')
GARBAGE = re.compile(r'(style|display|document|function|var\s|<|>|"|\'|=|;&|@|https?://)')
OPTIONS = {'oui', 'non', 'out', 'off', 'on', 'ein', 'aus', 'ferme', 'fermé', 'fermee', 'fermée', 'closed',
           'open', 'confort', 'reduit', 'réduit', 'ja', 'nein', 'yes', 'no', 'auto', 'marche', 'arret', 'arrêt'}
def junk(lab):
    """rejette les libellés qui ne sont que des textes d'option (Oui/Non/Out/Fermé…) captés au voisinage"""
    return lab.strip().lower() in OPTIONS
BADROW = {'date', 'heure', 'minute', 'nom', 'type', 'index', 'unité', 'unite', 'valeur', 'texte', 'page'}
def junk_row(lab):
    """rejette un libellé de ligne qui n'est qu'un intitulé de groupe (Date, Nom, Valeur…)"""
    return lab.strip().lower() in BADROW
SAME_LINE_CMT = re.compile(r'<!--\s*([^<>]{3,60}?)\s*-->')
JS_ALIAS = re.compile(r"var\s+([A-Za-z_]\w*)\s*=\s*(?:parseInt\()?\s*[\"']?<%var\(0,(\d),(\d+)\)%>")
# libellés reconstitués depuis le code des pages (assignations explicites, vérifiables) :
# h_index.html : time[0]=<%var(0,3,27)%> time[1]=<%var(0,3,28)%> date[0]=<%var(0,3,31)%> date[1]=<%var(0,3,29)%> date[2]=<%var(0,3,32)%>
OVERRIDE = {
    (3, 27): ('Heure (horloge du régulateur)', 'ui-page/h_index.html'),
    (3, 28): ('Minute', 'ui-page/h_index.html'),
    (3, 29): ('Mois', 'ui-page/h_index.html'),
    (3, 31): ('Jour', 'ui-page/h_index.html'),
    (3, 32): ('Année (2 derniers chiffres)', 'ui-page/h_index.html'),
}
# Drapeaux de présence/option : la page affiche une ligne « si var == 1 », et le commentaire
# allemand placé juste avant nomme exactement la ligne concernée (source : pages h13/h12).
FLAGS = {
    (1, 159): 'Mesure basse pression eau glycolée (disponible)',
    (1, 177): 'Température ambiante 2 (présente)',
    (1, 179): 'ZUP piscine (M16 en piscine, Oui/Non)',
    (1, 185): 'Sonde de fin de dégivrage (présente)',
    (1, 193): 'Contrôle du débit (présent)',
    (1, 195): 'Protection moteur compresseur (présente)',
    (1, 196): 'Programme Standard (actif)',
    (1, 197): 'Programme individuel : durée de chauffe (active)',
    (1, 199): 'Champs cachés / réservé (versteckte Felder)',
}
# Hypothèses : aucune source statique ne les nomme ; déduites du voisinage immédiat et de la
# valeur observée. Toujours préfixées « ≈ » pour rester distinguables d'un libellé établi.
HYP = {
    (1, 78): '≈ Option interne active (voisine de Programme individuel / RTM Econ)',
    (1, 172): '≈ Option interne active (zone « matériel » pCOe / pCOLarge)',
    (1, 192): '≈ Option interne active (zone des entrées In/Out)',
    (2, 7): '≈ Emplacement de température générique n°7 (aucun libellé côté régulateur)',
    (2, 11): '≈ Emplacement analogique non documenté dans l espace H (l adresse 11 = Raumtemperatur 1 dans l espace J/L : ne pas confondre)',
    (3, 52): '≈ Réglage interne n°52 (=1), voisin de « Température de consigne »',
    (3, 53): '≈ Réglage interne n°53 (=10)',
    (3, 54): '≈ Réglage interne n°54 (=5)',
    (2, 44): '≈ Sonde de température non raccordée (−49,5 °C) — emplacement générique',
}
# Corrections de libellés : la ligne du tableau vendeur ne portait qu'un intitulé de groupe
# (« Date »), le nom réel est lu dans le contrôle voisin (liste déroulante / commentaire).
FIX = {
    (1, 102): 'Pressostat haute pression : type (Oeffner/Schliesser)',
    (1, 103): 'Pressostat basse pression : type (Oeffner/Schliesser)',
    (1, 106): 'Optimisation pompe de chauffage (Ja/Nein — 1 = Nein = optimisation désactivée)',
}

# Libellés trompeurs issus du scraping UI (ligne voisine) corrigés par deux sources concordantes :
# la liste de points locale (colonne « H-Software ») et le document vendeur
# « Modbus RTU Anbindung » 08/2023 (colonne WPM_H).
CORRECT = {
    (1, 80): 'Sortie compresseur 1 (Verdichter 1) — à confirmer (doc 08/2023 seul)',
    (1, 81): 'Sortie compresseur 2 (Verdichter 2) — à confirmer (doc 08/2023 seul)',
    (2, 64): 'Compresseur 1 — compteur d heures de marche (Verdichter 1)',
    (2, 13): 'Code de défaut — Störmeldungen (voir table de décodage)',
    (2, 14): 'Code d état — Statusmeldungen (voir table de décodage)',
    (2, 94): 'Code de blocage — Wärmepumpe Sperre (voir table de décodage)',
    (2, 19): 'Température limite (Grenztemperatur)',
    (2, 20): 'Hystérésis du mélangeur (Mischer Hysterese)',
    (2, 41): 'Température sortie source (R6) — sonde de fin de dégivrage',
}

# Noms officiels du document 08/2023 (colonne WPM_H = espace d index du H_55),
# utilisés uniquement quand aucune source UI ne nomme l emplacement.
_D23 = pathlib.Path(__file__).resolve().parent.parent / 'docs' / 'internet' / 'lwpm410-h-index-names.json'
DOC2023 = {}
if _D23.exists():
    try:
        DOC2023 = {tuple(int(x) for x in k.split('.')): v
                   for k, v in json.loads(_D23.read_text(encoding='utf-8')).items()}
    except Exception:
        DOC2023 = {}


def dw_keys(text):
    """noms de variables passées à document.write/writeln ou CurrUnit.<nom>"""
    out = []
    for m in DOCWRITE.findall(text):
        for g in (m if isinstance(m, tuple) else (m,)):
            if g:
                out.append(g.split('.')[0])
    return out


def label_of(row, fr, de):
    """libellé d'une ligne de tableau : clés document.write/CurrUnit d'abord, sinon texte propre"""
    parts = []
    for k in dw_keys(row):
        v = fr.get(k) or de.get(k)
        if v:
            parts.append(v)
    for cell in re.findall(r"(?i)<td[^>]*>(.*?)</td>", row, flags=re.S):
        t = clean(cell)
        if 3 <= len(t) <= 70 and not GARBAGE.search(t) and t not in UNITES:
            parts.append(t)
    for p in parts:
        if p and p not in UNITES and not GARBAGE.search(p) and not junk_row(p) and not junk(p):
            return p[:80]
    return ''

def load_doc():
    """Noms officiels (doc vendeur : « Logvariablen » des tableaux wiki 5 à 9).
    Type doc : Analog -> SNMP .2 | Digital -> SNMP .1 | Integer -> SNMP .3
    Colonnes : soit [nom, idx J/L, idx H, typ] soit [nom, idx L, idx J, idx H, typ]."""
    tmap = {'analog': 2, 'digital': 1, 'integer': 3}
    f = BASE / 'docs/nwpm-wiki-tables.json'
    if not f.exists():
        return {}
    out = {}
    for t in json.loads(f.read_text()):
        if t['i'] not in (5, 6, 7, 8, 9):
            continue
        for r in t['rows']:
            cells = [str(c).strip() for c in r if str(c).strip()]
            if len(cells) < 3 or cells[0].lower() in ('namen', 'j/l-software', 'l-software'):
                continue
            typ = cells[-1].lower()
            if typ not in tmap:
                continue
            idx = cells[-2]
            if not idx.isdigit():
                continue
            nom = cells[0].strip()
            if len(nom) < 3 or GARBAGE.search(nom) or junk(nom):
                continue  # cellule d'entête, de contact ou de bas de tableau : ce n'est pas un nom
            out[(tmap[typ], int(idx))] = nom
    return out


def parse_script_tags():
    """Repli : balises situées hors tableau (blocs <script>), avec le libellé le plus proche.
    Provenance 'near' = à confirmer (moins fiable que l'association par ligne de tableau)."""
    out = {}
    for prio, ui in UI_ROOTS:
        if not ui.exists():
            continue
        fr, de = load_lang(ui, 'fr'), load_lang(ui, 'de')
        for page in sorted(ui.rglob('*.html')):
            rel = str(page.relative_to(ui))
            lignes = page.read_text(encoding='latin-1', errors='ignore').replace('\r', '').split('\n')
            for n, ligne in enumerate(lignes):
                for m in TAG.finditer(ligne):
                    typ, idx = int(m.group(1)), int(m.group(2))
                    lab = ''
                    for k in range(n, max(-1, n - 12), -1):
                        c = re.search(r"/\*\s*([^*]{3,60})\*/", lignes[k])
                        if c:
                            lab = c.group(1).strip(); break
                        keys = dw_keys(lignes[k])
                        if keys:
                            lab = fr.get(keys[0]) or de.get(keys[0]) or ''
                            if lab:
                                break
                    if not lab:
                        c = re.search(r"//\s*([A-Za-zÄÖÜäöüß][^<\n]{3,50})", ligne)
                        if c:
                            lab = c.group(1).strip()
                    if lab:
                        e = out.setdefault((typ, idx), dict(label='', page=rel, prio=99))
                        if prio <= e['prio']:
                            e.update(label=lab, page=rel, prio=prio)
    return out


def parse_js_alias():
    """Pages pilotées en JavaScript : la valeur est d'abord liée à un alias
    (var A17 = <%var(0,2,17)%>) puis affichée dans une ligne de tableau dont le
    libellé est une clé de langue. Renvoie (labels FR par clé, noms DE en commentaire)."""
    fr_out, de_out = {}, {}
    for prio, ui in UI_ROOTS:
        if not ui.exists():
            continue
        fr, de = load_lang(ui, 'fr'), load_lang(ui, 'de')
        for page in sorted(ui.rglob('*.html')):
            rel = str(page.relative_to(ui))
            lignes = page.read_text(encoding='latin-1', errors='ignore').replace('\r', '').split('\n')
            alias, comm = {}, {}
            for l in lignes:
                for m in JS_ALIAS.finditer(l):
                    alias[m.group(1)] = (int(m.group(2)), int(m.group(3)))
                    c = SAME_LINE_CMT.search(l)
                    if c:
                        comm[m.group(1)] = c.group(1)
            for l in lignes:
                ecrits = re.findall(r"document\.write(?:ln)?\s*\(\s*([A-Za-z_]\w*)\s*\)", l)
                vals = [n for n in ecrits if n in alias]
                cles = [n for n in ecrits if n not in alias and (n in fr or n in de)]
                if len(vals) == 1 and cles:
                    lab = fr.get(cles[0]) or de.get(cles[0]) or ''
                    if lab and not GARBAGE.search(lab):
                        e = fr_out.setdefault(alias[vals[0]], dict(label='', page=rel, prio=99))
                        if prio <= e['prio'] and len(lab) > len(e['label']):
                            e.update(label=lab, page=rel, prio=prio)
            for key, idx in alias.items():
                txt = comm.get(key, '')
                if len(txt) >= 4 and not GARBAGE.search(txt):
                    e = de_out.setdefault(idx, dict(label='', page=rel, prio=99))
                    if prio < e['prio']:
                        e.update(label=txt, page=rel, prio=prio)
    return fr_out, de_out


def parse_pages():
    """(type,index) -> meilleure info rencontrée, sur toutes les interfaces web connues"""
    info = {}
    for prio, ui in UI_ROOTS:
        if not ui.exists():
            continue
        fr, de = load_lang(ui, 'fr'), load_lang(ui, 'de')
        for page in sorted(ui.rglob('*.html')):
            rel = str(page.relative_to(ui))
            contenu = page.read_text(encoding='latin-1', errors='ignore')
            for row in re.split(r"(?i)<tr", contenu)[1:]:
                row = row.split('</tr>')[0]
                tags = [(int(m.group(1)), int(m.group(2)), m.group(3), m.group(4)) for m in TAG.finditer(row)]
                if not tags:
                    continue
                lab = label_of(row, fr, de)
                # unité : uniquement une unité connue (petite cellule de texte)
                unit = ''
                for c in (clean(c) for c in re.findall(r"(?i)<td[^>]*>(.*?)</td>", row, flags=re.S)):
                    if c in UNITES or c.replace('deg', '°') in UNITES:
                        unit = c
                        break
                for typ, idx, mn, mx in tags:
                    e = info.setdefault((typ, idx), dict(type=typ, index=idx, label_fr='', label_de='',
                                                         mn='', mx='', page='', unit='', tags=0, prio=99))
                    e['tags'] += 1
                    meilleur = prio < e['prio'] or (prio == e['prio'] and len(lab) > len(e['label_fr']))
                    if lab and meilleur:
                        e['label_fr'], e['page'], e['prio'] = lab, rel, prio
                    if mn is not None and (e['mn'] == '' or meilleur):
                        e['mn'], e['mx'] = mn, mx
                    if unit and (not e['unit'] or meilleur):
                        e['unit'] = unit
    return info

def live_snmp():
    """valeurs courantes (lecture seule) + repli sur le dump précédent"""
    vals = {}
    try:
        out = subprocess.run(['snmpbulkwalk', '-v2c', '-c', COMM, '-Cr25', '-t', '3', '-r', '1', '-On', HOST,
                              '1.3.6.1.4.1.9839'], capture_output=True, text=True, timeout=120).stdout
    except Exception as e:
        print('walk impossible:', e); out = ''
    if not out:
        p = BASE / 'snmp/full_walk.txt'
        out = p.read_text(errors='ignore') if p.exists() else ''
    for l in out.splitlines():
        m = re.match(r"^\.1\.3\.6\.1\.4\.1\.9839\.2\.1\.(\d)\.(\d+)\.\d+ = (?:INTEGER|Gauge32|Counter32|STRING): (-?\d+)", l)
        if m:
            vals[(int(m.group(1)), int(m.group(2)))] = int(m.group(3))
    return vals

def main():
    info = parse_pages()
    near = parse_script_tags()
    js_fr, js_de = parse_js_alias()
    doc = load_doc()
    live = live_snmp()
    tous = sorted(set(info) | set(live) | set(near))
    rows, hors, sans_lib, sans_val = [], 0, 0, 0
    for typ, idx in tous:
        e = info.get((typ, idx), dict(type=typ, index=idx, label_fr='', label_de='', mn='', mx='', page='', unit=''))
        # provenance du libellé : page (vérifié) > ligne de tableau > bloc script > doc vendeur
        lab, prov = e['label_fr'], ''
        if (typ, idx) in CORRECT:
            lab, prov, e['page'] = CORRECT[(typ, idx)], 'doc-2023', 'liste de points H + doc Modbus RTU 08/2023 (concordants)'
        elif (typ, idx) in FIX:
            lab, prov, e['page'] = FIX[(typ, idx)], 'ui-flag', 'pages h13/h12 (contrôle voisin de la ligne)'
        elif (typ, idx) in OVERRIDE:
            lab, prov, e['page'] = OVERRIDE[(typ, idx)][0], 'ui-page', OVERRIDE[(typ, idx)][1]
        elif lab:
            prov = 'ui-row'
        elif (typ, idx) in FLAGS:
            lab, prov, e['page'] = FLAGS[(typ, idx)], 'ui-flag', 'pages h13/h12 (commentaire + ligne conditionnelle)'
        elif (typ, idx) in js_fr:
            lab, prov, e['page'] = js_fr[(typ, idx)]['label'], 'ui-js', js_fr[(typ, idx)]['page']
        elif (typ, idx) in js_de:
            lab, prov, e['page'] = js_de[(typ, idx)]['label'], 'ui-js-de', js_de[(typ, idx)]['page']
        elif (typ, idx) in near and near[(typ, idx)]['label'] and not junk(near[(typ, idx)]['label']) \
                and not GARBAGE.search(near[(typ, idx)]['label']) and len(near[(typ, idx)]['label'].strip()) >= 5:
            lab, prov, e['page'] = near[(typ, idx)]['label'], 'ui-near', near[(typ, idx)]['page']
        elif (typ, idx) in DOC2023:
            lab, prov, e['page'] = DOC2023[(typ, idx)], 'doc-2023', 'doc Modbus RTU Anbindung 08/2023 (colonne WPM_H)'
        elif (typ, idx) in doc:
            lab, prov = doc[(typ, idx)] + ' (doc vendeur)', 'doc'
        if not lab and (typ, idx) in HYP:
            lab, prov, e['page'] = HYP[(typ, idx)], 'hypothese', 'déduction (voisinage + valeur)'
        lab_doc = doc.get((typ, idx), '')
        v = live.get((typ, idx))
        if lab:
            pass
        else:
            sans_lib += 1
        if v is None:
            sans_val += 1
        flag = ''
        if v == -858993460:
            flag = 'NON_INITIALISE'  # 0xCCCCCCCC : emplacement libre dans le pCO
            hors += 0
        elif v is not None and e['mn'] != '' and not (int(e['mn']) <= v <= int(e['mx'])):
            flag = 'HORS_BORNES'
            hors += 1
        rows.append(dict(type=typ, index=idx, label_fr=lab, label_doc_de=lab_doc, prov=prov, page=e['page'],
                         unite=e['unit'], min=e['mn'], max=e['mx'], valeur=v if v is not None else '', flag=flag))
    with open(OUT / 'registre-variables.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=['type', 'index', 'label_fr', 'label_doc_de', 'prov', 'page', 'unite',
                                          'min', 'max', 'valeur', 'flag'])
        w.writeheader(); w.writerows(rows)
    (OUT / 'registre-variables.json').write_text(json.dumps(rows, ensure_ascii=False, indent=1))
    par_type = collections.Counter(r['type'] for r in rows)
    nommes = collections.Counter(r['type'] for r in rows if r['label_fr'])
    provs = collections.Counter(r['prov'] for r in rows if r['prov'])
    vivants = collections.Counter(r['type'] for r in rows if r['valeur'] != '')
    actifs = [r for r in rows if isinstance(r['valeur'], int) and r['valeur'] not in (0, -858993460)]
    noninit = [r for r in rows if r['flag'] == 'NON_INITIALISE']
    diag = [
        f"index recensés : {len(rows)}  (par type {dict(sorted(par_type.items()))})",
        f"avec libellé FR : {dict(sorted(nommes.items()))}  — provenance {dict(provs)}",
        f"avec valeur live: {dict(sorted(vivants.items()))}",
        f"non nuls/actifs : {len(actifs)}   non initialisés (0xCCCCCCCC) : {len(noninit)}",
        f"sans libellé    : {sans_lib}   sans valeur : {sans_val}",
        f"valeurs hors bornes documentées : {hors}",
        "",
        "Valeurs hors bornes (association libellé à confirmer) :",
    ] + [f"  .{r['type']}[{r['index']}] = {r['valeur']} hors [{r['min']},{r['max']}] {r['label_fr'][:50]}"
         for r in rows if r['flag'] == 'HORS_BORNES']
    (OUT / 'rapport-controle.txt').write_text('\n'.join(diag))
    print('\n'.join(diag[:6]))

if __name__ == '__main__':
    main()
