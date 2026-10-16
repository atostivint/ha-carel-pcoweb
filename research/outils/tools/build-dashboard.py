#!/usr/bin/env python3
"""Génère une vue HTML autonome du registre de variables du WPM 2006 plus (H_55),
à partir de docs/dictionnaire/registre-variables.csv + une lecture SNMP live.

Sorties :
  docs/dictionnaire/registre-wpm.html     — page autonome (recherche + groupes thématiques)
  docs/dictionnaire/analyse-inconnues.txt — emplacements actifs sans libellé + nommés à zéro
"""
import csv, json, pathlib, re, subprocess

BASE = pathlib.Path('/root/workspace/Alexandre/Perso/chauffage-dimplex')
OUT = BASE / 'docs/dictionnaire'
HOST = '192.168.59.230'
LIBRE = -858993460  # 0xCCCCCCCC : emplacement non initialisé dans le pCO


def live():
    try:
        o = subprocess.run(['snmpbulkwalk', '-v2c', '-c', 'public', '-Cr25', '-t', '3', '-r', '1', '-On', HOST,
                            '1.3.6.1.4.1.9839'], capture_output=True, text=True, timeout=180).stdout
    except Exception:
        o = ''
    d = {}
    for l in o.splitlines():
        m = re.match(r"^\.1\.3\.6\.1\.4\.1\.9839\.2\.1\.(\d)\.(\d+)\.\d+ = \w+: (-?\d+)", l)
        if m:
            d[f"{m.group(1)}.{m.group(2)}"] = int(m.group(3))
    return d


def nom(r):
    return r['label_fr'] or r['label_doc_de']


def est_temps(lab, u):
    return 'tempér' in lab.lower() or '°C' in u or 'deg' in u


def est_heure(lab, u):
    l = lab.lower()
    return u.strip() == 'h' or 'temps de fonctionnement' in l or 'heure' in l or 'compteur' in l


def fmt(r, v):
    """rendu lisible d'une valeur (type 2 = dixièmes pour les températures)"""
    t, lab, u = int(r['type']), nom(r), r['unite']
    if v is None or v == LIBRE:
        return ''
    if t == 2:
        if est_temps(lab, u):
            return f"{v/10:.1f} °C"
        if est_heure(lab, u):
            return f"{v} h"
        if '%' in u:
            return f"{v/10:.1f} %"
        return str(v)
    if t == 1:
        return {0: '0 — arrêt / ouvert', 1: '1 — marche / fermé'}.get(v, str(v))
    return f"{v}{(' ' + u) if u else ''}"


SORTIES = ('pompe', 'compresseur', 'circuit', 'mélange', 'mischer', 'thermoplongeur', 'v4v', 'générateur',
           'ventilateur', 'relève', 'électrique')


def groupe(r):
    t, lab, v = r['type'], nom(r), r['valeur']
    if v == '' or v == str(LIBRE):
        return 'Emplacements libres (0xCCCCCCCC)'
    actif = v != '0'
    if not lab:
        return 'Actifs sans libellé connu' if actif else 'Sans libellé et à zéro (non utilisés)'
    if t == '2' and actif and est_temps(lab, r['unite']):
        return 'Mesures et températures'
    if t == '2' and actif and est_heure(lab, r['unite']):
        return 'Compteurs et historique'
    if t == '2' and actif:
        return 'Autres valeurs analogiques nommées'
    if t == '1' and actif and any(k in lab.lower() for k in SORTIES):
        return 'Sorties et états internes'
    if t == '1' and actif:
        return 'Entrées et sécurités'
    if t == '3' and actif:
        return 'Réglages (écrivables)'
    return 'Fonctions non installées ou non utilisées (à zéro)'


