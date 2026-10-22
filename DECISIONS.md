# Cas de décision

Fichier suivi volontairement en public : il liste ce qui est **tranché**, ce qui
**reste ouvert**, la preuve disponible, et la méthode prévue pour trancher.

Dernière mise à jour : 16/10/2026.

---

## 1. Registre d'écriture de la consigne — OUVERT, requalifié le 16/10/2026

**Correction d'Alexandre (16/10/2026).** Le registre `…2.1.3.1.0` qui lit `0` n'est pas un
registre inconnu : c'est la **consigne externe**, et elle lit `0` parce qu'Alexandre l'a
**mise à zéro sur l'afficheur**, volontairement — la machine reste pilotable de son côté.
L'observation « lit 0 en permanence » n'était donc pas la preuve d'un registre non identifié :
elle décrivait une valeur choisie. La leçon vaut pour tout ce dossier : une valeur constante
n'est pas un défaut, c'est parfois une consigne.

Conséquence pour l'automatisation : écrire dans `…3.1.0` revient à écrire la **consigne
externe**, pas la consigne de la courbe de chauffe. Avant de réactiver cette écriture, il faut
savoir laquelle des deux Alexandre veut piloter. Le doute porte désormais sur ce point précis,
plus sur l'identité du registre.

*Réserve honnête : le dictionnaire du corpus donnait pour cet indice le libellé « Mode de
fonctionnement » (0…4), et la liste de points 08/2023 ne nomme aucun indice H de 1 à 20. Le
témoignage de l'opérateur prime : c'est lui qui voit le menu de la machine. Contradiction
consignée, pas masquée.*

**Constat.** L'automatisation Home Assistant qui écrit la consigne cible
`1.3.6.1.4.1.9839.2.1.3.1.0` (table des entiers, index 1). Cette adresse **lit `0`**.
Le miroir analogique `…2.1.2.28.0` lit `180`, soit **18,0 °C** : c'est bien la
consigne réellement appliquée par la pompe.

**Pourquoi on ne peut pas deviner — recherche épuisée le 15/10/2026.** La table des
noms n'existe sur aucune portion du système : `cbg.dat` (passerelle BACnet) ne contient
que des libellés génériques (`A001`…`A207`) ; la page de configuration SNMP
(`pw_snmp.html`) ne liste aucune variable, seulement les communautés et les destinataires
de traps ; `/usr/local/root/flash/http/pCO_Application` (les pages web du programme pCO)
est **vide**. Les noms appartiennent au projet pCO (EasyTools) de l'installateur, absent
de la carte.

**Ce qu'on sait de l'ordre des index.** L'ordre est bien celui du programme pCO : le
fichier `clockcfg` place les cinq variables d'horloge superviseur aux index **27, 28,
29, 31 et 32** de la table des entiers (minute, heure, mois, jour, année). Ces index
sont donc applicatifs, pas documentés.

**Hypothèse retenue.** La consigne est très probablement une variable **analogique**
(table 2, index 28 — celle qui lit 18,0 °C), et non l'entier d'index 1 visé par
l'automatisation actuelle. Le test du journal (changement de 1 °C sur l'afficheur)
tranchera, et il est réversible à coût nul.

**Méthode retenue (sans écrire à l'aveugle).** Un journal de lecture horodaté relève
les 621 registres toutes les 5 minutes. Il suffit de **changer la consigne de 1 °C sur
l'afficheur de la pompe** : le registre qui bouge entre deux relevés est le bon.
Aucune écriture SNMP n'est nécessaire pour l'identifier.

**Décision en attente.** L'écriture de la consigne reste désactivée jusque-là : écrire
une température dans un registre non identifié d'un régulateur de chauffage est le
genre d'erreur qu'on ne se pardonne pas.

---

## 2. Transport : SNMP, HTTP, ou les deux — SNMP RETENU, HTTP NON TESTÉ

**Constat.** SNMP est le seul transport réellement praticable aujourd'hui.
L'export CSV du contrôleur (`/config/latest_csv.cgi`) est protégé par une
authentification HTTP (`realm: config`) et le compte FTP d'usine est **refusé** en
HTTP : les bases d'utilisateurs sont distinctes. Le fichier `.htpasswd` du contrôleur
est lisible, mais le mot de passe y est stocké en **DES-crypt** (`admin:7c3…`) :
non récupérable, et on ne devine pas.

**Ce qui est mesuré.** Un `GET` d'une variable coûte 30 à 150 ms ; une requête à
10 variables, 216 ms ; à 50 variables, 639 ms. Le coût CPU est de l'ordre de
**10 à 15 ms par variable**, indépendamment du regroupement des requêtes. Autrement
dit, le vrai levier n'est pas le transport mais **la fréquence** de lecture.

**Test de l'export CSV — fait le 15/10/2026, verdict : indisponible par construction.**
L'accès web a été obtenu (voir cas 5 : les mots de passe d'usine sont stockés en clair
sur la carte). La requête authentifiée vers `/config/latest_csv.cgi` répond **200** en
0,64 s — mais avec la page d'erreur *« CVS file isn't available! »*, il n'y a aucun
fichier CSV à servir. La raison est donnée par la page *Clock and Logger* du contrôleur
lui-même : le journaliseur dépend de **cinq variables superviseur envoyées par le
programme pCO** (horloge : index 27, 28, 29, 31, 32 de la table des entiers), et rien
n'est configuré côté application. Aucun fichier CSV n'est produit, maintenant ni plus
tard, tant que l'application pCO ne les transmet pas.

*Note utile au passage : c'est aussi l'explication du décalage d'horloge d'environ
3 h 20 relevé sur la carte.*

**Décision.** SNMP conservé, lecture groupée par étage, fréquence réduite. Le transport
HTTP est écarté : sans journaliseur il ne sert à rien, et il n'apporterait de toute
façon aucun gain puisque le coût par variable est identique.

---

## 3. Identifiants d'entités (`entity_id`) — TRANCHÉ (15/10/2026)

L'intégration crée ses entités sous l'appareil *Carel pCOWeb*, donc
`sensor.carel_pcoweb_*` — et non `sensor.dimplex_outside_temperature` comme les
capteurs YAML actuels. Deux options :

1. renommer les `entity_id` dans l'interface pour retrouver les anciens noms (les
   tableaux de bord et l'automatisation de la consigne ne bougent pas) ;
2. garder les nouveaux noms, plus lisibles, et mettre à jour tableaux de bord et
   automatisation (travail unique, historique perdu pour ces entités).

**Tranché le 15/10/2026 : les noms français restent.** Alexandre a préféré mettre à jour
les automatisations et les tableaux de bord plutôt que d'imiter les anciens noms. Les
deux jeux d'entités ont tourné en parallèle quelques heures et rendaient les mêmes
valeurs. Détail de la bascule au cas 8.

## 4. Nommage des variables — EN COURS DE VÉRIFICATION

Le journal de 48 h (toutes les 5 minutes, 621 registres) doit confirmer les libellés
des 16 variables retenues. Les noms publiés par l'intégration sont ceux des registres
**déjà vérifiés** ; toute autre variable reste hors du périmètre jusqu'à preuve.

Le capteur `dimplex.other.integer28` de la configuration YAML était un **doublon** exact
de `circuit.setpoint` (même OID `…2.1.2.28.0`) : il est **retiré** du YAML le 15/10/2026
et n'existe pas dans l'intégration (voir cas 8).

---

## 5. Sécurité du contrôleur — REPORTÉ (assumé)

Constaté, non corrigé à ce stade :

| Point | État |
|---|---|
| FTP d'usine, sans chroot : tout le userland lisible | ouvert (utilisé pour l'analyse statique) |
| telnet | actif |
| Mots de passe d'usine des comptes système | **en clair** dans `/usr/local/root/flash/etc/sysconfig/userspwd`, dérivés du nom d'utilisateur ; l'accès web `admin` suit le même schéma (retrouvé le 15/10) |
| Mot de passe web `admin` | DES-crypt dans `.htpasswd` — schéma d'usine reproduit hors ligne, donc accès obtenu ; à changer |
| Identifiants SNMPv3 par défaut | `adminpass` et `devpass` **en clair** dans le fichier `snmp` (valeurs d'usine de l'éditeur) |
| Passerelle BACnet | mot de passe par défaut `1234` dans `cbgcfg` (service BACnet, port fermé) |
| Jeton Terraform (état d'infrastructure) exposé lors d'une session | **à faire tourner** |

Le durcissement (rotation des secrets, coupure FTP et telnet) aura lieu après la phase
de miroir du firmware. La lecture du contrôleur n'en dépend pas.

---

## 6. Périmètre d'écriture — TRANCHÉ, puis OUVERT sur un seul registre (0.9.0, 19/10/2026)

**État initial (0.1.0 → 0.7.0).** Lecture seule : aucune écriture n'était implémentée. Les
écritures (commutation des deux interrupteurs, puis consigne) devaient venir plus tard,
chacune après identification du registre et validation explicite.

**Ce qui a changé le 19/10/2026.** Un seul registre a passé les trois portes, et lui seul :
le décalage parallèle de la courbe de chauffe (`…9839.2.1.3.1.0`). Il est exposé en entité
`number` **uniquement si l'option `enable_writes` de l'entrée de configuration est cochée**,
et l'écriture utilise une **communauté SNMP distincte** de celle du chemin de scrutation
(`write_community`, `carel` par défaut). Le détail de la preuve est au § 18.

Ce qui reste vrai, et qui n'est pas négociable :

- **le cycle de rafraîchissement n'écrit jamais** : `async_get` ne fait que des `GET`, avec la
  communauté RO ;
- **aucune autre variable n'est écrivable** : `number=True` n'est porté que par
  `heating_curve_shift`, et un test le vérifie (`test_champ_de_lecture_par_defaut_et_lecture_seule`) ;
- **la porte est fermée par défaut** (`DEFAULT_ENABLE_WRITES = False`) : installer ou mettre à
  jour l'intégration n'arme rien ;
- **les autres réglages identifiés** (consigne ambiante `.2[21]`, consigne fixe `.3[2]`,
  hystérésis `.2[22]`, mode `.3[6]`) restent en lecture : leur écriture n'a pas été testée,
  donc elle n'existe pas dans le code.

---

## 7. Charge du contrôleur et moteur SNMP — MESURÉ, CORRIGÉ

**Mesure du 15/10/2026**, compteur `snmpInPkts` du contrôleur échantillonné toutes les
2 secondes :

| Source | Requêtes reçues |
|---|---|
| 12 capteurs `platform: snmp` de `sensors.yaml` (étage 30 s) | 13 à 15 **par rafale de 30 s** |
| 2 interrupteurs de `switch.yaml` | dans la même rafale (mêmes instants) |
| intégration `carel_pcoweb`, étage rapide | **1 par 30 s** (une requête groupée) |
| étages lents (YAML et intégration) | 1 toutes les 5 minutes chacun |

Autrement dit la rafale vient du **YAML**, pas de l'intégration : la plateforme SNMP
historique interroge chaque entité séparément, là où l'intégration groupe toutes les
variables d'un étage en **une** requête. Après bascule, la même information coûte environ
un dixième des requêtes. C'est le seul levier réel : le coût par variable, lui, ne
change pas (cas 2).

**Défaut trouvé dans l'intégration et corrigé le même jour.** Le client construisait un
`SnmpEngine()` **à chaque requête**. Or construire un moteur pysnmp fait scanner ses
répertoires de MIB : 38 accès disque (29 à la construction, 9 au premier échange),
puis **0** pour les échanges suivants du même moteur. Un moteur jetable par requête
rejouait donc ces 38 accès à chaque cycle, dans la boucle d'événements — ce que Home
Assistant signalait par un « blocking call to listdir ».

Correction : **un seul moteur par client**, construit dans un thread à la préparation de
l'entrée (donc hors boucle d'événements), réutilisé ensuite, et `lookupMib=False`
puisque tous les OID sont numériques. Vérifié sur le contrôleur : valeurs identiques,
29 accès disque à la préparation, **0 par lecture** au lieu de 38.

