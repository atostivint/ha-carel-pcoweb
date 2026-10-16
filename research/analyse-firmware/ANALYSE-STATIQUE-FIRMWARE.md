# Analyse statique — variables actives sans libellé (WPM H_55 / NWPM)

Date : 2026-10-15 · Lecture seule (aucune écriture sur le régulateur, LIST + RETR sur la carte).
Objet : « trouver un autre moyen de deviner les variables actives sans libellé — analyse
statique du firmware actuel ».

## 1. Résultat

| Mesure | Avant | Après |
|---|---|---|
| Emplacements pCO (3 × 207) | 621 | 621 |
| Actives (≠ 0 et ≠ `0xCCCCCCCC`) | 140 | 140 |
| Actives avec libellé **établi** | 115 | **131** |
| Actives sans libellé | **25** | **0** |
| dont hypothèses marquées « ≈ » | 0 | 9 |
| Emplacements libres (`0xCCCCCCCC`) | 168 | 168 |
| Libellés renseignés au total | ~274 | 317 |

16 des 25 actives sans libellé ont reçu un libellé **appuyé sur une preuve** ; 9 restent des
**hypothèses** explicitement préfixées « ≈ » (voisinage + valeur), jamais présentées comme des noms.

## 2. Méthodes statiques utilisées (aucune écriture, aucune supposition non marquée)

1. **UI vendeur 2021 (GDTS) — jamais exploitée auparavant.** Les paquets `install-plug-PCO1GD0WD0_NWPM_356960_v16`
   (priorité 1, 2021) et `Install-plug-NWPM_h13_Hx-Software` (2021) ont été extraits intégralement
   (`docs/plugins/x/nwpm_gd0_v16/`, `docs/plugins/x/nwpm_h13_full/`) : ces pages ne sont pas de simples
   tables mais du **JavaScript** (alias `var A17 = <%var(0,2,17)%>` + `document.write`), que le
   parsing direct `<%var%>` ratait.
2. **Résolution des alias JS** (`parse_js_alias()` dans `tools/map-variables.py`) : alias → (type, index)
   → libellé par clé de langue (`lang/fr_language.js`) ou commentaire allemand de la ligne.
3. **Drapeaux conditionnels + commentaires allemands** : une ligne affichée seulement si la variable
   vaut 1 (`if (Val == 1) …`) est un **drapeau de présence/option** ; le commentaire juste avant
   (`<!-- Abtauendefühler -->`) nomme la ligne. → 10 libellés « ui-flag » (dont 9 actives).
4. **Tables « Datenpunktliste » du wiki constructeur** (§5.5 Displayanzeigen/Status/Sperren/Störmeldungen/
   Sensorik, §5.6 Eingänge, §5.7 Ausgänge, §5.8 Zeitabgleich) : plus de 80 noms officiels côté H
   (entrées 56/57/58/63, sorties 80…99 → `Verdichter 1`, `2.Wärmeerzeuger (E10)`, `Heizungspumpe (M13)`,
   `Mischer (M21) Auf/ZU`, …).
5. **Nettoyage anti-faux-libellés** : les libellés qui n'étaient que des textes d'option ou d'en-tête
   captés au voisinage (`Oui`, `Non`, `Out`, `Fermé`, `Date`, `ferndiagnose@gdts.one`) sont désormais
   **rejetés** (`junk()`, `junk_row()`, `GARBAGE` aussi appliqué à la provenance « voisinage » et à la
   table doc). Ils masquaient de vraies inconnues : 8 actives étaient « nommées » à tort.

## 3. Les 9 hypothèses (marquées « ≈ », à confirmer)

| Variable | Valeur | Hypothèse | Base |
|---|---|---|---|
| `.1[78]` | 1 | Option interne active | entre `Programme individuel` et `RTM Econ`, jamais affichée |
| `.1[172]` | 1 | Option interne active (zone matériel) | voisine de `pCOe` / `pCOLarge` |
| `.1[192]` | 1 | Option interne active (zone entrées) | entre deux entrées `In`/`Out` |
| `.2[7]` | 18,1 °C | Emplacement de température générique n°7 | déclaré `A7` sans commentaire ; `A6`/`A8` = fluide frigorigène |
| `.2[11]` | −19,0 °C | Température ambiante (sonde R13/RT/RTH non installée) | ligne `Raumtemperatur` à source sélectionnable (`anz_…_rt_R13`) |
| `.2[44]` | −49,6 °C | Sonde non raccordée | même sentinelle que `.2[30]` (ECS) et `.2[41]` (fin de dégivrage) |
| `.3[52]` | 1 | Réglage interne | voisin de `Température de consigne` |
| `.3[53]` | 10 | Réglage interne | voisin de `Température de consigne` |
| `.3[54]` | 5 | Réglage interne | voisin de `Température max.` |

