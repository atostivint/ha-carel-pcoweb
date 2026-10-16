#!/usr/bin/env python3
"""Échantillonneur basse charge des variables du WPM 2006 plus (via NWPM / pCOWeb SNMP).

Un seul snmpbulkwalk toutes les 60 s (une requête, ~630 valeurs), écrit en mode
append dans docs/dictionnaire/serie.csv : t,table,index,valeur
Aucune écriture sur le régulateur — lecture seule.
"""
import csv, pathlib, re, subprocess, sys, time, datetime

HOST = '192.168.59.230'
COMM = 'public'
BASE = pathlib.Path('/root/workspace/Alexandre/Perso/chauffage-dimplex')
SERIE = BASE / 'docs/dictionnaire/serie.csv'
PERIODE = int(sys.argv[1]) if len(sys.argv) > 1 else 60

PAT = re.compile(r'^\.1\.3\.6\.1\.4\.1\.9839\.2\.1\.(\d)\.(\d+)\.\d+ = INTEGER: (-?\d+)$')

def releve():
    out = subprocess.run(
        ['snmpbulkwalk', '-v2c', '-c', COMM, '-Cr25', '-t', '3', '-r', '1', '-On',
         HOST, '1.3.6.1.4.1.9839'],
        capture_output=True, text=True, timeout=45).stdout
    rows = [(m.group(1), int(m.group(2)), int(m.group(3)))
            for m in (PAT.match(l) for l in out.splitlines()) if m]
    return rows

if not SERIE.exists():
    with open(SERIE, 'w', newline='') as f:
        csv.writer(f).writerow(['t', 'table', 'index', 'valeur'])

while True:
    t0 = time.time()
    try:
        rows = releve()
        ts = datetime.datetime.now().astimezone().isoformat(timespec='seconds')
        with open(SERIE, 'a', newline='') as f:
            w = csv.writer(f)
            for tab, idx, val in rows:
                w.writerow([ts, tab, idx, val])
        print(f"{ts} {len(rows)} valeurs en {time.time()-t0:.1f}s", flush=True)
    except Exception as e:
        print(f"erreur: {e}", flush=True)
    time.sleep(max(5, PERIODE - (time.time() - t0)))