---

## 8. Nettoyage du YAML et bascule — À MOITIÉ FAIT, FIN À TRANCHER

**Fait le 15/10/2026.**

- Le doublon `dimplex.other.integer28` (lignes 226-233) est retiré de `sensors.yaml` :
  233 → 225 lignes, 17 capteurs. Sauvegarde
  `sensors.yaml.bak-20261015-preNettoyage`. Configuration validée (`ha core check`) et
  redémarrage effectué : les 17 capteurs répondent tous.
- L'intégration est installée dans `/config/custom_components/carel_pcoweb` et son
  entrée de configuration existe (`state: loaded`, identifiant unique = adresse MAC du
  contrôleur). **16 entités** sont créées ; valeurs comparées une à une avec les capteurs
  YAML : identiques.

**Découvert à cette occasion.**

- `/config/dimplex_digital.yaml` **n'est inclus par aucun fichier** : orphelin.
- Les tableaux de bord `lovelace.dashboard_chauffage` et `lovelace.dashboard_kiosk`
  référencent des entités **déjà retirées** lors de la réduction du nombre de capteurs
  (`sensor.dimplex_other_analog`, `_other_digital`, `_other_integer`, 19 références) :
  ces cartes sont muettes depuis, indépendamment de la bascule.
- Quatre automatisations utilisent des capteurs YAML :
  `sensor.dimplex_heatpump_highpressure`, `sensor.dimplex_circuit_pump`,
  `sensor.dimplex_fuelbackup`, `sensor.dimplex_controller_evu`.

**Conséquence.** Retirer les 17 capteurs YAML n'est pas un simple nettoyage : cela touche
deux tableaux de bord en mode stockage et quatre automatisations. La bascule attend un
accord explicite ; tout ce qu'elle touche est listé ci-dessus et ci-dessous.

Entités créées par l'intégration (noms français, l'interface étant en français) :
`sensor.carel_pcoweb_*` (10) et `binary_sensor.carel_pcoweb_*` (6).
## 8. Nettoyage du YAML et bascule — FAIT (15/10/2026)

Décision d'Alexandre : **garder les noms d'entités en français** et mettre à jour les
automatisations et les tableaux de bord, plutôt que d'imiter les anciens noms.

**1. Doublon retiré.** `dimplex.other.integer28` (lignes 226-233) était un double exact de
`circuit.setpoint` (même OID `…2.1.2.28.0`) : supprimé, `sensors.yaml` 233 → 225 lignes.
Sauvegarde `sensors.yaml.bak-20261015-preNettoyage`.

**2. Intégration installée.** `/config/custom_components/carel_pcoweb`, entrée `loaded`,
identifiant unique = adresse MAC du contrôleur. **16 entités** ; valeurs comparées une à
une avec les capteurs YAML avant leur retrait : identiques.

**3. Automatisations repointées** (4 références dans 3 automatisations) :

| Automatisation | Avant | Après | État |
|---|---|---|---|
| Alarme HP Dimplex | `sensor.dimplex_heatpump_highpressure`, `OK` → `ALARM` | `binary_sensor.carel_pcoweb_alarme_haute_pression` | `off` → `on` |
| Alarme HP Dimplex (condition) | `sensor.dimplex_circuit_pump` = `ON` | `binary_sensor.carel_pcoweb_circulateur_chauffage` | = `on` |
| Fuel Backup issue | `sensor.dimplex_fuelbackup` → `ON` | `binary_sensor.carel_pcoweb_chaudiere_fuel` | → `on` |
| Alerte EVU | `sensor.dimplex_controller_evu`, `NO` → `YES` | `binary_sensor.carel_pcoweb_blocage_reseau_evu` | `off` → `on` |

**4. Tableaux de bord repointés** par l'API WebSocket (`lovelace/config/save`, la voie
qu'utilise l'interface) : `dashboard-chauffage` 34 références, `dashboard-kiosk` 5
gabarits. Dans les gabarits du kiosque les comparaisons `== "ON"` sont devenues `== 'on'`
pour les entités binaires. Effet de bord favorable : le gabarit d'icône testait
`lowpressure == 'ON'`, comparaison qui ne pouvait jamais être vraie (les états étaient
`OK`/`ALARM`) ; il teste désormais la vraie alarme. Sauvegardes
`lovelace.dashboard_*.bak-20261015`.

**5. Capteurs YAML retirés** : `sensors.yaml` 225 → 26 lignes ; seul `dimplex.setpoint`
(registre `9839.2.1.3.1.0`) reste. Il lit 0 en permanence et n'a pas d'équivalent dans
l'intégration ; il est conservé comme **témoin** jusqu'à identification du vrai registre
de consigne (cas 1), parce que le tableau de bord du kiosque l'affiche. Les deux
interrupteurs restent dans `switch.yaml` : eux écrivent sur le contrôleur.

**6. Charge après bascule** : **9 requêtes/minute** au lieu de ~45-75 (compteur
`snmpInPkts`, échantillon de 120 s). Le reste se répartit entre les 2 interrupteurs et le
témoin de consigne (3 entités YAML à 30 s, ~6/min) et l'intégration (~2/min).

**7. Signalé, puis traité dans la foulée :**

- Les **18 références mortes** de `dashboard-chauffage` vers les capteurs
  `sensor.dimplex_other_*` sont repointées : seize vers les registres réintégrés
  (cas 9, version 0.2.0), deux vers les entités existantes dont ils étaient des doublons
  d'OID. Le tableau de bord chauffage ne cite plus **aucune** entité absente.
- Les **trois automatisations désactivées** par Home Assistant — leur action de
  notification visait un appareil `mobile_app` disparu (`3bcda44c…`) — sont réparées :
  l'action passe par `notify.mobile_app_iphone_13` **et**
  `notify.mobile_app_lenovo_starview`. C'était **antérieur à la bascule** : le
  déclencheur de `fuel_backup_issue` ne pouvait prévenir personne. Les trois sont `on`.

**8. Laissé en l'état :**

- `dashboard-kiosk` cite 6 entités absentes **sans rapport avec la PAC** :
  `binary_sensor.p1s_01p00c471500613_erreurs_hms`, `binary_sensor.p1s_01p00c471500613_etat`,
  `sensor.freebox_missed_calls`, `sensor.rouedad_joueurs_en_ligne`,
  `sensor.upcoming_bin_collection`, `switch.ventilateur`.
- `/config/dimplex_digital.yaml` **n'est inclus par aucun fichier** (0 octet) : orphelin.

## 9. Registres bruts réintégrés — 0.2.0 (15/10/2026)

Les cartes muettes du tableau de bord chauffage citaient seize registres bruts du
contrôleur. Ils reviennent **dans l'intégration**, pas en YAML :

| Groupe | OID | Traitement |
|---|---|---|
| 11 analogiques | `2.1.2.{8,11,14,25,26,30,32,33,34,35,36}.0` | capteurs, valeur ÷ 10 |
| 1 entier | `2.1.2.13.0` | capteur, en minutes |
| 4 digitaux | `2.1.1.{46,79,90,92}.0` | capteurs binaires on/off |

Deux des dix-huit références n'ont pas été recréées : `2.1.2.27.0` et `2.1.2.28.0` sont
déjà lus par `outside_temperature` et `circuit_setpoint`. L'ancien YAML les reprenait sous
les noms `integer27`/`integer28` — **même OID, deux capteurs** : c'est le doublon
d'origine. Le test `test_oids_et_cles_uniques` interdit désormais ce cas. Les deux cartes
sont renommées « Température extérieure (registre 27) » et « Consigne de circuit
(registre 28) ».

**Coût : nul en requêtes.** Les seize variables vivent dans l'étage lent, donc un seul GET
groupé toutes les 5 min (21 OID au lieu de 5). Mesure après déploiement : **9,5
requêtes/minute** au total, contre ~45-75 avant la bascule.

**Ce que les valeurs racontent** (relevé du 15/10/2026) : `analog32` et `analog34` valent
21,0 — deux sondes réellement raccordées. Les autres sont muettes : 0 pour
`analog8/14/25/26`, -19 pour `analog11`, ≈ -49,5 pour `analog30/33/35/36`, ordres de
grandeur typiques d'une entrée NTC non raccordée. `digital90` est à 1, les trois autres
à 0. Les libellés restent donc descriptifs (« Entrée analogique 8 ») : la table des noms
du projet pCO appartient à EasyTools, elle n'est pas dans le firmware.

## 10. Libellés du dictionnaire WPM_H_55 — 0.3.0 (15/10/2026)

**Règle retenue pour renommer un registre** : deux sources concordantes, ou rien.

1. la liste de points officielle Glen Dimplex « Modbus RTU Anbindung », édition 08/2023
   (colonne `WPM_H`), valable pour les WPM à partir de la version H50 — ce contrôleur
   tourne en `WPM_H_55`, donc dans le domaine de validité ;
2. les pages HTML du plugin web NWPM du régulateur (`h_outputs.html`, `h_inputs.html`),
   qui affichent le libellé allemand à côté de chaque `var(0,TYPE,INDEX)` — mêmes
   `(TYPE, INDEX)` que la table SNMP `1.3.6.1.4.1.9839.2.1.<TYPE>.<INDEX>.0`.

**Trois erreurs d'interprétation corrigées** (elles venaient d'anciennes tables d'alias
JavaScript du plugin H12 A149 de 2013, dont les pages `j_*.html` travaillent dans
l'espace d'adresses **J/L**, pas H) :

| OID | Ancien libellé | Libellé retenu (08/2023 + plugin NWPM) |
|---|---|---|
| `2.1.1.82` | Heat pump | Ventilateur / pompe primaire (**M11**) |
| `2.1.1.88` | Heating circuit pump | Circulateur additionnel (**M16**) |
| `2.1.1.90` | Digital 90 | Pompe de chauffage circuit 2 (**M15**) |
| `2.1.1.92` | Digital 92 | Vanne mélangeuse circuit 2 — fermeture (**M22**) |

La pompe de chauffage principale est `2.1.1.84` (**M13**) et le compresseur `2.1.1.80` :
les deux ont été ajoutés à la table en 0.3.0, avec le code de blocage `2.1.2.94`.

