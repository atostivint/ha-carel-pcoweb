# Recherche — Pompe à chaleur Dimplex (installation St-Jouan-de-l'Isle)

*Dossier constitué le 15/10/2026. Sources : Gmail (Février 2023 → Octobre 2026), PDF techniques joints aux échanges,
wiki constructeur Dimplex, Home Assistant (intégration `carel_pcoweb`), journaux de registres locaux.*

---

## 1. Identification de l'installation (vérifié)

| Élément | Valeur | Source |
|---|---|---|
| Type | **Dimplex LA 11 AS** — pompe à chaleur air/eau extérieure | Plan frigorifique Glen Dimplex pour l'installation, 27/11/2022 |
| N° d'article | **339950** | idem |
| Générateur de chaleur n°2 | **chaudière fioul** (relève / bivalent) | plans installateur + registres « 2.Wärmeerzeuger (E10) » |
| Régulation | **WPM 2006 Plus** (Wärmepumpenmanager) | mails Glen Dimplex (Mikael Camerel), manuels joint |
| Carte réseau ajoutée | **NWPM** = **Carel pCOWeb** (`PCO100WB0`, Rev. 1) — achat eBay, nov. 2023 | mails eBay + facture Rep-Tronic |
| Adresse | 192.168.59.230 (avant : .231) | travaux HA 09-10/2026 |
| Site | 8 Ty Ariane, 22350 Saint-Jouan-de-l'Isle | factures fioul / actes |

