# Reverse engineering — variables du WPM 2006 plus (WPM_H_55) via NWPM / pCOWeb

Date : 15 octobre 2026 · Cible : 192.168.59.230 (carte Carel pCOWeb PCO100WB0 Rev.1, firmware A1.3.4 / B1.2.1)
Régulateur : Dimplex **WPM 2006 plus**, n° commande 452114.66.48, logiciel **WPM_H_55** (famille H = chauffage)
Statut : **lecture seule** — aucune écriture, aucun STOR/DELE sur la carte.

---

## 1. Résultat en une phrase

L'intégralité de l'espace de variables du régulateur est atteignable en SNMP : **621 emplacements**
(3 tables × 207), dont **140 sont actifs** (308 valeurs non nulles, les 168 autres étant marquées
libres par le pCO avec la valeur sentinelle `0xCCCCCCCC`). **274 emplacements portent un libellé**
(115 des 140 actifs) ; le reste correspond à des fonctions non installées (piscine, rafraîchissement,
2e/3e circuit) ou à des drapeaux internes sans libellé dans l'interface.

Trois sources indépendantes ont été croisées, et elles concordent sur l'essentiel :

| Source | Nature | Ce qu'elle apporte |
|---|---|---|
| Interface web Dimplex (plugin NWPM H12/A149 et H13/Hx) | 66 à 135 pages HTML + fichiers de langue FR/DE | libellés, unités, bornes min/max des réglages |
| Documentation vendeur (wiki Dimplex, tables « Logvariablen ») | 53 variables nommées (H-index) | noms officiels allemands, référence de contrôle |
| Dump SNMP de la carte | valeurs live | la vérité terrain qui valide le tout |

---

## 2. Comment les trois sources se rejoignent

1. Les pages de l'interface Dimplex référencent chaque donnée par une balise
   `<%var(0,TYPE,INDEX)%>` (lecture) ou `?script:var(0,TYPE,INDEX,MIN,MAX)` (écriture), avec
   `TYPE = 1` digital, `2` analogique (×10 pour les températures), `3` entier.
2. Ces mêmes triplets sont **exactement** l'arbre SNMP de la carte :
   `1.3.6.1.4.1.9839.2.1.<TYPE>.<INDEX>.0`, communauté `public`, lecture seule.
3. La documentation vendeur décrit les variables par leur « H-index », et l'on retrouve ce même
   index dans le triplet : `Außentemperatur` (H = 27) → `.2[27]`, `Verdichter 1` (64) → `.1[80]`/`.2[64]`,
   `Heizungspumpe M13` (68) → `.1[84]`/`.2[68]`.

**Validation.** Sur les 53 variables documentées, les valeurs live tombent dans les bornes attendues
et les libellés croisés concordent dans la très grande majorité des cas. Trois vérifications
indépendantes du même espace d'index :

* `.2[27]` = 176–181 → 17,6–18,1 °C, température extérieure cohérente avec la météo du jour ;
* `.2[68]` = 29 270 h = **le compteur de la pompe de chauffage M13** (c'est lui que Home Assistant
  affiche aujourd'hui sous l'étiquette « Heures pompe à chaleur », alors qu'il ne compte pas le
  compresseur) ;
* les index d'horloge `.3[27]=heure, .3[28]=minute, .3[29]=mois, .3[31]=jour, .3[32]=année`
  donnent 1 h, 2 min, 10, 16, 26 → le régulateur est daté du **16/10/2026 ~01 h**, soit environ
  **5 h d'avance** sur l'heure locale : son horloge interne est mal réglée (à corriger sur l'afficheur,
  cela décale les programmes horaires).

**Seule incohérence résiduelle assumée :** 8 associations libellé↔index où la ligne de tableau de
l'interface contient plusieurs balises (donc plusieurs valeurs), la reprise du libellé peut porter
sur la balise voisine. Elles sont marquées `HORS_BORNES` dans le registre.

---

## 3. Le contrôleur, de l'intérieur