def main():
    rows = list(csv.DictReader(open(OUT / 'registre-variables.csv', encoding='utf-8')))
    vals = live()
    for r in rows:
        k = f"{r['type']}.{r['index']}"
        if k in vals:
            r['valeur'] = vals[k]
        try:
            r['valeur'] = str(int(r['valeur']))
        except (TypeError, ValueError):
            r['valeur'] = ''
        r['affichage'] = fmt(r, int(r['valeur']) if r['valeur'] != '' else None)
        r['groupe'] = groupe(r)

    libres = [r for r in rows if r['valeur'] == str(LIBRE)]
    actifs = [r for r in rows if r['valeur'] not in ('', '0', str(LIBRE))]
    nommes_actifs = [r for r in actifs if nom(r)]
    inconnus = [r for r in actifs if not nom(r)]
    nommes_zero = [r for r in rows if nom(r) and r['valeur'] == '0']
    (OUT / 'analyse-inconnues.txt').write_text(
        f"{len(rows)} emplacements recensés\n"
        f"  actifs (valeur ≠ 0) : {len(actifs)}  dont nommés {len(nommes_actifs)} / sans libellé {len(inconnus)}\n"
        f"  libres (0xCCCCCCCC) : {len(libres)}\n"
        f"  nommés mais à zéro  : {len(nommes_zero)}  (fonctions non installées / hors saison)\n\n"
        "Actifs sans libellé connu (à identifier par corrélation sur un cycle de fonctionnement) :\n"
        + '\n'.join(f"  .{r['type']}[{r['index']}] = {r['valeur']:>6}   {r['affichage']:<14} source UI : {r['page'] or '—'}"
                    for r in sorted(inconnus, key=lambda x: (int(x['type']), int(x['index']))))
        + "\n\nNommés mais à zéro :\n"
        + '\n'.join(f"  .{r['type']}[{r['index']}]  {nom(r)[:64]}"
                    for r in sorted(nommes_zero, key=lambda x: (int(x['type']), int(x['index'])))))

    data = [dict(t=r['type'], i=r['index'], l=nom(r), ld=r['label_doc_de'], v=r['valeur'], a=r['affichage'],
                 u=r['unite'], mn=r['min'], mx=r['max'], p=r['page'], fl=r['flag'], pv=r['prov'], g=r['groupe'])
            for r in rows]
    page = (HTML.replace('__DATA__', json.dumps(data, ensure_ascii=False))
                .replace('__GROUPES__', json.dumps(GROUPES, ensure_ascii=False))
                .replace('__STATS__', f"{len(rows)} emplacements · {len(actifs)} actifs · "
                                      f"{len(nommes_actifs)} actifs nommés · {len(inconnus)} actifs sans libellé · "
                                      f"{len(libres)} emplacements libres"))
    (OUT / 'registre-wpm.html').write_text(page)
    print(f"HTML écrit ({len(page)} octets) — {len(actifs)} actifs, {len(inconnus)} inconnus, {len(libres)} libres")


GROUPES = [
    'Mesures et températures',
    'Compteurs et historique',
    'Autres valeurs analogiques nommées',
    'Sorties et états internes',
    'Entrées et sécurités',
    'Réglages (écrivables)',
    'Actifs sans libellé connu',
    'Sans libellé et à zéro (non utilisés)',
    'Fonctions non installées ou non utilisées (à zéro)',
    'Emplacements libres (0xCCCCCCCC)',
]