**Réserve à lever** : l'un des mails porte pour objet « LA16ASR », alors que les documents usine
(plan frigorifique + données thermodynamiques) disent **LA 11AS**. Les manuels trouvés couvrent la
gamme **LA 11–16 AS**. À confirmer sur la **plaque signalétique** de la machine avant toute commande de pièce.
Le plan fourni est un *plan du circuit de rafraîchissement* (vanne d'inversion 4 voies) → capacité de
rafraîchissement (passif/actif) présente sur cette machine.

## 1 bis. Les différents noms de l'ensemble (vérifié, y compris en direct)

La même installation porte plusieurs appellations ; c'est ce qui rend la recherche documentaire pénible.

| Nom | Ce que c'est | Détail |
|---|---|---|
| **WPM 2006 plus** | **le régulateur** (armoire de commande) | *WärmepumpenManager* / « gestionnaire de pompe à chaleur », Dimplex, n° de commande **452114.66.48**. Gamme : WPM 2006 plus, WPM 2006 R, WPM 2007 plus, WPM 2007 R |
| **WPM_H_55** | version **logicielle** du régulateur | Famille « H » (chauffage). Il existe une famille K (refroidissement) : WPM_K_… — compatibles si les 2 premiers chiffres concordent |
| **NWPM** | **le module réseau**, accessoire Dimplex | C'est le nom officiel Dimplex ; n° de commande réseau = art. **356960** |
| **pCOWeb / PCO100WB0** | **la carte Carel** qui constitue le NWPM | Rev.1 sur cette machine. Achetée d'occasion (eBay, oct. 2023) |
| `carel_pcoweb` | l'intégration Home Assistant | lit la carte via SNMP |

**Identification lue en direct sur la carte (15/10/2026)** :
- `sysDescr` = `Linux localhost 2.4.21-rmk1 #1 lun lug 31 10:18:18 CEST 2006 armv4l`
- `sysName` = **`pCOWeb`** · `sysContact` = `info@carel.com` · `sysLocation` = `Italy` · uptime ≈ 360 jours
- **MAC** = `00:0a:5c:10:20:b6` → nom d'hôte réseau conventionnel `pcoweb1020b6` (**inutilisable ici** :
  le nom d'hôte demande le firmware A1.5.0, cette carte est en A1.3.4)
- Page d'accueil HTTP = **page par défaut Carel** (« pCOWeb Default Page ») — l'interface web Dimplex n'a jamais été chargée
- Sur l'afficheur de la PAC, le menu s'appelle **« OTHER INFORMATION → PCOWEB/NET CONFIG → PCOWEB settings »**

**Ports ouverts sur 192.168.59.230** : 21 (FTP), 23 (telnet), 80 (HTTP) + SNMP/161 UDP.
**Port 502 (Modbus TCP) FERMÉ** → cette carte, en firmware A1.3.4/B1.2.1, **ne fait pas Modbus TCP**.
Cause établie le 15/10/2026 en comparant les images : l'image A1.4.9 contient `tcpmodbus`, `modbustcp`,
le module noyau `K21modbustcp` et le script `S98modbustcp`, alors que la copie du système de fichiers
de la carte (A1.3.4) n'en contient **aucun**. La version A1.5.0 citée par la documentation NWPM est
l'état de livraison au moment de la rédaction, **pas** un prérequis Modbus — le prérequis réel est
`WPM … H_H50 et plus`, et le régulateur est en **H_55**. Voir
`docs/dictionnaire/REVERSE-ENGINEERING-WPM-H55.md` § 6.

⚠️ Le poste **192.168.59.231** n'est **pas** le régulateur : c'est une carte réseau virtuelle Proxmox
(`bc:24:11:…`). Le vrai contrôleur est en **.230** — d'où la correction déjà faite dans Home Assistant.

## 2. Caractéristiques techniques (manuel constructeur LA 11–16 AS)

- **Fluide frigorigène** : R404A — **2,5 kg** (LA 11AS) / 3,1 kg (LA 16AS), GWP 3260, circuit hermétique.
- **Huile** : polyolester (POE) 1,5 L.
- **Dimensions** (H × l × L) : **136 × 136 × 85 cm** — raccords chauffage **G 1″ extérieur**.
- **Puissance acoustique** : 63 dB(A) (LA 11AS).
- **Débit d'eau de chauffage** : 1,0 m³/h pour 3 000 Pa de perte de charge interne ; débit d'air 2 500 m³/h.
- **Limites d'utilisation** : air extérieur **−25 à +35 °C** ; départ d'eau ≤ 58 °C ;
  **retour > 18 °C obligatoire en continu** pour garantir le dégivrage de l'évaporateur.
- Modes prévus : **monoénergétique et bivalent** jusqu'à −25 °C.
- Alimentation : 400 V / 16 A.
- Déclaration CE : gamme LA 11AS → 28AS, signée Kulmbach le 08/12/2010 (édition du manuel ~2010-2011).

## 3. Le régulateur WPM 2006 Plus et sa carte réseau

Le WPM 2006 Plus pilote la PAC, le 2ᵉ générateur (fioul), les circuits de chauffage, l'ECS et le rafraîchissement.
La carte **NWPM** (Carel pCOWeb) est le module réseau **officiel** recommandé par Glen Dimplex — c'est la voie
qui a été retenue après échange avec le SAV (nov. 2023) plutôt que le bricolage d'un boîtier tiers.

- Firmware de la carte : **A1.3.4 / B1.2.1**, WPM_H_55, Boot 0403, Bios 0410.
- Le wiki constructeur précise que l'affichage de l'IP dans le menu demande **A1.5.0 ou plus récent**
  (donc la carte est en firmware antérieur — à savoir, mais l'accès réseau fonctionne).
- Le wiki constructeur décrit aussi une **variante Modbus TCP** de l'extension. Le prérequis indiqué est
  le logiciel WPM **H_H50 et plus** (nous avons H_55) ; la « version A1.5.0 » citée est l'état de
  livraison de la doc. En pratique, sur cette carte (A1.3.4 / B1.2.1) **rien n'écoute sur le port 502**
  et l'image de la carte ne contient aucun binaire Modbus — vérifié en direct et par comparaison
  d'images le 15/10/2026. L'image officielle **A1.4.9** le contient : voir § 6 du rapport de reverse
  engineering.

## 4. Carte des points de données « WPM-Software H » (trouvaille exploitable)

La table officielle NWPM (wiki Dimplex, page « NWPM Modbus TCP ») donne la correspondance des adresses pour la
**variante H** — celle de cette installation (`WPM_H_55`). L'observation de nos propres registres la confirme :
l'index analogique `9839.2.1.2.<N>.0` lu par SNMP correspond au N de la colonne « WPM-Software H ».

**Vérifié sur le journal de 621 registres du 15/10/2026** :
`27` (température extérieure R1), `28` (consigne de retour = « Rücklaufsoll »), `29` (retour R2),
`68` = compteur horaire **Heizungspumpe M13** (29260 h — l'entité HA « Heures pompe à chaleur » porte donc
un nom inexact), `64` = Verdichter 1, `67` = **2.Wärmeerzeuger (E10)** = chaudière fioul (5 456 h),
`66` = ventilateur/pompe primaire. Les valeurs `−49 °C` = sonde non présente/non raccordée.

### Mesures (lecture seule) — adresses H

| Grandeur | Adresse H |
|---|---|
| Température extérieure (R1) | 27 |
| Température retour (R2) | 29 |
| **Consigne de retour (Rücklaufsoll)** | **28** |
| Température ECS (R3) | 30 |
| Consigne ECS | 40 |
| Température départ (R9) | 31 |
| Sortie source froide (R6) | 41 |
| Consignes/températures circuits 2 et 3 | 32/33 et 34/35 |
| Températures et humidités ambiantes 1 et 2 | 36/37 et 38/39 |
| Rafraîchissement : départ / retour (R11/R4) | 42 / 43 |

### Compteurs horaires (uint16, heures)

64 Verdichter 1 · 65 Verdichter 2 · 66 pompe primaire/ventilateur M11 · **67 2ᵉ générateur (fioul)** ·
68 pompe chauffage M13 · 69 pompe ECS M18 · 70 chauffage de bride E9 · 71 pompe piscine.

### Écran / valeurs modifiables (R/W) — la réponse à la question de la consigne

La « consigne » affichée en 28 est **calculée** (loi d'eau), donc non modifiable directement. Les points
d'écriture correspondants sont :

| Réglage | Adresse H | Plage |
|---|---|---|
| **Décalage parallèle (loi d'eau)** | **5002** | 0…38 → 0 = 0 K, 19 = 0 K ±19 K (valeur − 19) |
| Consigne de température ambiante | **21** | 15,0 … 30,0 °C |
| Consigne fixe (Festwertsolltemperatur) | **5003** | 18 … 60 °C |
| Point final de la loi d'eau | 5015 | 20 … 70 °C |
| Hystérésis | 22 | 0,5 … 5,0 K |
| **Mode de fonctionnement** | **5007** | 0 été, 1 auto, 2 vacances, 3 fête, 4 2ᵉ générateur, 5 rafraîchissement |
| Consigne de rafraîchissement | 5024 | 10 … 35 °C |

> ⚠️ Ces adresses sont celles de la **table Modbus** du NWPM. L'équivalence avec l'index SNMP analogique est
> prouvée pour les mesures (27/28/29/64-68) mais **pas encore testée pour 5002/5003/21/22** (les index SNMP
> observés s'arrêtent bien avant 5000). À valider avant toute écriture : rien n'a été écrit, l'écriture reste
> désactivée volontairement.

### Signalements (Störmeldungen) — codes H
0 = aucun défaut · 7 = sonde extérieure (coupure/CC) · 8 = sonde retour · 9 = sonde ECS ·
10 = sonde antigel · 11 = sonde 2ᵉ circuit · 13 = basse pression saumure · 15 = débit ·
17 = **haute pression** · 20 = limite d'emploi rafraîchissement · 26 = antigel · 30 = thermostat gaz chaud.

### Sorties (bits, lecture seule) — adresses H
80 Verdichter 1 · 82 pompe primaire/ventilateur · **83 2ᵉ générateur E10 (fioul)** · 84 pompe chauffage M13 ·
87/86 mélangeur M21 · 90 pompe chauffage M15 · 94 pompe chauffage M14 · 99 pompe rafraîchissement M17 · 96 bascule thermostats.

### Entrées (bits, lecture seule)
56 EVU (blocage fournisseur d'électricité) · 57 thermostat ECS · 58 thermostat piscine · 63 blocage externe.

Fichier complet : `docs/nwpm-modbus-tcp-datenpunktliste.txt` (page wiki mise en cache texte).

## 5. Historique de l'installation (Gmail)

| Date | Événement |
|---|---|
| 07/08/2023 | Premier contact « Help » (mise en réseau / rafraîchissement) |
| 04/09/2023 | Glen Dimplex (Mikael Camerel, resp. région Nord-Ouest) transmet les **notices et plans** (pièces jointes du dossier) |
| 11/09/2023 | Demande de compléments : guide WPM 2006, achat d'un **module réseau NWPM**, question sur une passerelle Opentherm |
| 30/10/2023 | Achat eBay **CAREL pCOWeb Ethernet Control CLIMAVENETA** (contre-offre 80 USD, commande confirmée le 27/10) |
| 04/11/2023 | Relance Glen Dimplex sur la référence du module réseau |
| 11/11/2023 | Il annonce avoir **installé le NWPM (PCO100WB0 Rev.1)** et demande les firmwares à jour (A1.3.4/B1.2.1, WPM_H_55, Boot 0403, Bios 0410) |
| 15/11/2023 | Relance — **sans réponse** : les firmwares ne seront jamais obtenus |
| 27/11/2023 | **Intervention installateur** (Quentin/Ariane Bernard, BST) — facture envoyée, paiement en 3 fois ; désaccord sur une proposition de « nettoyage du circuit de chauffage » |
| 04/12/2023 | Transmission de tous les manuels de l'installation à l'installateur (fil d'origine des PDF du § 6) |
| 30/11/2023 | Expédition commande Rep-Tronic n°18129 (kit condensateurs) |
| 2024 | Fil forum allemand heizungsforum.de « Dimplex WP Fehlermeldung » — piste **Service Kit J8** évoquée |
| 09-10/2026 | Reprise en main du monitoring : SNMP Carel, 111 capteurs → 17 variables utiles, dédoublonnage, entité cible corrigée .231 → **.230** |
| 15/10/2026 | Journal de 621 registres + corrélation ; identification des registres de consigne (voir § 4) |

**Firmware NWPM : jamais mis à jour.** La demande de fichiers `FLASH_APPS_*.BIN` / `FLASH_SYS_*.BIN`
envoyée à Glen Dimplex (11/11/2023, relancée le 15/11/2023) est restée **sans réponse** —
la carte tourne donc toujours en A1.3.4 / B1.2.1.

## 6. Documents et fichiers

**PDF (joints Gmail, originaux)** — `docs/`
- `5c55542549_Kaelteplan.pdf` — plan frigorifique usine pour cette installation (LA 11AS, art. 339950)
- `f0c738c52a_Thermodynamische_Daten.pdf` — données thermodynamiques, généré le 27/11/2022 pour la machine
- `6f6ea24c49_dimplex_la11-16as_fd9012_de-gb-fr.pdf` — **notice constructeur LA 11–16 AS** (DE/GB/FR)
- `f0bc21d84c_21146648_fd8609_wpm2006-2007b_ntr…pdf` — **notice WPM 2006/2007B** (5,8 Mo, allemand)
- `563fbd9aa5_Instructions_de_montage_et_mise_en_service_wpm2006_2007.pdf` — montage/mise en service WPM 2006/2007
- `ab520b4d56_facture-24514.pdf` — facture Rep-Tronic (kit condensateurs)
- `nwpm-modbus-tcp-datenpunktliste.txt` — table des points de données NWPM (wiki Dimplex)

**Textes extraits** — `textes/*.txt` (pdftotext, réutilisables) ·
**Mails** — `mails/*.md` (66 fils, index dans `mail_index.json`)

## 7. À vérifier / suite

1. **Plaque signalétique** : LA 11AS art. 339950 confirme-t-elle « 11AS » ou « LA16ASR » ?
2. Écriture de consigne : tester l'équivalence SNMP ↔ adresses 5002/5003 — **avec la machine sous surveillance**
   (méthode déjà retenue : bouger la consigne de 1 °C sur l'afficheur, puis corréler le journal).
3. Nommer correctement les entités HA à partir de la table § 4 (ex. « Heures pompe à chaleur » = M13).
4. ~~Envisager Modbus TCP~~ → **révisé le 15/10/2026** : le serveur Modbus est bien absent en A1.3.4
   (port 502 fermé, vérifié), mais il est **présent dans l'image officielle A1.4.9/B1.2.4** que nous
   avons récupérée, et le prérequis réel est le logiciel WPM **H_H50+** (nous avons H_55). Une mise à
   jour du firmware de la carte ouvrirait donc la liste de points Modbus *documentée et nommée*.
   Décision et modalités de sécurité : `docs/dictionnaire/REVERSE-ENGINEERING-WPM-H55.md` § 6.
   En attendant, **le SNMP donne déjà tout** : voir le registre `docs/dictionnaire/registre-wpm.html`.
5. Piste **Service Kit J8** (forum 2024) : à relier au défaut qui avait motivé la demande d'aide.

## 8. Image mémoire de la carte — décision et réalisation (16/10/2026)

Recherche relancée le 16/10/2026 sur demande (« retrouver le firmware original et les
mises à jour »), puis **sauvegarde du flash de la carte** — la demande d'image portait à
la fois sur la carte et sur le régulateur.

### Ce que la recherche a confirmé

- **Aucun firmware n'est publié** : le wiki Dimplex (pages NWPM DE `2862383109` et EN
  `2900557825`) n'a **aucune** pièce jointe firmware — liste complète des 72 pièces
  jointes vérifiée par l'API Atlassian ; uniquement des ZIP de plugins et des captures.
  L'image A1.4.9/B1.2.4 déjà en local vient de l'intérieur d'un de ces ZIP
  (`Nwpm_h12_a149.zip`).
- **Carel** ne diffuse le firmware que via `ksa.carel.com` (portail partenaire,
  page de login confirmée) en fichiers `.car` (`flash_all-A2.0.4-B2.0.4.car`,
  `flash_apps-A2.0.4.car`, `flash_sys-B2.0.4.car`). Les sites « download firmware »
  remontés par les moteurs sont du spam sans rapport (Android/ROM génériques).
- **Matrice de compatibilité** (wiki Dimplex § 6.3.2) : A1.4.9 / A1.5.0 / A1.5.4 ne
  doivent **pas** être utilisés sur une carte Rev. 3.00 ; A2.1.0-B2.1.0 appartient à la
  carte 2021 (`PC01GD0WD0`). Notre carte `PCO100WB0 Rev.1` (Linux 2.4.21, ARM7) relève
  de la famille **A1.x**, interface v12/h12 — le paquet `h12_a149` est donc conforme.
- Versions vues sur le terrain (forums 2011-2012) : A1.3.5, A1.4.0, A1.4.2-B1.2.1.
  Sur le segment H du régulateur : `H_H50` … `H_H62`.

### Ce que la sauvegarde contient

`dump-carte-20261016/` — quatre images brutes des partitions, transfert vérifié :

| Fichier | Taille | Partition | cksum carte = local |
|---|---|---|---|
| `mtd0_PCO-mapped-Flash.img` | 8 388 608 | flash complet | zone vivante (journal) |
| `mtd1_Block0-system.img` | 3 276 800 | block système | **oui** |
| `mtd2_Backup.img` | 131 072 | « Backup » | **oui** |
| `mtd3_Disk-JFFS2.img` | 4 980 736 | disque utilisateur JFFS2 | zone vivante (journal) |

`mtd1` est bit pour bit la tête de `mtd0` ; les écarts des partitions vivantes se
limitent à la zone de journal (≈ 6,5 ko sur 8 Mo). Détail, méthode et format d'en-tête
constructeur « DVE » (dont la somme = `~crc32(payload)`, **vérifiée sur les deux
fichiers officiels**) : `dump-carte-20261016/README.md`.

### Conséquence sur les deux questions posées

1. **Firmware original de la carte** : obtenu, sans écrire sur la carte (lecture seule
   par telnet avec le compte déjà enregistré, poussée `ftpput` vers Iris).
2. **Image du régulateur WPM 2006** : **impossible** de ce côté. Le programme du
   régulateur vit dans le pCO ; la carte ne sait que *pousser* une application
   (`pcoload`, `pCO_Application`), jamais la relire, et Carel ne relit pas une
   application depuis un contrôleur (1tool = OEM, pCO Manager n'écrit que).
   Voie réelle : commande de service Dimplex « Softwareauftrag Software-Update »
   (`dimplex.de` → Kundendienst) ou Glen Dimplex (`mikael.camerel@gdts.one`,
   `technique@gdts.one`) / installateur.