* `1.3.6.1.4.1.9839` = racine SNMP Carel ; sous-arbre `9839.2.1.<table>.<index>.0`.
* Tables `.1` (digital, 0/1), `.2` (analogique, dixièmes pour les températures), `.3` (entier :
  horloge, réglages, compteurs d'énergie) — **207 emplacements chacune**.
* Sentinelle `-858993460` (= `0xCCCCCCCC`) = emplacement libre/non initialisé : 168 au total.
* Ports ouverts : 21 (FTP), 23 (telnet), 80 (HTTP), SNMP/UDP. **Port 502 (Modbus TCP) fermé.**
* Copie du système de fichiers de la carte obtenue en FTP **en lecture seule** (`LIST`/`RETR` uniquement,
  serveur FTP de 2006 qui ne comprend pas `MLSD`) : configuration, pages HTML, journaux, binaires.

## 4. Ce que l'on peut lire dès maintenant (extraits)

**Mesures**

| SNMP | Variable | Exemple live |
|---|---|---|
| `.2[27]` | Température extérieure | 17,6 °C |
| `.2[29]` / `.2[31]` | Température retour / départ | 21,2 / 20,8 °C |
| `.2[28]` | Consigne retour calculée (non écrivable) | 18,0 °C |
| `.2[30]` | Température eau chaude sanitaire | -49,4 °C = **sonde absente/non configurée** |
| `.2[36..39]` | Températures/ humidités ambiantes 1 et 2 | 0 (modules non installés) |
| `.2[13]` / `.2[14]` | Défauts / messages d'état | 0 = aucun |
| `.2[94]` | Blocage de la PAC | 0 = aucun |

**État des sorties**

| SNMP | Variable | Live |
|---|---|---|
| `.1[80]` | Compresseur 1 | 0 (arrêt) |
| `.1[84]` | Pompe de chauffage M13 | **1 (marche)** |
| `.1[82]` | Ventilateur / pompe primaire M11 | 0 |
| `.1[83]` | 2e générateur (chaudière fioul) | 0 |
| `.1[86..92]` | Mélangeurs M21 / M22 | `M21 fermé` = 1 |

**Compteurs**

| SNMP | Variable | Live |
|---|---|---|
| `.2[64]` | Heures compresseur 1 | 24 978 h |
| `.2[66]` | Heures ventilateur / pompe primaire M11 | 24 265 h |
| `.2[67]` | Heures 2e générateur (fioul) | 5 456 h |
| `.2[68]` | Heures pompe de chauffage M13 | 29 270 h |
| `.3[100..108]` | Compteurs d'énergie (chaleur, ECS, piscine) | 0 → **non utilisés** |

**Réglages écrivables** (exemples, bornes issues de l'interface) : `.3[65..72]` plages horaires du
circuit 1 (heures 0–23, minutes 0–59), `.3[13]` seuil bivalent, `.3[40..44]` configuration modem
(dont un code d'accès à 4 chiffres), `.3[80]` consigne d'abaissement, etc. Bornes min/max complètes
dans `registre-variables.csv` (colonnes `min`/`max`).

## 5. Fichiers livrés (`docs/dictionnaire/`)

| Fichier | Contenu |
|---|---|
| `registre-wpm.html` | vue autonome : 621 emplacements, valeurs live, recherche, regroupement par thème |
| `registre-variables.csv` / `.json` | le registre complet : type, index, libellé FR, nom vendeur DE, provenance du libellé, unité, bornes, valeur, drapeau |
| `rapport-controle.txt` | couverture, provenance des libellés, anomalies |
| `analyse-inconnues.txt` | les 25 emplacements actifs sans libellé + les variables nommées à zéro |
| `serie.csv` | échantillonnage SNMP toutes les 60 s (historique) |

Outils (`tools/`) : `map-variables.py` (cartographie complète), `build-dashboard.py` (vue HTML),
`sample-wpm.py` (échantillonnage), `fetch-pcoweb-fs.py` (copie lecture seule de la carte).

## 6. Découverte importante : le chemin vers la cartographie documentée complète

Le registre ci-dessus est reconstitué par recoupement. Il existe une source **entièrement documentée
et nommée** : la liste de points Modbus TCP du NWPM (~200 adresses : données de service, historiques,
réglages de chaque circuit). Elle n'est pas disponible aujourd'hui parce que **le port 502 est fermé
et que le firmware A1.3.4 de la carte ne contient pas la fonction Modbus TCP** :

* l'image de la carte (copie FTP) ne contient **aucun** binaire ni script Modbus ;
* l'image officielle **A1.4.9 / B1.2.4**, récupérée dans le paquet Dimplex `NWPM_356960_h12_H-Software_A149`,
  contient bien `tcpmodbus`, `modbustcp`, le module noyau `K21modbustcp` et le script de démarrage
  `S98modbustcp` ; son journal de version cite explicitement la gestion des paquets **Modbus TCP/IP** ;
* l'exigence réelle de la documentation Modbus est `WPM … **H_H50 et plus**` — le régulateur est en
  **H_55**, donc conforme. (La version « A1.5.0 » citée par la doc est l'état de livraison de la carte
  au moment de sa rédaction, pas un prérequis Modbus : elle concerne l'affichage de l'adresse IP et
  l'accès par nom d'hôte.)

Autrement dit : **une mise à jour du firmware de la carte vers A1.4.9/B1.2.4 activerait Modbus TCP**,
donc la lecture d'un registre nommé, borné et documenté — et au passage l'interface web Dimplex
complète. Les fichiers exacts réclamés en vain à l'installateur en 2023 (`FLASH_APPS_*` / `FLASH_SYS_*`)
sont précisément ceux que contient ce paquet.

Une mise à jour de firmware est une opération **irréversible en cas d'échec** (risque de carte
« briquée ») : elle n'est pas lancée sans décision explicite. Éléments de décision :

* bénéfice : Modbus TCP (registre documenté), interface web v12, accès par nom d'hôte, correctifs ;
* risque : coupure d'alimentation pendant l'écriture flash ;
* précaution : sauvegarde préalable de la configuration de la carte (`config.tar.gz` déjà copié),
  alimentation stable, intervention hors saison de chauffe.

## 7. Reste à faire / incertitudes

1. **25 emplacements actifs sans libellé — traités le 15/10/2026** : 16 ont reçu un libellé appuyé
   sur une preuve (UI vendeur 2021 GD0/H13, alias JS, drapeaux conditionnels + commentaires allemands,
   tables « Datenpunktliste » §5.5–§5.7) et 9 restent des **hypothèses marquées « ≈ »** :
   `.1[78]`, `.1[172]`, `.1[192]`, `.2[7]`, `.2[11]`, `.2[44]`, `.3[52..54]`. Détail et verdict sur
   l'analyse statique du firmware : `docs/analyse-firmware/ANALYSE-STATIQUE-FIRMWARE.md`.
   Reste : confirmer les 9 par corrélation comportementale (échantillonnage 60 s sur un cycle complet).
2. 8 associations libellé↔index à confirmer (marquées `HORS_BORNES`).
3. `prov` par ligne : `ui-row` (ligne de tableau vendeur), `ui-page` (page dédiée, vérifié),
   `ui-js`/`ui-js-de` (alias JavaScript), `ui-flag` (drapeau conditionnel + commentaire),
   `ui-near` (voisinage, à confirmer), `hypothese` (déduction, préfixée « ≈ »), `doc` (nom vendeur).
   Les libellés d'option ou d'en-tête captés au voisinage (`Oui`, `Non`, `Out`, `Fermé`, `Date`) sont
   désormais **rejetés** (`junk()`, `junk_row()`), ils masquaient 8 actives.
4. Compteurs d'énergie (.3[100..108]) à zéro : le module de mesure de chaleur n'est pas activé.

## Source 4 — document vendeur en ligne « Modbus RTU Anbindung » 08/2023 (apport du 15/10/2026)

Recherche Internet demandée par Alexandre. Le manuel officiel Glen Dimplex **08/2023** (64 p.) a été
téléchargé et ajouté aux sources : `docs/internet/lwpm410-registerlist.pdf`
(+ `.txt`, extraction `lwpm410-h-index-names.json`). Son intérêt : il publie une liste de points à
**trois colonnes `WPM_L / WPM_M` | `WPM_J` | `WPM_H`** — la colonne **WPM_H** est exactement
l'espace d'index de notre H_55 (indices 1…207, mêmes emplacements que l'arbre SNMP).

Résultat du recoupement (types pris en compte : `Coil` → `.1`, `Register` → `.2`/`.3`) :

- **Confirmation indépendante** de nos lectures live : `.2[27]` Außentemperatur (R1), `.2[28]`
  Rücklaufsoll, `.2[29]` Rücklauf (R2), `.2[30]` Warmwasser (R3), `.2[31]` Vorlauf (R9),
  `.2[64]` Verdichter 1, `.2[67]` 2.Wärmeerzeuger (E10), `.2[68]` Heizungspumpe (M13),
  `.1[80]/[81]` Verdichter 1/2, `.1[84]` Heizungspumpe (M13).
- **Les trois registres de codes sont identifiés et décodés** : `.2[13]` = Störmeldungen (défauts),
  `.2[14]` = Statusmeldungen (état), `.2[94]` = Wärmepumpe Sperre (blocages).
  Tables de décodage : `docs/dictionnaire/codes-wpm-h55.md`.
- **Corrections** (provenance `doc-2023`, deux sources concordantes) : `.2[13]`, `.2[14]`, `.2[94]`,
  `.2[19]` Grenztemperatur, `.2[20]` Mischer Hysterese, `.2[41]` Wärmequellenaustritt (R6).
- **Piège documentaire identifié** : les pages `j_*.html` du plugin **GD0 v16** (« PCO1GD0WD0 »)
  utilisent l'espace d'adresses **J/L** (colonne `WPM_J`/`WPM_L / WPM_M`), pas l'espace H.
  Exemple : « Raumtemperatur 1 » = **adresse 11 en J/L**, mais **index 36 en H** (ce que confirment
  la page `h_operatingdata.html` du plugin H13 *et* le document 08/2023). L'ancienne hypothèse
  « `.2[11]` = température ambiante » est donc retirée.
- Les 9 hypothèses « ≈ » ne sont **pas** résolues par cette source : ces emplacements ne figurent
  dans aucune des colonnes du document (donc non exposés officiellement en Modbus).

Firmware : voir `docs/internet/SOURCES-EN-LIGNE.md`. L'image A1.4.9/B1.2.4 est **déjà en local**
(`flash_apps_A149.bin` 1,1 Mo + `flash_sys_B124.bin` 2,9 Mo) ; aucun binaire pCOWeb n'est
téléchargeable publiquement (portail partenaire Carel). Aucune écriture sur le régulateur.