HTML = """<!DOCTYPE html>
<html lang=fr><head><meta charset=utf-8><title>WPM 2006 plus — registre des variables</title>
<style>
 body{color:var(--foreground,#e8e8e8);font-family:var(--app-font,ui-sans-serif,system-ui,sans-serif);font-size:13px;line-height:1.45;margin:0}
 h1{font-size:16px;margin:0 0 4px}
 h2{font-size:12px;margin:20px 0 6px;color:var(--muted-foreground,#9aa0a6);text-transform:uppercase;letter-spacing:.06em}
 .stats{color:var(--muted-foreground,#9aa0a6);margin-bottom:10px}
 input{background:transparent;border:1px solid var(--border,#3a3a3a);color:inherit;padding:5px 8px;border-radius:6px;width:280px;margin-bottom:8px}
 table{border-collapse:collapse;width:100%}
 th,td{text-align:left;padding:3px 8px;border-bottom:1px solid var(--border,#2a2a2a);vertical-align:top}
 th{color:var(--muted-foreground,#9aa0a6);font-weight:500;font-size:11px;text-transform:uppercase}
 td.o{font-family:ui-monospace,monospace;color:var(--muted-foreground,#9aa0a6);white-space:nowrap}
 td.v{font-family:ui-monospace,monospace;font-variant-numeric:tabular-nums;white-space:nowrap}
 tr.on td.v{color:var(--accent,#4ade80)}
 tr.off td.v{opacity:.5}
 .badge{display:inline-block;font-size:10px;border:1px solid var(--border,#3a3a3a);border-radius:4px;padding:0 4px;margin-left:6px;color:var(--muted-foreground,#9aa0a6)}
 aside{color:var(--muted-foreground,#9aa0a6);font-size:12px;margin-top:16px;border-top:1px solid var(--border,#2a2a2a);padding-top:8px}
</style></head><body>
<h1>WPM 2006 plus (WPM_H_55) — registre des variables exposées par le NWPM / pCOWeb</h1>
<div class=stats>__STATS__</div>
<input id=q placeholder="filtrer : libellé, .2[27], valeur, groupe…">
<div id=out></div>
<aside>Lecture SNMP directe du contrôleur (192.168.59.230, communauté <code>public</code>, lecture seule).
Type 2 = valeur brute en dixièmes pour les températures. La colonne « doc » affiche le nom officiel du
constructeur quand il diffère du libellé de l'interface ; « à confirmer » signale un libellé repris d'un
contexte de page voisin.</aside>
<script>
const D=__DATA__, G=__GROUPES__;
const out=document.getElementById("q");
function row(r){const off=(r.v==="0"||r.v==="")?"off":"on";
 const extra=(r.ld&&r.ld!==r.l?` <span class=badge>doc : ${r.ld}</span>`:"")+(r.pv==="ui-near"?` <span class=badge>à confirmer</span>`:"")+(r.fl&&r.fl!=="NON_INITIALISE"?` <span class=badge>${r.fl}</span>`:"");
 return `<tr class=${off}><td class=o>.${r.t}[${r.i}]</td><td>${r.l||"<i>sans libellé</i>"}${extra}</td>
 <td class=v>${r.v==="0"?r.v:(r.v||"")}</td><td class=v>${r.a||""}</td><td class=o>${r.u||""}</td>
 <td class=o>${r.mn!==""?r.mn+" … "+r.mx:""}</td><td class=o>${r.p||""}</td></tr>`;}
// innerHTML : contenu intégralement local (libellés du plugin vendeur + entiers SNMP), aucune entrée tierce
function draw(f=""){
 const ft=f.trim().toLowerCase(); let html="", n=0;
 G.forEach(t=>{
  let rs=D.filter(r=>r.g===t);
  if(ft) rs=rs.filter(r=>((r.l||"")+" ."+r.t+"["+r.i+"] "+(r.a||"")+" "+r.g).toLowerCase().includes(ft));
  if(!rs.length) return; n+=rs.length;
  html+=`<h2>${t} <span class=badge>${rs.length}</span></h2><table><tr><th>SNMP</th><th>Libellé</th><th>Brut</th><th>Interprété</th><th>Unité</th><th>Bornes</th><th>Source UI</th></tr>`+rs.map(row).join("")+`</table>`;
 });
 document.getElementById("out").innerHTML=html||"<p>Aucun résultat.</p>";
 document.querySelector(".stats").textContent=document.querySelector(".stats").textContent.replace(/ · \\d+ affichés.*$/,"")+(ft?` · ${n} affichés`:"");
}
draw();
out.addEventListener("input",e=>draw(e.target.value));
</script></body></html>
"""

if __name__ == '__main__':
    main()