## 4. Analyse statique du firmware : ce qui a été testé et le verdict

| Artefact | Taille | Ce qui y a été cherché | Résultat |
|---|---|---|---|
| `flash_apps_A149.bin` (image applicative du pCOWeb, paquet H12/A149) | 1,2 Mo | noms de variables vendeur (`Verdichter`, `Außentemperatur`, `Leistungsstufe`, `Warmwasser`, `Sperre`, `Abtau`…) | **12 903 chaînes, 0 nom de variable** |
| `cbg.dat` (table du passerelle BMS) | 159 Ko | noms de variables | **621 enregistrements de 256 octets**, blocs `Analog 1…207`, `Integer 1…207`, `Digital 1…207`, noms **génériques** (`Analog Variable 1`, …) |
| `pcotagfilt`, `cbgtagfilt` | — | table de noms | mécanique de tags uniquement (libc + chaînes techniques) |
| `pics.txt` (PICS 215.2, BACnet) | 23 Ko | convention de nommage | `Object_Name` = nom générique du `cbg.dat` |
| `pCO_Application` (carte) | lien | programme WPM | **symlink vers `/initrd/tmp` (vide)** |

**Verdict.** La carte Carel pCOWeb/NWPM ne contient **que le passerelle** (web + SNMP + BMS). Le
**programme du régulateur WPM et sa table de symboles sont dans le pCO lui-même**, pas sur la carte ;
la table de noms que nous cherchons appartient au **projet EasyTools de l'installateur**. Deux
corroborations : `cbg.dat` réplique *exactement* notre espace (207 par type, même ordre d'index que
l'index SNMP `.2/.3/.1`) mais avec des noms génériques, et l'image applicative A1.4.9 ne contient
aucun nom de variable. **Aucune analyse statique des fichiers de la carte ne peut donc nommer les
9 dernières variables** : l'information n'y est pas.

## 5. Ce qui reste possible pour les 9

1. **Corrélation comportementale (recommandé, lecture seule, aucun risque)** — les enregistrer à
   60 s pendant 24 h (`tools/sample-wpm.py` → `docs/dictionnaire/serie.csv`) et croiser avec des
   grandeurs connues : compresseur `.1[80]`, pompe `.1[84]`, température extérieure `.2[27]`,
   état de dégivrage, mode ECS. Un drapeau qui suit le compresseur = demande de chauffe ; un drapeau
   qui bascule à heure fixe = programme horaire. C'est de l'observation, pas du nommage.
2. **BACnet/IP (UDP 47808)** — la carte expose ses 621 objets en BACnet : seconde voie de lecture
   utile pour Home Assistant, mais les noms y sont les mêmes noms génériques.
3. **Table de symboles du pCO** — par l'installateur (projet EasyTools) ou un rapatriement de
   l'application depuis le régulateur. À demander : mikael.camerel@gdts.one, ou Quentin (BST).
   C'est la seule source qui donne les noms exacts des réglages internes.

## 6. Traçabilité

- Code : `tools/map-variables.py` (FIX / FLAGS / HYP / `junk()` / `junk_row()` / `parse_js_alias()`).
- Sorties : `docs/dictionnaire/registre-variables.csv|.json`, `rapport-controle.txt`, `registre-wpm.html`,
  `docs/analyse-firmware/doc-h-index-names.json`.
- UI extraites : `docs/plugins/x/nwpm_gd0_v16/`, `docs/plugins/x/nwpm_h13_full/`.
- Firmware : `docs/plugins/x/nwpm_h12_a149/software_release_A149_B124/{flash_apps_A149.bin,pics.txt}`,
  `nwpm-fs/usr/local/root/flash/etc/sysconfig/cbg.dat`.