**Codes décodés** (mêmes valeurs que le § 6.5 du manuel d'installation) :
`2.1.2.13` = défaut (Störmeldungen, 19 valeurs, 0 = aucun), `2.1.2.14` = état
(Statusmeldungen, 30 valeurs, 0 = arrêt), `2.1.2.94` = blocage (Wärmepumpe Sperre,
7 valeurs nommées + « aucun blocage »).

**Registres réellement muets** (aucune des deux sources ne les nomme) : ils gardent un
libellé descriptif terminé par « sans libellé ». Ce n'est pas un oubli : c'est la trace
honnête de ce que la documentation ne dit pas.

**Effet sur Home Assistant** : le renommage ne casse pas les `entity_id` déjà créés.
Sept entités gardent un identifiant hérité (`entree_analogique_8/11/25/26`,
`consigne_circuit_de_chauffage`, `digital_46`, `digital_79`) avec leur nouveau nom.
Les quinze entités dont la clé a réellement changé ont d'abord laissé quinze
doublons orphelins (50 lignes au registre pour 35 registres) : la 0.3.0 a créé les
nouvelles entités, l'ancienne restant inscrite sans alimentation. Nettoyage fait le
15/10/2026 sur l'installation de référence — `ha_remove_entity` (15 identifiants),
registre sauvegardé avant dans `/config/core.entity_registry.bak-20261015-0030` —
registre ramené à 35 entités, 0 orpheline. Les deux tableaux de bord
`dashboard-chauffage` et `dashboard-kiosk` ont été réécrits vers les entités
actives (35 et 7 entités citées, aucune manquante) et l'automation « Alarme HP
Dimplex » repointée de `binary_sensor.carel_pcoweb_circulateur_chauffage` vers
`binary_sensor.carel_pcoweb_pompe_de_chauffage_m13`. Les statistiques des anciennes
entités restent dans la base de l'enregistreur, simplement plus rattachées à une
entité. Les versions suivantes n'auront plus ce problème : `RENAMED_KEYS` +
`_async_migrate_renamed_entities()` donnent l'identifiant interne actuel à l'entité
existante au lieu d'en créer une seconde.

**Aucune écriture sur le régulateur** : l'ensemble de ces relevés, tables et décodages
provient de lectures SNMP `GET` et de copies FTP en lecture seule.

## 11. Entrées et sorties numériques : borne, nom, sens de commutation — 0.4.0 (16/10/2026)

**Question.** Les entrées et sorties de la table 1 ont un libellé, mais un libellé ne dit
pas où le régulateur agit. L'annexe **A-XII** du manuel d'installation donne, borne par
borne, la fonction de chaque connexion du bornier — de quoi recoller les deux.

**Sources.** Trois, et il faudrait les trois :

1. liste de points Glen Dimplex 08/2023, **§ 6.6 (Eingänge) et § 6.7 (Ausgänge)**, colonne
   `WPM_H` : 4 entrées nommées (56, 57, 58, 63) et **18 sorties** (80 à 92, 94 à 99) ;
2. pages **`h_inputs.html` / `h_outputs.html`** du régulateur : chaque
   `var(0,1,INDEX)` y porte son libellé allemand, y compris les entrées que la liste de
   points ne nomme pas (53, 54, 55, 59, 60, 61, 62, 64, 65, 66) ;
3. annexe **A-XII § 3.4** du manuel WPM 2006/2007 : le bornier. `J5`, `J7`, `J8` portent
   les entrées `ID<n>`, `J12` à `J18` les sorties `NO<n>`.

Le § 6.3 du manuel ajoute le **sens de commutation** de chaque entrée (ce que signifie
contact ouvert, contact fermé) : c'est ce qui décide de `on_values` côté Home Assistant.

**Tranché : la borne entre dans le code.** `TERMINALS` (`const.py`) associe l'indice SNMP,
la borne et le repère. Un test refuse un registre numérique nommé sans borne : un nom sans
câblage n'est pas une preuve.

**Le conflit de repère `86`/`87` — résolu, et non caché.** L'annexe imprime le bornier
`N1-J14-NO7` / `N1-J15-NO8` avec la fonction « Mischer 1. Heizkreis » et le repère **M14** ;
la liste de points 08/2023 nomme les registres 86/87 « Mischer (**M21**) Auf/Zu ». La page
du régulateur, elle, affiche deux libellés **selon la configuration** : « Mischer
2.Wärmeerzeuger » si `.1[163]` = 1, « Mischer 3.Heizkreis » si `.1[52]` = 1. Sur cette
machine `.1[163]` = 1 et `.1[52]` = 0 : le même relais commande la vanne du **2e
générateur**. Les deux repères sont donc conservés dans `TERMINALS` (M14 pour le bornier,
M21 pour le registre) au lieu d'en sacrifier un.

**Ce qui n'entre pas dans l'intégration — décidé, pas oublié.** Dix-sept registres de la
table 1 restent dehors : 57 (thermostat ECS B3), 58 (piscine B4), 59 (antigel F6), 62
(contrôle du débit — le § 6.3 réserve cette entrée aux **PAC eau**, et le `R7` de cette
machine la déclare PAC air), 64 (gaz chaud F7), 65 (point de rosée N5), 66 (basse pression
eau glycolée B2), 85 (pompe ECS M18), 89 (thermoplongeur E9), 91 (même vanne M22 en
ouverture), 93/97 (vanne 4 voies et vanne d'inversion, rafraîchissement), 94/96 (variante
N2 du WPM 2006 **R**), 95/98/99 (piscine, primaire et pompe de rafraîchissement).

Deux raisons, et la seconde est la vraie : ces fonctions ne sont pas installées, **et leurs
entrées lisent `1` à l'état flottant** — « contact ouvert » sur un bornier nu. Les exposer
aurait créé sept alarmes fausses et neuf sorties qui n'existent pas. Un test interdit leur
retour par inadvertance (`test_fonctions_non_installees_non_exposees`).

**Le seul défaut de lecture retenu comme tel :** le § 6.3 dit « contact fermé signifie fin
de dégivrage ». Le registre 55 s'allume donc en Home Assistant quand la valeur brute vaut
`0`, pas `1` — sans quoi le capteur annoncerait exactement le contraire.

**Point ouvert, non tranché.** `.1[90]` (pompe M15 du circuit 2) et `.1[91]` (vanne M22 en
ouverture) lisent `1` alors que le régulateur masque les deux fonctions (`.1[171]` = 0,
`.1[184]` = 0), et `.1[87]` (vanne du 2e générateur en fermeture) lit `1` de façon stable.
Trois hypothèses, aucune écartée : sorties réellement câblées mais masquées dans l'interface
web, `.1[171]`/`.1[184]` qui signifient autre chose que « fonction absente », ou libellés
80-92 décalés d'un cran dans cette version logicielle. L'expérience qui tranche est décrite
dans `chauffage-dimplex/prompt-claude/resultats/experiences-a-faire.md` : relever ces trois
indices toutes les minutes pendant un cycle de chauffe du 2e générateur. **Aucune de ces
trois entités n'a été modifiée en attendant** — `heating_pump_circuit2` (`90`) et
`mixing_valve_circuit2` (`92`) restent les témoins installés depuis la 0.2.0.

**Relevés de contrôle** (lecture seule, `snmpget`, 16/10/2026 01:04) : `.1[55]` = 1 (pas en
fin de dégivrage), `.1[60]` = 0, `.1[61]` = 0 (aucun défaut moteur), `.1[63]` = 0 (aucun
blocage externe), `.1[86]` = 0, `.1[87]` = 1.

## 12. `sysUpTime` SNMP ne date pas l'allumage de la carte — TRANCHÉ (16/10/2026)

**Ce qui a été fait, puis défait.** La 0.4.1 exposait un capteur « Contrôleur — démarré le »,
calculé en retranchant `sysUpTime` de l'instant de lecture (361 jours → 20/10/2025). Alexandre a
objecté : le contrôleur a été allumé la veille. Il avait raison, et la vérification est sans
appel.

**Mesures (lecture seule).**

| Source | Ce qu'elle dit |
|---|---|
| SNMP `1.3.6.1.2.1.1.3.0` | 312 194 694 centièmes = **361,3 jours** |
| pente mesurée du même compteur | **98,04 unités/s** — l'unité est bien le centième de seconde, le compteur avance normalement |
| FTP `/proc/uptime` de la carte | **83 810 s = 23,3 h** |
| FTP `/proc/stat` (`btime`) | démarrage au **15/10/2026 15:53** (horloge de la carte) |
| Écart d'horloge de la carte | **+5,47 h** sur l'heure réelle → allumage réel vers **10:25** |

**Conclusion.** L'agent SNMP de cette carte calcule `sysUpTime` sur une base fausse : il annonce
361 jours quand le noyau en déclare 23 heures. Le compteur *avance* correctement — c'est son
**point de départ** qui est faux. Aucune date d'allumage ne peut donc venir de SNMP.

**Décisions.**
- Le capteur « démarré le » est **retiré** (0.4.2), et un test empêche son retour.
- Le compteur brut reste exposé comme **témoin du défaut**, nommé « pCOWeb — compteur de marche
  SNMP (non fiable) ». Un nom qui ne prétend rien vaut mieux qu'une date inventée.
- Pour dater une mise sous tension de cette carte, la seule source fiable est **FTP**
  (`/proc/uptime`, et `btime` dans `/proc/stat`) — en lecture seule. À ne pas confondre avec
  l'horloge de la carte, en avance de plus de cinq heures, qui reste à corriger sur l'afficheur.

**Leçon générale retenue.** Un compteur qui avance au bon rythme n'est pas pour autant un
compteur qui part du bon endroit. Mesurer la **pente** prouve l'unité ; elle ne prouve pas
l'origine.

---

## 13. L'afficheur mural comme source de libellés, et la mémoire des alarmes — 0.5.0 (16/10/2026)

**Question.** Deux sources (liste de points 08/2023, pages du plugin NWPM) laissaient des
doutes sur plusieurs compteurs, et rien ne nommait `.2[73..84]`. Existe-t-il une troisième
source, propre à CETTE installation ?

**Méthode.** Oui : l'**élément de commande N14** (afficheur mural, « Bedienteil für WPM 2007 »),
qui affiche lui-même les noms et les valeurs. Trente-huit photos ont été prises le 16/10/2026
entre 10:38 et 10:42, écran par écran, et recoupées avec une lecture SNMP complète (621
valeurs). Les métadonnées EXIF ne nomment rien — elles donnent l'instant, ce qui permet de
rapprocher une valeur affichée de la lecture SNMP prise au même moment.

**Résultat.** Huit grandeurs recoupées à l'identique (température extérieure `.2[27]`, consigne
retour `.2[28]`, retour `.2[29]`, départ `.2[31]`, et les quatre compteurs d'heures), et une
découverte :

| Écran « Historique > Mém. alarmes » | Registre |
|---|---|
| No.1 — 09:00 05/04/26, Haute pression | `.2[73]`=9, `.2[74]`=0, `.2[75]`=26, `.2[76]`=4, `.2[77]`=5, `.2[78]`=6 |
| No.2 — 01:40 06/04/26, Haute pression | `.2[79]`=1, `.2[80]`=40, `.2[81]`=26, `.2[82]`=4, `.2[83]`=6, `.2[84]`=6 |

Six emplacements par mémoire : heure, minute, année, mois, jour, code. **Douze valeurs sur
douze** concordent. Le registre ne nommait que `.2[80..84]` (« Mémoire Alarme n°2 », avec un
décalage d'un cran), et les libellés `.2[75..79]` venaient des pages `j_*`.

**Décisions.**
- Les deux mémoires sont exposées en **capteurs composites** (0.5.0) : une variable peut
  désormais lire plusieurs registres (`extra_oids`) et fabriquer sa valeur (`combine`).
- Le **code reste brut** — décision du 16/10/2026, **remplacée le 19/10/2026 (§ 17)** : l'afficheur nomme
  « Haute pression » un défaut que la table
  documentaire code 17 (« Hochdruck ») alors que le registre porte 6 (« Frostschutz »). Deux
  lectures restent ouvertes — soit le sixième emplacement n'est pas le numéro de défaut, soit
  la numérotation du registre diffère du tableau. Trancher demande un défaut provoqué ou la
  liste de points du régulateur ; d'ici là, publier un nom serait affirmer un décodage
  contredit par une autre source.
- Les **cinq libellés de l'espace J/L** sur `.2[75..79]` sont retirés, avec un test qui empêche
  leur retour. `.2[68]` est bien la **pompe de chauffage (M13)**, jamais la pompe à chaleur :
  une entité qui afficherait ce compteur sous un autre nom est fausse, et l'écran le montre.
- Le numéro de mémoire **n'est pas un ordre de fraîcheur** : le 16/10/2026 la n°2 portait la date
  la plus récente (06/04 contre 05/04). Les noms reprennent la numérotation de l'afficheur sans
  rien promettre de plus.

**Deux horloges distinctes, à ne pas confondre.** Le § 12 mesure **+5,47 h** pour l'horloge du
noyau de la **carte pCOWeb**. Le même jour, l'**afficheur du régulateur** indiquait 14:07 à
10:38 réelles, soit **+3 h 29** (et la lecture SNMP `.3[27..32]` le confirme : 14 / 27 / 10 /
16 / 26). Ce sont deux horloges indépendantes — celle du régulateur (réglable sur l'afficheur,
passage automatique à l'heure d'été activé) et celle de la carte Linux. Les citer de mémoire
comme une seule dérive « d'environ 3 h 20 à 5 h » mélange deux appareils.

**Leçon générale retenue.** Une troisième source locale (l'appareil lui-même, photographié) peut
trancher ce que deux documents se contredisent à nommer — à condition d'horodater la photo, car
c'est l'instant qui relie la valeur affichée au registre.

---

## 14. Les notices de l'appareil comme source, et ce que le constructeur ne fournit plus — 0.5.1 (16/10/2026)

**Question.** Deux registres restaient mal assurés : le mode de fonctionnement (libellés anglais,
codage non prouvé) et l'accès aux menus de l'afficheur, qu'Alexandre se rappelait avoir atteint sans
retrouver comment. Et la demande de firmware déposée auprès du constructeur en 2023 puis relancée le
16/10/2026 attendait une réponse.

**Sources trouvées.** Les deux notices de l'appareil étaient **déjà dans le dépôt de recherche** et
n'avaient pas été ouvertes sous cet angle :

| Document | Ce qu'il tranche |
|---|---|
| Manuel d'utilisation « WärmepumpenManager », § 8.1/8.2/8.3 et § 9.2 | accès aux menus, contenu de l'Historique, deux mémoires d'alarmes (« dernier » et « avant-dernier dysfonctionnement avec date, heure et cause »), les six modes (§ 5) |
| Instructions de montage et de mise en service, § 5.1 et § 6.1 | pré-configuration : ECHAP + MENU (5 s) ; niveau étendu professionnels : MENU + ENTREE (5 s) |

**Décisions.**
- Les notices deviennent une **troisième source de libellés**, citée par chapitre dans `const.py`.
- Le **mode de fonctionnement** prend la lettre de la notice (§ 5) : Été, Automatique, Vacances,
  Fête, 2e générateur de chaleur. Les **codes restent inchangés** : ni l'ordre du § 5 ni celui du
  guide rapide ne donnent le codage (les deux listes diffèrent), et le seul ancrage est mesuré —
  l'écran « Réglages > Mode de fonct. » affichait « Auto » quand le registre valait 1.
- Le **sixième mode** (Refroidissement) n'est **pas** inscrit : il demande un régulateur de
  rafraîchissement absent ici, et son code n'a jamais été observé. Un test empêche de l'ajouter à
  l'estime. C'est la règle de la maison : un code non observé reste dehors.
- La **mémoire des alarmes** gagne sa source documentaire ; son sixième champ (la « cause ») reste
  brut, l'accord entre les deux tables de défauts n'étant pas tranché. **TRANCHÉ le 19/10/2026 (§ 17)** :
  c'étaient deux listes parallèles, et la cause se décode.
- L'item laissé ouvert le 16/10/2026 est **fermé** : l'écran « Chauffage charp… » est le programme de
  **chauffage séchage de chape** (§ 8.3) — le mot tronqué était « chape », et la question méritait
  une source, pas une impression.

**Réponse du constructeur (même jour, 11:09).** Glen Dimplex Thermal Solutions : la carte réseau NWPM
est obsolète, **plus aucun fichier de mise à jour n'existe** ; une mise à jour du régulateur existe
mais elle est citée « en L20.7 », ce qui **ne correspond pas à la lignée H** de ce régulateur
(`WPM_H_55`) — à faire préciser avant toute commande ; plus de cartes d'échange KNX/Modbus, les
cartes actuelles étant incompatibles avec un WPM 2006 ; les questions sur la table des symboles et
sur la relecture de l'application sont restées sans réponse.

**Ce que cela ferme, et ce que cela laisse.** La voie officielle du firmware est fermée pour la
carte. Le seul paquet disponible reste `A1.4.9 / B1.2.4`, que le wiki déconseille sur les cartes
Rev. 3.00 — celle-ci est une **Rev. 1** : ni exclu, ni confirmé. La table des symboles du logiciel H
ne viendra pas du constructeur ; les emplacements internes encore inconnus le resteront par ce
canal. Ne pas rouvrir cette demande sans un motif neuf.

**Leçon générale retenue.** Avant d'écrire à un fabricant pour obtenir une documentation, relire ce
qui est déjà dans le dossier : les deux notices qui répondaient aux questions d'aujourd'hui y
dormaient depuis le premier jour. Et une réponse de constructeur se cite **mot pour mot** : le
« L20.7 » annoncé n'a de sens qu'avec la lignée logicielle en face.

---

## 15. Le niveau professionnel de l'afficheur, et une corrélation horodatée — 0.6.0 (16/10/2026)

**Question.** Le lot de photos du 16/10/2026 avait couvert le menu utilisateur ; restaient les quatre
menus que la notice annonce sans les décrire, et deux questions laissées ouvertes : le sens de
commutation des entrées numériques reposait sur une **déduction** (0 = fermé), et deux écrans du lot
précédent ne collaient pas avec un relevé du soir.

**Ce qui a changé la méthode : les photos portent leur heure de prise.** Les métadonnées EXIF sont
complètes (iPhone 14 Pro, `2026:10:16 15:00:51` → `15:03:35`, GPS de la maison). Le service de veille
`chauffage-hp-monitor` échantillonnait le contrôleur **toutes les 10 s** précisément pendant ces
2 min 44 s. Chaque écran a donc été rapproché de l'échantillon le plus proche, **écart maximal 3 s**.

**Résultat : vingt écrans sur vingt concordent.**

| Écran de l'afficheur | Registre | Valeur lue | Lecture |
|---|---|---|---|
| `Haute pression / Pressostat` = Contact fermé | `.1[54]` | 0 | fermé ✅ |
| `Basse pression / Pressostat` = Contact fermé | `.1[53]` | 0 | fermé ✅ |
| `Fin degivrage / Pressostat` = Contact ouvert | `.1[55]` | 1 | ouvert ✅ |
| `Protection moteur / Compresseur` = Contact fermé | `.1[60]` | 0 | fermé ✅ |
| `Protection moteur / Ventilateur` = Contact fermé | `.1[61]` | 0 | fermé ✅ |
| `Blocage distrib.` = Contact fermé | `.1[56]` | 0 | fermé ✅ |
| `Contact ext. bloque` = Contact fermé | `.1[63]` | 0 | fermé ✅ |
| `Compresseur 1` = Arrêt | `.1[80]` | 0 | arrêt ✅ |
| `Ventilateur` = Arrêt | `.1[82]` | 0 | arrêt ✅ |
| `2e generat. chal.` = Arrêt | `.1[83]` | 0 | arrêt ✅ |
| `Melangeur ouvert` = Arrêt | `.1[86]` | 0 | arrêt ✅ |
| `Melangeur ferme` = Marche | `.1[87]` | 1 | marche ✅ |
| `Pompe chauffage` = Marche | `.1[84]` | 1 | marche ✅ |
| `Pompe supplément.` = Arrêt | `.1[88]` | 0 | arrêt ✅ |
| `Temp. extérieure` = 15.3 °C | `.2[27]` | 153 | ✅ |
| `Temp. consig. ret.` = 18.0 °C | `.2[28]` | 180 | ✅ |
| `Temp. retour` = 21.3 °C | `.2[29]` | 213 | ✅ |
| `Temperature depart` = 20.7 °C | `.2[31]` | 207 | ✅ |
| `Hysteresis circ.1` = 2.0 K | `.2[22]` | 20 | ✅ |
| `Optim. Installation / Pompe chauffage` = Non | `.1[106]` | 1 | ✅ |

**Décisions.**
- Le **sens de commutation est vérifié**, pas déduit : `0 = contact fermé`, `1 = contact ouvert` pour
  les entrées ; `0 = arrêt`, `1 = marche` pour les sorties. `on_values` reste donc ce qu'il est, et
  `.1[55]` (fin de dégivrage) est bien « allumé » quand le contact est **fermé** — c'est-à-dire
  quand le dégivrage est terminé.
- **Le faux désaccord est clos, et la cause est nommée.** Le relevé du soir donnait `.1[56]` à `1`
  quand l'écran de 15:02:25 disait « Contact fermé ». Il n'y avait pas de contradiction : à
  l'instant de la photo le registre valait `0`, et l'entrée de blocage a changé d'état plus tard.
  **Règle retenue : une corrélation se fait à l'instant, jamais à la journée.** Comparer deux
  instants différents fabrique des contradictions qui n'existent pas — et avait déjà produit ici
  une alerte écrite avant d'être vérifiée.
- **Deux réglages ajoutés**, avec des niveaux de preuve différents et assumés comme tels :
  - `.2[22]` **Hystérésis consigne retour circuit 1** — preuve solide : liste de points 08/2023
    (`P_HK_HYST`, « Hysterese Rücklaufsolltemperatur », bornes 5…50 en dixièmes de K), page
    `h_settings_hkone.html` du plugin NWPM, et l'écran qui affiche `2.0 K` face au `20` lu. Trois
    sources.
  - `.1[106]` **Optimisation pompe de chauffage** — preuve **plus faible**, et c'est écrit dans le
    code : le libellé vient d'un relevé de **voisinage de ligne** (`ui-flag`) sur les pages h13/h12,
    pas d'une source constructeur directe. Il est corroboré par l'écran `Optim. Installation >
    Pompe chauffage = Non` et par la valeur `1`, cohérente avec le `1 = Nein` du libellé. Deux
    indices, aucun document constructeur : si un jour ce libellé est démenti, c'est ici qu'il faut
    corriger d'abord.
- **Le menu `MODEM` est renseigné** sur cette installation — `Local`, adresse `001`, 19200 bauds,
  tonalité, 1 sonnerie, code `1234`. La notice § 9 prévoit exactement cette adresse et cette plage
  de code. **Le télédiagnostic est donc armé** : c'est un moyen d'obtenir une lecture de la mémoire
  de défauts par un professionnel sans se déplacer. Le code appartient à l'appareil, il est consigné
  comme n'importe quel réglage.
- **Les menus `SORTIES` et `ENTREES` sont un instrument de mesure à eux seuls** : ils affichent
  « Arrêt / Marche » et « Contact ouvert / fermé » en face de chaque organe. Les deux pressostats
  `F4` et `F5` sont donc lisibles **sans SNMP**, sur place. Pour un défaut intermittent comme
  l'alarme haute pression, c'est le contrôle le plus direct qui existe.

**Ce qui reste ouvert, et pourquoi.**
- Deux pages de l'afficheur ne figurent dans aucune notice : `Fonctions spéciales > Service MD` et
  `CHAU/POSU retardent = 005 s`. Elles ne sont pas nommées ici — une page inconnue décrite à
  l'impression est une page inventée.
- Un écran de test interne montre des **mnémoniques allemands** du régulateur (`VD1 ZWE MAU FH`,
  `VD2 HUP* MZU* HU2*`, `VEN WUP ZUP M2A*`, `WW SP* AE HG HD*`…) : c'est la propre nomenclature de
  la machine, et elle servira de contrôle aux libellés retenus. Elle n'est pas encore transcrite
  assez sûrement pour entrer dans le code — une seule photo dense, lue deux fois de façon concordante
  mais non vérifiée lettre à lettre.
- La liste `0:65 … 11:65` du même écran de test n'est pas identifiée.
- La grille des alarmes reste brute, comme en § 13 : le sixième champ vaut `6` pour deux défauts
  affichés « Haute pression », alors que la table place « Hochdruck » à `17`. **TRANCHÉ le 19/10/2026
  (§ 17)** : `6` est le code de « Haute pression » dans la liste d'alarmes du régulateur, celle que sa
  mémoire range — pas dans la table des messages de défaut.

## 16. Le contrôleur identifié, et la limite de cadence nommée — 0.7.0 (17/10/2026)

**Question.** Après trois jours de lecture SNMP, l'appareil restait décrit par ce qu'il **répond**, pas
par ce qu'il **est** : quelle carte Carel y a-t-il dans ce WPM 2006 plus, et que dit le constructeur
de l'entrée à laquelle sont raccordés les deux pressostats — celle qui produit l'alarme haute pression
intermittente du dossier ?

**Ce qui a été trouvé, avec le niveau de preuve de chaque élément.**

*Vérifié dans la documentation du constructeur de la carte* (notice technique pCO3, doc
`+050003290` rév. 1.6, p. 12 ; manuel de la gamme pCO pour les temps) :

- brochage du bornier **J8** : `J8-1 ID13H` (entrée 13, 230 Vac), `J8-2 ID13` (24 Vac/Vdc), `J8-3
  IDC13` (commun des entrées 13 et 14), `J8-4 ID14`, `J8-5 ID14H` ;
- entrées numériques **opto-isolées**, **catégorie III 230 Vac** pour `J8` et `J19`, **catégorie I
  24 Vac/Vdc** pour `J5`, `J7`, `J20` ;
- **les deux voies 230/24 V partagent le même commun** et doivent donc être à la même tension ;
- **temps minimal de détection d'une impulsion** : 200 ms (contact normalement ouvert), 400 ms
  (normalement fermé) ;
- avertissement explicite : éloigner les câbles de sonde et d'entrée numérique des câbles de
  puissance et des charges inductives, « pour éviter les perturbations électromagnétiques
  possibles ».

*Concordant, mais de source communautaire* — et présenté comme tel :

- l'identification du **régulateur** comme un **Carel pCO3** : un réparateur cherche le schéma
  « Elektronikschema zu Dimplex WPM 2007plus > Carel PCO 3 » sur un forum de dépannage, pour la
  même série de machines. Aucun document Dimplex ne nomme la carte ; ce qui rend l'identification
  solide, c'est le recoupement ci-dessous ;
- la **procédure d'usine Dimplex** pour le bornier J8 : mesure de `IDC13` vers `ID13H` (≈ 230 V AC),
  puis de `IDC13` vers `ID13` — **plus de 20 V AC = entrée saine, moins de 20 V = poser le Service
  Kit J8**. Elle a été recopiée sur un forum par un utilisateur à qui le service client Dimplex
  l'avait envoyée avec le kit. Le seuil est du constructeur, le canal est communautaire ;
- le kit lui-même : deux condensateurs **47 nF classe X2 275 V AC** posés sur les voies 230 V, qui
  **symétrisent** une entrée AC haute impédance ; en pratique renouvelé tous les ~5 ans.

*Recoupement interne, et c'est le point qui tranche* : l'annexe A-XII du manuel WPM 2006/2007 de cette
machine imprime **le même bornier** — `N1-J8-ID13` = F4 (haute pression, indice SNMP `54`),
`N1-J8-ID14` = F5 (indice `53`). Deux sources indépendantes décrivent donc le même J8, avec les mêmes
repères. C'est ce qui autorise à écrire « le régulateur est un pCO3 » dans le code, plutôt que
« probablement ».

**Décisions.**

- Le brochage est consigné **dans le code** (`const.py`, `J8_PINOUT`) et non seulement dans la
  documentation : c'est la seule table du projet où le fichier de câblage et l'indice SNMP se
  rencontrent, et un test empêche qu'elle dérive de `TERMINALS`.
- Les deux nombres pris au constructeur (seuil **20 V AC**, plancher d'impulsion **400 ms**) sont
  fixés par un test. Ce ne sont pas des réglages à ajuster ; s'ils changent, c'est la source qui a
  changé.
- La **limite de l'intégration est écrite** : l'étage `fast` (30 s) publie un **état**, jamais des
  impulsions. Un défaut plus court que 400 ms n'existe pas pour le régulateur, mais un défaut de
  quelques secondes est invisible pour l'intégration. La veille dédiée `chauffage-hp-monitor`
  (4 Hz sur ce même contrôleur, hors Home Assistant) est l'instrument qui couvre ce trou — et
  l'intégration ne prétend pas le couvrir.
- Il est aussi écrit que **deux causes différentes produisent le même symptôme** ici : un faux
  contact dans la boucle (borne, connecteur, brin oxydé) et une entrée dégradée. L'intégration
  publie ce que le régulateur voit ; elle ne départage pas les causes, et aucun libellé ne doit
  laisser croire le contraire.
- **Aucun registre, aucune entité** n'est ajouté par cette version : rien de nouveau n'a été lu, la
  connaissance porte sur le matériel. Une entité créée pour « dire » le modèle serait un affichage,
  pas une mesure.

**Ce qui reste ouvert.**

- La **mesure au bornier J8 n'a jamais été faite** sur cette machine : c'est la procédure d'usine,
  dix minutes au multimètre TRMS (capot retiré hors tension, jamais `ID13H`/`ID14H` en cours de
  mesure). Tant qu'elle n'est pas faite, « entrée dégradée » reste une hypothèse.
- Le **code `6` contre `17`** de la mémoire des alarmes (§ 13) — **TRANCHÉ le 19/10/2026 (§ 17)** :
  les deux numérotations coexistent, la mémoire des alarmes range un numéro dans la liste d'alarmes du
  régulateur (où « Haute pression » vaut `6`), pas dans le registre des défauts (où elle vaut `17`).
- Le **code d'état `10`** (relevés du 16 au 18/10/2026) — **TRANCHÉ le 19/10/2026 (§ 17)** : il est
  documenté (« Sperre ») et renvoie au registre des blocages `.2[94]`, qui portait `7` (EVU) sur les
  deux seules occurrences où l'entrée de blocage EVU était active.
- La question « le condensateur remplacé en 2023 était-il au bornier ou sur la carte ? » n'a pas de
  réponse : elle décide pourtant de la lecture à faire du test négatif (un compensateur remplacé par
  un compensateur équivalent ne pouvait rien changer).

---

## 17. Les deux codes qui restaient ouverts : mémoire des alarmes et état `10` — 0.8.0 (19/10/2026)

**Question.** Deux codes relevés le 16/10/2026 restaient sans décodage, et tous les deux bloquaient une
publication : le **sixième emplacement des mémoires d'alarmes** valait `6` alors que l'afficheur nommait
« Haute pression » et que la table des défauts place « Hochdruck » à `17` (§ 13, § 16) ; et le **code
d'état `10`**, vu 23 fois par la veille `chauffage-hp-monitor` entre le 16 et le 18/10/2026, n'était
documenté par aucune des sources alors en main (§ 16).

**Ce qui a tranché, et à quelle enseigne.** La source manquante n'était pas chez le constructeur : elle
était **dans les pages du plugin NWPM livrées avec le WPM**, celles-là mêmes qui avaient déjà servi pour
les libellés des entrées et des sorties. La page `http/index/h_history.html` **décode elle-même** le
sixième emplacement de chaque mémoire — elle teste `var(0,2,78)` et `var(0,2,84)` et écrit le libellé du
défaut. Sa liste n'est pas celle du registre des défauts, et c'est tout le problème :

| Source | « Haute pression » | « Protection antigel » |
|---|---|---|
| Registre des défauts `.2[13]` (liste de points 08/2023, colonne `WPM_H`) | `17` | `6` |
| Mémoire des alarmes `.2[78]` (page `h_history.html` du plugin) | **`6`** | `1` |

Les deux numérotations sont donc réelles et **parallèles** : la mémoire d'alarmes range un numéro dans
la **liste d'alarmes du régulateur**, pas dans la table des messages de défaut. Ce que l'écran
« Mém. alarmes » affichait — « Haute pression » face à `6` — décide entre les deux lectures laissées
ouvertes le 16/10/2026 : le sixième emplacement *est* bien le numéro de la cause, mais il est écrit
dans l'autre liste. La table a été **transcrite dans le code** (`ALARM_MEMORY_CODES`, 21 entrées `0…20`),
avec les libellés allemands de la page et les libellés français de `http/lang/fr_language.js`. Elle est
**identique dans les trois paquets** du plugin disponibles ici : `h12 A149` (2013), `h13` et
`h13_Hx` (2021).

Le même contrôle a servi pour l'**état `10`** : la page `h_index.html` décode `.2[14]` = `10` en
« Sperre », et le registre voisin `.2[94]` — `Wärmepumpe Sperre`, décodé juste à côté — porte la cause.
Le code n'était donc pas « non documenté » : il était documenté depuis le premier jour, et c'est la
note du § 16 qui était en retard sur nos propres sources.

**Ce que les relevés disent, et ce qu'ils ne disent pas.** Sur les 23 occurrences d'un état `10` de la
veille (16/10 20:10 → 18/10 22:08) :

- **deux** — 17/10 à 05:19:26 et 16:17:08 — portent `.2[94]` = `7` **avec l'entrée de blocage EVU
  active** (`.1[56]` = `1`) : la cause est vérifiée, `7` = `EVU-Sperre`, et la page du plugin
  traduit ce libellé par « EJP », comme l'entrée du même nom dans le code ;
- **vingt et une** n'en déclarent aucune (`.2[94]` = `0`). L'instantané de contexte le plus proche —
  au plus **10 s avant** l'événement, c'est la cadence du contexte — y montre le compresseur à
  l'arrêt, la pompe de chauffage M13 en marche et une température de retour de 19,7…21,1 °C
  **au-dessus de la consigne dans 18 cas sur 21** (de 1,0 à 3,1 K), en dessous dans les trois
  derniers (le 18/10 au soir, consigne montée à 20,6 °C) : machine tenue à l'arrêt, sans blocage
  nommé.

**Décisions.**

- Le code publie désormais le nom **et** le code brut : `05/04/26 09:00 · Haute pression (code 6)`. Le
  brut reste visible pour qu'un décalage entre la table et l'appareil saute aux yeux au lieu d'être
  masqué par un libellé.
- Un code absent de la liste **reste brut** (`· code 42`) : la phrase n'invente pas de nom.
- Le code `5` de la liste est **dédoublé par la page** selon `.1[142]` (ventilateur si `0`, pompe
  primaire si `1`). Ce registre n'étant pas lu ici, les deux causes sont nommées ensemble plutôt qu'une
  choisie à l'estime.
- La table des défauts `.2[13]` est **complétée** de quatre valeurs que seule la page du plugin nomme
  (`18` blocage par entrée digitale, `21`/`22` régulateur 2, `30` extension E/S) : la page est d'accord
  avec la liste de points sur toutes les autres lignes, et les nommer vaut mieux que publier un
  chiffre nu. Les deux états qu'elle nomme aussi (`1` limite d'utilisation manuelle, `2` démarrage
  rapide manuel) sont **laissés dehors** : ce ne sont pas des défauts.
- L'avertissement « écart non résolu » qui interdisait de nommer le code de la mémoire d'alarmes est
  **retiré** : il avait raison tant que la liste manquait, il est faux maintenant.
- La veille `chauffage-hp-monitor` portait `6: "antigel (champ observé dans la mémoire d'alarmes)"` —
  libellé trompeur, corrigé : `6` est l'antigel **dans le registre des défauts**, la mémoire d'alarmes
  lit une autre liste.
- 31 tests (au lieu de 29) : les deux nouveaux vérifient que la liste d'alarmes couvre exactement
  `0…20` sans trou et que l'état `10` se lit avec le registre des blocages.

**Ce qui reste ouvert, et pourquoi.**

- **Un état `10` sans cause déclarée** (21 cas sur 23) n'est pas expliqué. La piste est dans la page
  elle-même : une seconde table y traduit `8`, `9` et `10` par « WPwartet » — « la PAC attend ». Un
  relevé à cadence rapide **du registre `.2[94]` en même temps que l'état** trancherait : soit la cause
  est trop brève pour l'échantillonnage de contexte (10 s), soit l'état `10` a bien deux sens.
- La page du plugin et la liste de points **se contredisent encore sur deux points voisins**, relevés
  en passant, non tranchés : l'**état `19`** (page : « WP gesperrt » ; liste de points : `2.Wärmeerzeuger`)
  et le **blocage `4`** (page : « Bivalent-Alternativ » ; liste de points : `Rücklauf`), plus le blocage
  `8` (« Abtauen ») que la page nomme et que la liste de points ne connaît pas. Aucune mesure ne les
  départage aujourd'hui : les valeurs observées (`10`, `15`, `18`, `21`, `2`) n'y touchent pas.
- Le `5` de la liste d'alarmes restera ambigu tant que `.1[142]` n'est pas lu, et le code `0`
  (« Codage ») n'a jamais été observé sur cette installation.

**Leçon générale retenue.** Quand deux documents nomment le même défaut avec deux numéros, le réflexe
utile n'est pas de choisir le document le plus officiel : c'est de chercher **qui écrit le numéro**.
Ici, l'appareil lui-même l'écrit — dans les pages web de son plugin, qui ne font que rejouer sa propre
liste. Deux numérotations parallèles ne sont pas une contradiction, c'est une erreur de lecture ; et
une note qui dit « non documenté » doit être relue avant d'être crue, parce que c'est souvent la note
qui est en retard, pas la documentation.



---

## 18. Le registre de la consigne : identification puis première écriture — 0.9.0 (19/10/2026)

**La question posée depuis le 15/10/2026.** Quel registre porte la consigne que l'utilisateur
change au boîtier, et accepte-t-il une écriture ? Le dossier laissait trois candidats et deux
inconnues : `.2[28]` (lu 18,0 °C, mais **calculé** par la régulation), `.3[1]` (lu `0`, pris
d'abord pour un registre non identifié puis requalifié « consigne externe » par Alexandre), et
`.2[21]` (« consigne température ambiante », libellé d'interface, valeur 200 = 20,0 °C).

**Méthode : la corrélation sur le geste réel, avant toute écriture.** Alexandre est descendu
monter la consigne d'un cran au boîtier, la surveillance en lecture seule tournant déjà sur les
trois tables SNMP. Résultat, à la seconde près :

| Registre | Avant | Après le geste | Verdict |
|---|---|---|---|
| `.3[1]` | 2 | **3** à 12:23:35 | c'est lui |
| `.2[28]` consigne retour calculée | 18,0 °C | 19,0 °C à 12:23:31 | suit, mais calculé |
| `.2[21]` « consigne ambiante » | 200 | **200, inchangé** | écarté |

`.2[21]` est donc un réglage que ce bouton-là ne touche pas — il est resté à 20,0 °C pendant
des jours. Et le libellé « Mode de fonctionnement » que le dictionnaire donnait à `.3[1]` venait
d'une page `j_*`, donc de l'espace d'adresses **J/L** : c'est le piège documentaire déjà identifié
au § 10, appliqué une fois de plus.

**Ce que le constructeur dit de ce registre, une fois qu'on sait où regarder.** L'interface web du
NWPM (`http/index/h_hkone.html`, paquets H13/Hx et H12/A149) contient le réglage du circuit 1 :

```html
var I1 = <%var(0,3,1)%>;          <!-- le registre -->
var I1New = I1 - 19;              <!-- le niveau affiché -->
<input type='range' min='-19' max='19' step='1' id='slider'>
<input name="?script:var(0,3,1,0,38)">   <!-- écriture, bornes officielles -->
```

Soit : **niveau = valeur − 19**, bornes **0…38**, pas de 1. La liste de points Dimplex 08/2023
nomme l'adresse H `5002` « Parallelverschiebung », R/W, bornes 0…38, avec l'énumération
`0: -19, 1: -18, … 19: 0` : même convention, en clair, dans une source indépendante.

**Ce que le régulateur a répondu, mesuré.** Huit valeurs écrites (0, 1, 3, 4, 6, 8, 10, 12) :
le registre miroir `.2[11]` vaut **exactement `10 × (valeur − 19)`** à chaque fois, soit le
niveau en dixièmes de kelvin. La consigne retour calculée `.2[28]` suit puis revient exactement
quand on restaure la valeur. Aucun défaut, aucun blocage, mode inchangé, compresseur non
touché. L'écriture est donc **acceptée, effective et réversible** — ce que le plan du 15/10
appelait « la seule inconnue fonctionnelle du projet » (§ 5.5 du plan HACS) est levé.

**Ce que l'écran affiche, et pourquoi ce n'est pas des °C.** Une barre de cases, 10 de chaque
côté du centre, chaque case valant 2 K : un cran = 1 K = une demi-case. Le minimum de la barre
(`0`) a été photographié le 16/10/2026, jour où le registre lisait `0`. D'où l'unité de
l'entité : **K**, un écart de courbe, pas une température absolue — la même confusion que celle
qui avait fait chercher une « consigne en °C » pendant quatre jours.

**Ce qui a été livré, et derrière quelle porte.** Une entité `number` « Décalage courbe de
chauffe », bornée **−19…+19 K**, pas de 1, qui écrit `niveau + 19` et publie la valeur **relue**
par le contrôleur (jamais celle demandée). Elle n'existe que si l'option `enable_writes` est
cochée ; l'écriture passe par la communauté RW, la lecture reste sur la RO. Voir § 6.

**Ce qui reste ouvert.**

- La borne haute réelle : `0…38` est la borne **de l'interface vendeur**, et le régulateur a
  accepté `12` sans broncher. Aucun test n'a été fait au-delà de `12`, par choix : une montée
  de 10 K sur une maison habitée n'est pas un test à faire pour le plaisir.
- Le devenir du réglage si quelqu'un touche le boîtier ensuite : la valeur est la même variable,
  donc l'entité doit suivre — mais cela n'a pas encore été observé sur un cycle complet.
- `.2[21]` et `.3[2]` (consigne fixe, lue `40`) restent en lecture : leur sémantique n'est pas
  établie, et un registre qu'on ne sait pas nommer ne s'écrit pas.

**Leçon générale.** Le registre cherché était celui qui **bouge quand l'utilisateur agit**, pas
celui dont le libellé ressemble le plus à « consigne » : trois sources documentaires
concordaient pour désigner `.2[21]`, et aucune ne parlait du bon registre. Le geste réel, horodaté,
tranche en une minute ce que quatre jours de documentation n'avaient pas tranché — et il ne coûte
aucune écriture.

---

## 19. L'automatisation « Dimplex Setpoint Integration » : réparée, puis bloquée par l'environnement — 19/10/2026

**Deux défauts, pas un.** L'automatisation créée en 2024 (`automation.dimplex_setpoint_integration`)
n'a jamais rien écrit, et pour deux raisons indépendantes :

1. **Payload cassé.** L'action passait `input: {"[object Object]": null}` — un objet là où la
   commande attend un entier. Aucun nombre n'atteignait `snmpset`.
2. **La commande n'existe pas dans Home Assistant.** Une fois le payload corrigé et l'automatisation
   déclenchée pour de vrai (3 exécutions : 16:38:06, 16:39:48, 16:40:35), le journal donne la cause :
   `FileNotFoundError: [Errno 2] No such file or directory: '/usr/bin/snmpset'`. HAOS n'embarque pas
   `snmpset` dans le conteneur Home Assistant, et `shell_command` ne peut donc pas le lancer. La
   lecture SNMP fonctionne parce qu'elle passe par `pysnmp` dans le cœur de HA, pas par la CLI.

**Ce qui a été corrigé sur l'instance, et vérifié.**

- La cible est la bonne : `.3[1].0`, le décalage parallèle de courbe identifié au § 18. Côté
  régulateur, `.2[11]` vaut bien `-160`, soit `10 × (3 − 19)`.
- Le payload est calculé : `raw = niveau + 19`, borné 0…38, avec une condition `numeric_state`
  qui refuse toute valeur hors −20…+20 K. Testé avec `ha_eval_template` : il rend `3` pour −16 K.
- Le helper `input_number.dimplex_input_setpoint` a été requalifié : il s'appelle maintenant
  « Décalage courbe de chauffe », va de **−19 à +19 K**, pas de 1, unité `K`. Il est calé sur la
  valeur réelle du régulateur (−16 K = brut 3). Avant, il allait de 0 à 28 °C et valait 9 :
  un curseur qui aurait envoyé `28`, soit +9 K.
- L'automatisation est **désactivée** et sa description porte le blocage, pour ne plus produire
  d'erreur à chaque mouvement du curseur.

**Aucune écriture réelle sur la pompe n'a été nécessaire.** Les trois déclenchements ont échoué
avant d'atteindre la carte ; le registre est resté à `3`, `.2[28]` à `180` (18,0 °C) et `.2[13]`
(état) à `0`. Rien à annuler.

**La réparation propre passe par 0.9.0.** L'entité `number` de l'intégration fait l'écriture en
`pysnmp` depuis l'intérieur de HA, relit la valeur et publie la valeur relue — là où l'automatisation
`shell_command` est structurellement incapable d'écrire. Mise en service : copier
`custom_components/carel_pcoweb` (0.9.0) sur l'instance, redémarrer, cocher `enable_writes`.
L'automatisation devient alors inutile et doit être supprimée plutôt que réparée.

**Leçon.** Une automatisation peut être « verte » (activée, sans erreur au repos) et morte depuis
deux ans. Le seul verdict qui compte est l'exécution réelle, avec le journal en face : ici, corriger
le template n'a fait que déplacer la panne d'un cran, et il a fallu la voir échouer pour découvrir
que le binaire n'existait pas.

### 19 bis. Mise en service réelle et écriture vérifiée — 19/10/2026, 18 h 20

**Ce qui était déjà vrai.** Les fichiers 0.9.0 étaient **déjà** sur l'instance
(`/config/custom_components/carel_pcoweb`, md5 identiques au dépôt), mais Home Assistant tournait
encore sur le module 0.8.0 chargé en mémoire : copier des fichiers ne recharge pas un module Python.
La preuve en une ligne : le schéma d'options servi par l'API ne listait que trois champs
(cadences + communauté), sans `enable_writes` ni `write_community`.

**Ce qui a été fait, dans l'ordre.**

1. Sauvegarde `/config/backup-carelpcoweb-20261019-1650.tar.gz` (intégration + automations.yaml +
   sensors.yaml + switch.yaml + configuration.yaml).
2. Redémarrage de Home Assistant Core (`ha core check` puis restart). Après redémarrage, le schéma
   d'options expose bien les cinq champs, dont `enable_writes`.
3. Option `enable_writes: true` posée par le flux d'options, communauté d'écriture `carel`.
4. L'entité est apparue : `number.carel_pcoweb_decalage_courbe_de_chauffe`, à `-16` — la valeur
   réelle du registre (brut `3`).

**Le test d'écriture, par l'entité et non par un outil externe.** `number.set_value(-15)` a fait
passer le registre de `3` à `4` et le miroir `.2[11]` de `-160` à `-150` ; `number.set_value(-16)`
les a ramenés à `3` et `-160`, `.2[28]` restant à `180` et l'état `.2[13]` à `0`. C'est la première
fois que la chaîne complète fonctionne depuis Home Assistant : entité → `pysnmp` → carte Carel →
relecture. Rien n'est resté décalé.

**Deux réserves à garder en tête.**

- Le service `number.set_value` répond `partial: true` (« state change could not be verified »)
  parce que l'entité publie la valeur au cycle de lecture suivant (30 s), pas dans la réponse au
  service. L'écriture est réelle ; c'est l'accusé de réception de HA qui est en avance sur la
  publication.
- Au démarrage, deux avertissements `blocking call to listdir/open` réapparaissent : c'est le
  premier `SnmpEngine()` du cycle de préparation, construit dans la boucle d'événements. Deux
  avertissements par démarrage, pas de rafale — à traiter séparément du présent sujet.

**Reste à faire.** Supprimer `automation.dimplex_setpoint_integration` et le helper
`input_number.dimplex_input_setpoint`, tous deux devenus redondants (l'automatisation est déjà
désactivée et ne peut pas fonctionner). Décision d'Alexandre.

**Suite du 19/10/2026, 19 h 10.** `automation.dimplex_setpoint_integration` a été **supprimée**
(accord d'Alexandre) : l'entité renvoie 404 et `automations.yaml` n'en garde aucune trace.
`number.carel_pcoweb_decalage_courbe_de_chauffe` reste la seule voie d'écriture, à `-16 K`, et le
registre est toujours cohérent (`.3[1]` = 3, `.2[11]` = -160).

Restes connus, non traités :

- `shell_command.snmp_set_integer` est **défini** dans `commands.yaml` et pointe vers
  `/usr/bin/snmpset`, absent du conteneur. Il ne sert plus à rien : à retirer.
- Le helper `input_number.dimplex_input_setpoint` fait doublon avec l'entité `number` (même
  sémantique, même valeur). Conservé par prudence ; à supprimer si Alexandre le confirme.
- Les deux avertissements `blocking call` restants au démarrage viennent de la plateforme SNMP du
  **cœur** de Home Assistant, donc des capteurs YAML hérités — pas de cette intégration. Ils
  disparaîtront avec le nettoyage du YAML (sujet § 8, à moitié fait).

### 19 ter. Nettoyage des restes — 19/10/2026, 20 h 10

Trois choses supprimées, une limite actée.

1. **`shell_command.snmp_set_integer`** : retiré de `commands.yaml`, et l'inclusion
   `shell_command: !include commands.yaml` commentée dans `configuration.yaml`. La commande pointait
   vers un binaire absent ; la garder n'aurait fait qu'entretenir la confusion.
2. **`sensor.dimplex_setpoint`** : c'était le capteur YAML témoin du registre `.3[1]`, doublon exact
   de l'entité `number`. Les deux cartes du tableau de bord `dashboard-chauffage` qui le lisaient
   (un `entities` et un `logbook`) pointent maintenant sur
   `number.carel_pcoweb_decalage_courbe_de_chauffe`, et l'inclusion `sensor: !include sensors.yaml`
   est commentée. Vérifié après écriture : aucune carte ne cite plus l'ancien identifiant.
3. **`input_number.dimplex_input_setpoint`** : supprimé. Plus aucun consommateur depuis la
   suppression de l'automatisation ; le garder aurait laissé deux curseurs pour un seul registre.

Sauvegardes sur l'instance : `configuration.yaml.bak-20261019-suppressions`, `sensors.yaml.bak-20261019`,
`commands.yaml.bak-20261019`. `ha core check` passe, Home Assistant redémarré, entrée `carel_pcoweb`
`loaded`, `number` à `-16`, les deux interrupteurs SNMP intacts.

**La limite, mesurée.** Après ce nettoyage il reste **deux avertissements `blocking call` au
démarrage**, et ils ne viennent plus de cette intégration : ils viennent de la plateforme `snmp` du
cœur de Home Assistant, donc des deux interrupteurs restés dans `switch.yaml` (`switch.dimplex_switch_auto`,
`switch.dimplex_switch_highpressure_reset`), qui écrivent encore sur le contrôleur. Les faire taire
demanderait de porter ces deux écritures dans l'intégration — un chantier, pas un nettoyage. Tant
qu'ils restent, Home Assistant chargera `__SNMPv2-MIB` dans la boucle une fois par démarrage.

## 20. `.2[7]` : publier un registre inexpliqué pour pouvoir le trancher — 0.9.5 (19/10/2026)

**Le constat.** Sur les 207 emplacements de la table analogique, les 80 libres et les 50 à zéro
ne disent rien. Restait **un seul emplacement qui porte une valeur vivante sans explication** :
`.2[7]`, lu à `181` (donc 18,1 °C) le 19/10/2026 à 22:17 UTC, quand la sonde extérieure `.2[27]`
lisait `92` (9,2 °C) et le départ `.2[31]` `198` (19,8 °C). Le dossier `chauffage-dimplex` le
classe « ≈ emplacement de température générique » : aucune source constructeur, aucune page du
plugin NWPM, aucune notice ne le nomme. `.2[44]` n'est pas dans ce cas : sa valeur `−49,4 °C` est
la signature d'une sonde non raccordée, comme `.2[30]`, `.2[33]`, `.2[36]` et `.2[41]`.

**La décision.** Le publier **sans le nommer**, à l'étage lent, sous
`sensor.carel_pcoweb_entree_analogique_7_sans_libelle` (le suffixe vient du libellé, comme pour
les entrées analogiques voisines). Ce n'est pas une identification, c'est une mise sous
observation : Home Assistant enregistre son historique à côté du compresseur (`binary_sensor`),
de la température extérieure et du départ, et c'est la corrélation sur un cycle réel qui tranchera.
Coût vérifié : un registre de plus dans le GET groupé de 5 min, donc **les trois requêtes par
minute restent inchangées** ; la carte n'est pas sollicitée davantage.

**Ce que la version ne fait pas, volontairement.**

* elle ne devine pas de libellé : le nom reste « sans libellé », et un test refuse qu'on y
  glisse une sémantique avant la mesure ;
* elle n'ajoute rien pour `.1[78]`, `.1[172]`, `.1[192]` : ces trois digitaux valent `1` et
  ressemblent à des drapeaux d'option internes, sans usage de diagnostic ;
* elle laisse `.2[8]`, `.2[25]`, `.2[26]` en place comme avant (tous à zéro).

**Comment la question se fermera.** Trois issues possibles, dans l'ordre de probabilité :
la valeur suit la température extérieure (c'est alors un doublon de sonde, à exclure) ; elle
suit le départ ou le retour (c'est une température de circuit secondaire) ; elle décroche
franchement au démarrage du compresseur et pendant le dégivrage (c'est alors le côté source,
entre détente et évaporateur). Aucune de ces trois lectures n'est acquise aujourd'hui : seule
la corrélation datée la donnera, et c'est elle qui justifiera un nom — pas l'inverse.

---

## 21. Les deux interrupteurs YAML passent dans l'intégration — 0.10.0 (20/10/2026)

**Ce qui existait vraiment.** `/config/switch.yaml` contenait deux `switch` `platform: snmp`
qui écrivaient déjà sur le contrôleur, avec la communauté RW `carel` :

| Entité | Registre | `payload_on` | `payload_off` | Sens |
|---|---|---|---|---|
| `switch.dimplex_switch_auto` | `…9839.2.1.3.6.0` (`.3[6]`) | `1` | `0` | direct : `1` = mode Auto |
| `switch.dimplex_switch_highpressure_reset` | `…9839.2.1.1.79.0` (`.1[79]`) | `0` | `1` | **inversé** : « allumé » = `0` |

Relevé sur l'instance le 20/10/2026, et valeurs confirmées en lecture sur la carte :
`.3[6]` = `1` (Auto) et `.1[79]` = `0` (repos). C'est ce dispositif qui permettait de changer
l'état à distance ; il ne dépendait pas du `shell_command` mort de la 0.9.0, mais de la
plateforme `snmp` du cœur de Home Assistant — celle qui chargeait `__SNMPv2-MIB` dans la
boucle d'événements au démarrage.

**Le portage, à comportement identique.** Une plateforme `switch` générée depuis une table
`SWITCHES` de `const.py`, avec les mêmes OID, les mêmes valeurs brutes et la même inversion
pour le reset HP. Trois décisions méritent d'être gardées :

1. **Les commutateurs ne sont pas dans `VARIABLES`.** Ce ne sont pas des grandeurs à
   cataloguer, et leurs registres sont **déjà lus** par `mode` (`.3[6]`, étage rapide) et
   `digital_79` (`.1[79]`, étage lent). Les y ajouter aurait dupliqué deux OID et cassé le
   test d'unicité — qui a raison : on n'interroge pas deux fois la carte pour la même valeur.
   Coût du portage : **zéro requête supplémentaire**.
2. **Les `entity_id` du YAML sont réattribués.** `switch.dimplex_switch_auto` et
   `switch.dimplex_switch_highpressure_reset` sont posés à la construction de l'entité. Sans
   cela, le préfixe d'appareil aurait donné `switch.carel_pcoweb_*`, les deux cartes du
   tableau de bord et l'automatisation « Alarme HP Dimplex » (`switch.turn_off`) auraient
   cassé silencieusement.
3. **L'inversion du reset HP est conservée, pas « corrigée ».** `turn_on` écrit `0`,
   `turn_off` écrit `1`. C'est la convention du YAML d'origine, et c'est `switch.turn_off`
   que l'automatisation HP utilise pour déclencher le reset. La corriger aurait inversé
   l'effet de l'automatisation. Le modèle reste discutable — un `button` serait plus juste
   qu'un interrupteur pour une impulsion — mais changer de modèle demande de changer
   l'automatisation et la carte, donc c'est une décision séparée.

**Ce que la plateforme garantit.** Même porte que `number` (`enable_writes`), même communauté
RW explicite, même verrou de client : une écriture ne croise jamais une scrutation. La valeur
**renvoyée** par la carte est comparée à celle envoyée, puis publiée immédiatement en attendant
la scrutation ; si la carte répond autre chose, l'entité lève et ne prétend pas avoir commuté.

**Mise en service (20/10/2026, 9 h 30).** Les deux `switch` YAML occupaient les `entity_id` :
tant qu'ils vivaient, l'intégration n'aurait pas pu les reprendre. Le basculement a donc été
fait en une passe, avec accord d'Alexandre :

1. sauvegardes sur l'instance : `/config/switch.yaml.bak-20261020` et
   `/config/configuration.yaml.bak-20261020-switch` ;
2. `switch.yaml` entièrement commenté (avec la procédure de rollback en tête) et
   `# switch: !include switch.yaml` commenté dans `configuration.yaml` — même traitement que
   `sensors.yaml` et `commands.yaml` la veille ;
3. fichiers 0.10.0 copiés dans `/config/custom_components/carel_pcoweb` (dont `switch.py`),
   `ha core check` **passe**, puis redémarrage de Home Assistant Core (2026.10.2).

**Vérifié après redémarrage, par l'API REST de Home Assistant :**

* `switch.dimplex_switch_auto` = `on`, `switch.dimplex_switch_highpressure_reset` = `on` —
  les deux **sous leurs `entity_id` d'origine**, aucun `_2` créé ;
* le registre d'entités les porte bien en `unique_id`
  `01M508AHKZB76N6B0MX73GCJJP_auto_mode` et `…_highpressure_reset`, plateforme
  `carel_pcoweb` ;
* `sensor.carel_pcoweb_mode_de_fonctionnement` = `Automatique` et
  `number.carel_pcoweb_decalage_courbe_de_chauffe` = `-16` : aucune régression sur les
  plateformes existantes ;
* `automation.alarme_hp_dimplex` toujours active, et son `switch.turn_off` pointe toujours
  sur `switch.dimplex_switch_highpressure_reset` — donc sur la nouvelle entité ;
* plus aucun avertissement `blocking call` au démarrage : le chargement de `__SNMPv2-MIB`
  par la plateforme `snmp` du cœur a disparu avec les deux switches YAML.

Aucune écriture n'a été envoyée au contrôleur pendant ce basculement : les états publiés sont
ceux des registres lus (`.3[6]` = 1, `.1[79]` = 0). Le premier `turn_on`/`turn_off` réel reste
à faire par Alexandre, quand il veut.

**Rollback.** Restaurer `switch.yaml` et `configuration.yaml`, remettre l'ancienne version de
l'intégration (0.9.5) dans `/config/custom_components/carel_pcoweb`, redémarrer.

---

## 22. Le reset HP devient un bouton à impulsion — 0.11.0 (20/10/2026)

**Le défaut du modèle précédent.** Le portage 0.10.0 avait reproduit fidèlement le YAML :
`payload_on: 0`, `payload_off: 1`, donc `switch.turn_off` écrivait `1` sur `.1[79]` et
**rien ne remettait jamais `0`**. Le registre restait dans l'état « ordre actif » jusqu'à une
action ultérieure. Un interrupteur convient à un niveau maintenu ; un ordre de réinitialisation
est une impulsion.

**Ce qui est livré.**

* Nouvelle plateforme `button`, table `BUTTONS` dans `const.py` : un appui écrit la valeur active
  `1`, attend `PULSE_SECONDS` (1 s), puis écrit la valeur de repos `0`.
* Les deux écritures sont vérifiées sur la valeur **renvoyée** par la carte. Si la remise au
  repos échoue, l'entité lève et le message dit que le registre est resté sur la valeur active.
* Même porte que `number`/`switch` (`enable_writes`), même communauté RW, même verrou client.
  Aucune lecture supplémentaire : `.1[79]` est déjà lu par `digital_79`.
* Le commutateur Auto est inchangé (même `entity_id`, mêmes valeurs).

**Ce qui change hors de l'intégration, et pourquoi.** Un bouton ne peut pas reprendre
`switch.dimplex_switch_highpressure_reset`. Deux consommateurs existaient, tous deux mis à jour
dans la même passe :

1. `automation.alarme_hp_dimplex` : `switch.turn_off` → `button.press` sur
   `button.carel_pcoweb_reinitialisation_haute_pression` ; le délai de 16 h, la condition
   « pompe M13 en marche » et l'incrément du compteur sont inchangés ;
2. `dashboard-chauffage` : le badge « Reset HP » pointe sur le bouton ; l'entrée « Reset HP »
   a été retirée du graphique d'historique (un bouton n'a pas d'état à tracer — la carte
   « Défaut HP » reste dans le même graphique).

**Ce qui reste non vérifié, et qui doit être dit.**

* Le registre `.1[79]` est un emplacement **hors bornes** de la liste de points Dimplex :
  aucune source constructeur ne le nomme. Le geste reproduit ce que faisait l'automatisation
  historique (écrire `1`), en ajoutant la remise à `0` qui manquait — rien de plus.
* `PULSE_SECONDS = 1 s` n'est **pas** une valeur constructeur. Elle couvre plusieurs cycles du
  programme pCO, ce qui suffit si le déclenchement est sur niveau ; elle est inutile s'il est
  sur front. Un essai réel, seul, dira si un cycle est manqué ; c'est la seule valeur à ajuster.
* Aucun appui réel n'a été envoyé au contrôleur pendant la mise en service : le bouton est
  créé, son état est `unknown`, l'automatisation est câblée. Le premier appui reste à faire.

**Mise en service et vérifications (20/10/2026, 9 h 50).**

* Sauvegarde `/config/backup-carelpcoweb-20261020-0910.tar.gz` (intégration + `automations.yaml`
  + `.storage/lovelace.dashboard_chauffage`) ;
* fichiers 0.11.0 copiés, `ha core check` passe, HA Core redémarré ;
* vérifié par l'API REST : `button.carel_pcoweb_reinitialisation_haute_pression` existe
  (`unknown`), `switch.dimplex_switch_auto` toujours `on`, `number` toujours `-16`,
  `sensor.carel_pcoweb_mode_de_fonctionnement` toujours `Automatique` ;
* `automations.yaml` ne contient plus aucune référence à l'ancien switch, et pointe sur
  `button.press` ; le tableau de bord ne cite plus que le bouton ;
* l'ancienne entité `switch.dimplex_switch_highpressure_reset` a été retirée du registre
  (elle apparaît désormais dans `deleted_entities`, donc récupérable depuis l'interface) ;
  aucune entité `unavailable` ne subsiste ;
* journal : aucun avertissement `blocking call`, aucune erreur `carel_pcoweb`.

**Rollback.** Restaurer l'archive ci-dessus, remettre l'intégration 0.9.5/0.10.0, redémarrer.

---

## 23. Le mode de fonctionnement passe en sélecteur — 0.12.0 (22/10/2026)

**La demande.** « Dans le plugin Carel je ne vois pas de moyen de changer le mode de la PAC,
c'est implémentable ? » Constat exact : l'intégration publiait le mode en **capteur**
(`sensor.carel_pcoweb_mode_de_fonctionnement`, cinq valeurs) et ne le **commandait** que par
`switch.dimplex_switch_auto` — un booléen, donc Auto (`1`) ou Été (`0`), rien d'autre.
Vacances, Fête et 2e générateur n'avaient aucun chemin depuis Home Assistant.

**Ce qui autorise l'écriture.** Le registre `.3[6]` est déjà écrit par le `switch` depuis la
0.10.0 ; la question n'était donc pas « peut-on écrire ? » mais « quels codes ? ». La liste de
points Glen Dimplex 08/2023 donne la réponse pour l'adresse H : `3,6` = `BA_aktiv`,
« Betriebsmodus », **rw = 3 (lecture/écriture), bornes 0…6**. C'est la même source que celle
qui a nommé les autres registres, et elle est cohérente avec le comportement observé
(`1` = Auto).

**Décisions.**

1. **Nouvelle plateforme `select`**, un seul membre : `operating_mode`. Comme les
   commutateurs et le bouton, il n'entre pas dans `VARIABLES` — ce n'est pas une grandeur à
   cataloguer, et son registre est déjà lu par le capteur `mode`. Coût : **zéro requête
   supplémentaire**.
2. **Une seule table de libellés.** `MODE_ENUMS` sert au capteur *et* au sélecteur, et le
   test vérifie l'identité de l'objet (`is`), pas seulement l'égalité. Deux copies auraient
   fini par diverger, et l'utilisateur aurait vu deux sens pour un même code.
3. **Clé distincte du capteur** (`operating_mode` et non `mode`) : deux entités de domaines
   différents ne peuvent pas porter le même identifiant unique, et `entity_id` identiques
   dans deux domaines seraient confondus à la lecture du tableau de bord.
4. **Un code non catalogué rend « inconnu ».** Le refroidissement (sixième mode de la
   notice) n'est pas inscrit : il demande un régulateur de rafraîchissement absent, et son
   code n'a jamais été observé. Le sélecteur affiche donc `unknown` si la carte s'y trouve,
   plutôt qu'un libellé deviné. `select_raw` refuse symétriquement tout libellé absent de la
   table : aucun code non observé ne part vers le régulateur.
5. **Le commutateur Auto reste.** Il écrit le même registre, mais des tableaux de bord et
   l'automatisation « Alarme HP Dimplex » le citent, et il publie la même valeur lue. Le
   sélecteur est la commande de référence ; l'interrupteur ne sait dire que deux des cinq
   modes. Le retirer serait une décision séparée, avec migration des cartes.

**Ce qui reste à confirmer — et comment.** Seul `1` = Automatique est *mesuré* (écran
« Réglages > Mode de fonct. » photographié le 16/10/2026, registre lu au même instant). Les
codes `0`, `2`, `3` et `4` sont ceux exposés jusqu'ici, sans observation directe ; la liste
de points borne seulement la plage. Protocole de vérification, un mode à la fois, chauffage
en marche normale :

1. choisir un mode dans le sélecteur, puis relire `sensor.carel_pcoweb_mode_de_fonctionnement`
   (il doit afficher le même libellé — deux entités, une seule lecture) ;
2. regarder l'écran mural « Réglages > Mode de fonct. » **au même instant** : c'est lui qui
   tranche le libellé, pas la table ;
3. revenir en Automatique, et vérifier que le registre repasse à `1`.

Tant que ce protocole n'a pas été fait pour `2`, `3` et `4`, leurs libellés restent une
reprise de la documentation, pas une mesure — et c'est écrit dans `const.py`.

**Rollback.** Aucun registre n'est modifié par le déploiement : la 0.12.0 ajoute une entité.
Revenir à la 0.11.0 (fichiers + redémarrage) suffit ; le sélecteur disparaît, le mode courant
reste celui du régulateur.
