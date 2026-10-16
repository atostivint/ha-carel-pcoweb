# Archive — Dimplex LA 11 AS / WPM 2006 plus / carte Carel pCOWeb (NWPM)

Branche d'archive du projet **chauffage-dimplex** (installation de Saint-Jouan-de-l'Isle).
`main` reste l'intégration Home Assistant ; cette branche porte les **résultats de
recherche, les binaires et les relevés**, pour qu'ils ne vivent pas uniquement sur un LXC.

*Dernière mise à jour : 16/10/2026.*

## Contenu

| Dossier | Ce qu'il contient |
|---|---|
| `rapport/` | `RECHERCHE-dimplex-LA11AS.md` (l'état des lieux complet, §1 à §8), `CLAUDE.md`, le courriel de demande en cours vers Glen Dimplex |
| `dictionnaire/` | Registre des 621 emplacements pCO (`registre-variables.csv|json`), `officiel-h50-h63.csv` (table de symboles officielle), codes défaut/état/blocage, `registre-wpm.html` (vue autonome), inventaire SNMP, série de mesures |
| `analyse-firmware/` | Analyse statique des images pCOWeb : ce qui nomme les variables et ce qui ne le fait pas |
| `sources-en-ligne/` | `SOURCES-EN-LIGNE.md` (ce qui existe en ligne et ce qui n'existe pas), liste de points Modbus RTU 08/2023 (colonnes `WPM_L/M`, `WPM_J`, **`WPM_H`**) |
| `manuels-vendeur/` | Manuels constructeur (LA 11–16 AS, WPM 2006/2007, montage/mise en service) + textes extraits |
| `plugins-vendeur/` | Paquets plugin Dimplex récupérés sur leur wiki public (H12 A1.4.9, H13 Hx, GD0 v16, 2.6.0, outil d'analyse) — **dont les images firmware A1.4.9 / B1.2.4** |
| `firmware/` | `flash_apps_A149.bin`, `flash_sys_B124.bin`, journaux de version, PICS BACnet |
| `knx-2cf/` | Fichier de points KNX officiel **H50–H63** (`H50_63.2cf` + `.2ct`) |
| `flash-dump-20261016/` | Sauvegarde lecture seule du flash de la carte : 4 partitions `mtd0..mtd3` + `manifest.json` + `README.md` (méthode et vérification) |
| `carte-systeme-fs/` | Copie lecture seule du système de fichiers de la carte (FTP) |
| `outils/` | Scripts du projet (`tools/`), binaires de la carte récupérés (`pcoweb-bin/`), relevés SNMP |
| `communaute/` | Configurations et tableaux de bord Dimplex trouvés dans la communauté |

Ce qui n'est **pas** dans cette archive et pourquoi : `EXCLUSIONS.md`.

## L'installation en trois lignes

| Élément | Version vérifiée |
|---|---|
| Pompe à chaleur | Dimplex **LA 11 AS**, article 339950 (R404A, 2,5 kg) |
| Régulateur | **WPM 2006 plus** (452114.66.48) — logiciel **WPM_H_55**, Boot 0403, Bios 0410 |
| Module réseau | **NWPM** art. 356960 = carte Carel **pCOWeb `PCO100WB0 Rev.1`** — firmware **A1.3.4 / B1.2.1**, aucun plugin |

## Résultats marquants (tous vérifiés, sources dans l'arborescence)

1. **Le firmware n'est publié nulle part.** Le wiki Dimplex ne stocke aucun binaire
   (liste complète des 72 pièces jointes vérifiée par API) ; Carel ne le diffuse qu'en
   fichiers `.car` via `ksa.carel.com` (portail partenaire). Les « sites de firmware »
   remontés par les moteurs sont du spam.
2. **La table de symboles existe** : le fichier de points KNX H50–H63 donne
   104 variables officielles (mnémotechnique + index + type + bornes), et corrige
   plusieurs libellés de la table entière du régulateur (surtout dans la table
   « integer »).
3. **Le flash de la carte a été sauvegardé** en lecture seule le 16/10/2026 :
   `mtd0` 8 388 608 o, `mtd1` 3 276 800 o, `mtd2` 131 072 o, `mtd3` 4 980 736 o.
   Vérification : `mtd1` est bit pour bit la tête de `mtd0` ; les deux partitions
   vivantes ne diffèrent entre deux tirages que dans la zone de journal (~6 ko).
4. **Format d'image constructeur décodé** : en-tête `DVE ` de 20 octets,
   `type` 0 = système / 1 = applicatif, et **somme de contrôle = `~crc32(payload)`**,
   formule vérifiée sur les deux fichiers officiels. Sert à valider un fichier de mise à
   jour reçu avant de le flasher.
5. **Le logiciel du régulateur, lui, reste hors d'atteinte** : il vit dans le pCO ;
   la carte ne sait que *pousser* une application (`pcoload`), jamais la relire, et
   Carel ne relit pas une application depuis un contrôleur. Voie réelle : Dimplex
   (commande de service « Software-Update ») ou l'installateur.

## Réserves

- Les fichiers de `plugins-vendeur/`, `firmware/`, `manuels-vendeur/` et
  `knx-2cf/` sont la **propriété de Glen Dimplex / Carel** et diffusés par eux à leurs
  clients : usage interne à l'installation, **ne pas redistribuer**.
- `carte-systeme-fs/` et `flash-dump-20261016/` contiennent la configuration de la carte,
  dont les identifiants **d'usine** Carel (voir `EXCLUSIONS.md`) : ce dépôt doit rester
  **privé**. Si un jour il devenait public, ces dossiers devraient être retirés *et*
  l'historique réécrit — l'image du flash contient les mêmes valeurs en binaire.
- Aucune écriture n'a été faite sur la carte ni sur le régulateur pour produire cette
  archive : uniquement des lectures (SNMP, HTTP, FTP, telnet lecture seule).
