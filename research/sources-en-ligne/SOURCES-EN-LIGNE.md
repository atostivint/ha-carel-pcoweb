# Firmware et documentation Dimplex / Carel — ce qui existe en ligne (recherche du 15/10/2026)

Question de départ : « est-ce qu'on peut rechercher le firmware de mon installation sur Internet ? »

## Réponse courte

1. **Le firmware de la carte pCOWeb n'est pas publié publiquement.** Carel ne le diffuse que
   via son portail partenaire (compte revendeur/installateur, zone « KSA / downloads »).
   Aucun miroir public, aucun dépôt communautaire n'a été trouvé.
2. **Ce n'est pas bloquant : l'image est déjà en local.** Le paquet plugin Dimplex
   `NWPM_356960_h12_H-Software_A149` contient l'image officielle **A1.4.9 / B1.2.4** :
   - `docs/plugins/x/nwpm_h12_a149/software_release_A149_B124/flash_apps_A149.bin` (~1,2 Mo)
   - `docs/plugins/x/nwpm_h12_a149/software_release_A149_B124/flash_sys_B124.bin` (~2,9 Mo)
   - `Changelog_EN_A146_A149.pdf` (A1.4.6/B1.2.1 → A1.4.9/B1.2.4)
   - `pCOWeb PICS 215.2.pdf`
   La carte de l'installation tourne aujourd'hui en **A1.3.4 / B1.2.1**.
   C'étaient exactement les fichiers réclamés par courriel à l'installateur en 2023.
3. La recherche a rapporté **mieux que le firmware** : la **liste de points officielle
   Glen Dimplex 08/2023** avec la **colonne « WPM_H »** — c'est-à-dire l'espace d'index de
   *notre* régulateur (H_55). Elle a permis de nommer et de corriger des emplacements
   restés incertains (voir `docs/dictionnaire/codes-wpm-h55.md`).

## Sources utiles trouvées en ligne

| Source | URL | Contenu | Usage |
|---|---|---|---|
| Glen Dimplex — *Modbus RTU Anbindung, Projektierungs- und Installationshandbuch*, version 08/2023 (64 p.) | `https://devicelib.my-gekko.com/download_docu.php?id_pk=92&ext=pdf&fname=Dimplex+LWPM410+heat+pump+Registerlist` | Liste de points complète à 3 colonnes : `WPM_L / WPM_M`, `WPM_J`, **`WPM_H`** ; §6.5.1 Statusmeldungen, §6.5.2 Sperren, §6.5.3 Störmeldungen, §6.5.4 Sensorik, §6.6 Eingänge, §6.7 Ausgänge | **Copie locale** : `docs/internet/lwpm410-registerlist.pdf` + `.txt` |
| Dimplex — dépôt officiel des manuels (version la plus récente du même document) | `https://www.dimplex.de/downloads` | Toutes les versions des notices, catégorie « Handbuch » | Vérifier une version plus récente ou une version FR |
| Dimplex Wiki — *Modbus RTU Anbindung* (LWPM 410) | `https://dimplex.atlassian.net/wiki/spaces/DW/pages/2862481429` | Conditions : WPM 2006/2007/EconPlus **à partir du softwarestand H_H50** (nous : H_55 ✓) | Contexte, prérequis officiels |
| Dimplex Wiki — *NWPM Modbus TCP* | `https://dimplex.atlassian.net/wiki/spaces/DW/pages/2873393288` | Modbus TCP servi par la carte NWPM/pCOWeb, même prérequis H_H50+ | Voie d'accès directe sans la carte LWPM 410 |
| Dimplex Wiki — *NWPM* (page des plugins) | `https://dimplex.atlassian.net/wiki/spaces/DW/pages/2862383109` | Téléchargement des plugins (déjà récupérés : H12 A149, H13 2021, GD0 v16) | Source des binaires déjà en local |
| Dimplex Wiki — *Modbus TCP Anbindung* (guide officiel, cité par la communauté) | `https://dimplex.atlassian.net/wiki/spaces/DW/pages/3021504513` | Guide de configuration Modbus TCP + registres | À récupérer pour la partie écriture/lecture Modbus TCP |
| Home Assistant Community — *Dimplex HeatPump LS 8 AS + NWPM Integration using MODBUS TCP* (2024) | `https://community.home-assistant.io/t/dimplex-heatpump-ls-8-as-nwpm-integration-using-modbus-tcp/722188` | Même configuration (WPM 2006 Plus + NWPM) : activation de Modbus TCP **dans le pCOWeb** (preferences → network → firmware → onglet ModBus TCP, port 502, « 1.5.x Map mode »), exemple `modbus.yaml`, adresses 5002/5007/5022/5088, adresses 30/40 en `scale .1` | Modèle d'intégration HA + confirmation de la voie Modbus TCP |
| Dimplex Wiki — *KNX Anbindung* | `https://dimplex.atlassian.net/wiki/spaces/DW/pages/2862579724` | Extension KNX WPM + fichier **2cf-Datenpunktdatei** (base ETS nommée selon le softwarestand) | Noms officiels des points (ETS), piste de nomenclature |
| Home Assistant Community — *alternative Modbus integration via MQTT* | Fil cité dans le même forum HA (« an alternative Modbus integration via MQTT … for a Dimplex-based heat pump »), URL non vérifiée | Intégration communautaire Dimplex via MQTT | Alternative à creuser si Modbus TCP reste fermé |
| myGEKKO DeviceLib / DeviceDB | `https://devicelib.my-gekko.com/database.php` · `https://devicedb.my-gekko.com/` | Bibliothèque de plugins d'appareils (héberge le PDF 08/2023) | Veille documentaire |

## Ce qui n'est PAS disponible en ligne (vérifié par recherche)

- **Binaires de firmware Carel pCOWeb** (`FLASH_APPS_*.BIN`, `FLASH_SYS_*.BIN`) : diffusion
  restreinte au portail partenaire Carel. Aucun téléchargement public.
- **Application pCO / projet EasyTools du régulateur** (WPM_H_55) : c'est un projet
  installateur (outil Carel EasyTools / 1tool), non publié. Seul l'installateur ou
  Glen Dimplex peut le fournir — c'était l'objet du courriel à `mikael.camerel@gdts.one`.
- **Table de symboles complète du programme régulateur** : elle vit dans le pCO lui-même
  (voir `docs/analyse-firmware/ANALYSE-STATIQUE-FIRMWARE.md`) ; la carte NWPM ne contient
  que la passerelle web/SNMP/BMS.

## Conséquence pratique

- **Modbus TCP (port 502) est fermé** sur la carte en A1.3.4 : les binaires `tcpmodbus`,
  `modbustcp`, `K21modbustcp`, `S98modbustcp` sont présents dans l'image **A1.4.9/B1.2.4**
  mais **pas** dans le système de fichiers actuel.
- Deux chemins possibles pour une intégration fine :
  1. **SNMP (actif, lecture seule, aucun risque)** — `1.3.6.1.4.1.9839.2.1.<TYPE>.<INDEX>.0`,
     déjà cartographié (621 emplacements, 140 actifs, 0 sans libellé).
  2. **Modbus TCP après mise à jour firmware** vers A1.4.9/B1.2.4 puis activation dans le
     pCOWeb. **Écriture sur le régulateur = risque de brique ; non lancé, décision à prendre.**
- Le champ `1.5.x Map mode` cité par la communauté correspond à un mode de mappage de la
  carte plus récent que le nôtre : à confirmer après mise à jour.

## Pistes non encore explorées

- Version la plus récente (et version FR) du manuel Modbus RTU sur `dimplex.de/downloads`.
- Fichier **2cf-Datenpunktdatei** (ETS/KNX) du softwarestand H — nomenclature officielle.
- Portail Carel (compte partenaire) pour `FLASH_APPS_*` plus récents que A1.4.9.
- Forums HVAC germanophones (photovoltaikforum, iobroker) : listes de points communautaires.
