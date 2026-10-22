# Journal des changements

## 0.12.0 — 2026-10-22

**Le mode de fonctionnement devient un sélecteur, pas seulement Auto/arrêt.**

- Nouvelle plateforme `select`, entité `select.carel_pcoweb_mode_de_fonctionnement` :
  cinq choix — Été, Automatique, Vacances, Fête, 2e générateur de chaleur. Elle écrit
  `…9839.2.1.3.6.0` (`.3[6]`), le registre que la liste de points Dimplex 08/2023 nomme
  `BA_aktiv` (« Betriebsmodus »), **R/W, bornes 0…6** — jusqu'ici seul le couple
  Auto (`1`) / arrêt (`0`) était atteignable, par `switch.dimplex_switch_auto`.
- Aucune requête supplémentaire : le registre est déjà lu par le capteur `mode` (étage
  rapide). Les options du sélecteur sont tirées de la **table du capteur** ; les deux
  entités ne peuvent donc pas diverger sur le sens d'un code.
- Garde-fous identiques aux autres écritures : porte `enable_writes`, communauté RW
  distincte, verrou partagé, valeur **renvoyée** par la carte comparée à la demande, puis
  relue par la scrutation. Une option absente de la table est refusée **avant** tout envoi.
- Un code non catalogué (le refroidissement) laisse le sélecteur « inconnu » au lieu de
  fabriquer un libellé.
- `switch.dimplex_switch_auto` est conservé tel quel : il écrit le même registre, les deux
  entités lisent la même valeur, et les tableaux de bord existants continuent de marcher.
  Le sélecteur est la commande de référence.
- Tests : 52, dont sept nouveaux sur la plateforme `select` (porte fermée, options,
  écriture du code avec la communauté RW, option inconnue refusée, réponse différente,
  code non catalogué).

## 0.11.0 — 2026-10-20

**Le reset haute pression devient un bouton, pas un interrupteur.**

- Le reset HP quitte la plateforme `switch` : nouvelle plateforme `button`, entité
  `button.carel_pcoweb_reinitialisation_haute_pression`. Un appui écrit la valeur active (`1`)
  sur `…9839.2.1.1.79.0`, attend `PULSE_SECONDS` (1 s), puis remet la valeur de repos (`0`).
  L'ancien interrupteur YAML, lui, laissait `1` écrit indéfiniment.
- Les deux écritures sont vérifiées sur la valeur **renvoyée** par la carte. Si la remise au
  repos échoue, l'entité lève et dit explicitement que le registre est resté sur la valeur
  active — pas de silence sur un ordre à moitié appliqué.
- Conséquence assumée : un bouton ne peut pas reprendre `switch.dimplex_switch_highpressure_reset`.
  L'automatisation « Alarme HP Dimplex » passe de `switch.turn_off` à `button.press`, et la
  carte du tableau de bord pointe sur le bouton.
- Le commutateur Auto est inchangé et garde son `entity_id`.
- Tests : 45, dont quatre qui exercent la plateforme `button` sur un client factice (porte
  fermée, impulsion 1 → 0, remise au repos ratée, communauté RW).

## 0.10.0 — 2026-10-20

**Les deux interrupteurs SNMP de `switch.yaml` passent dans l'intégration.**

- Nouvelles entités `switch.dimplex_switch_auto` (`…9839.2.1.3.6.0`, `1` = Auto, `0` = arrêt)
  et `switch.dimplex_switch_highpressure_reset` (`…9839.2.1.1.79.0`, sens **inversé** :
  `turn_on` écrit `0`, `turn_off` écrit `1`). Mêmes OID, mêmes valeurs brutes, même
  `entity_id` que le YAML d'origine — donc mêmes cartes et même automatisation HP, sans
  modification.
- Ces deux registres sont **déjà lus** par les capteurs `mode` et `digital_79` : la plateforme
  `switch` ne coûte **aucune requête supplémentaire** par cycle.
- Même porte d'écriture que `number` (`enable_writes`), même communauté RW distincte, même
  verrou de client. La valeur renvoyée par la carte est comparée à celle envoyée puis publiée
  en attendant la scrutation ; un refus lève au lieu de faire semblant.
- Tests : 41, dont trois qui verrouillent les OID, les valeurs brutes, l'inversion du reset HP,
  la réattribution des `entity_id` et l'absence de lecture supplémentaire, et quatre qui
  exercent la plateforme `switch` sur un client SNMP factice (porte fermée, écritures,
  communauté RW, refus déguisé).

## 0.9.5 — 2026-10-19

**`.2[7]`, dernier registre analogique inexpliqué, devient observable.**

- La variable `analog_7` entre dans l'étage lent : `sensor.carel_pcoweb_entree_analogique_7_sans_libelle`,
  en dixièmes, sans nom inventé (« Entrée analogique 7 (sans libellé) »). Coût : un registre de
  plus dans le GET groupé de 5 min, donc **aucune requête supplémentaire par minute**.
- **Pourquoi ce registre.** C'est le seul emplacement analogique qui porte encore une valeur
  vivante sans explication : `18,1 °C` au relevé du 19/10/2026 à 22:17 UTC, quand la sonde
  extérieure lisait `9,2 °C` et le départ `19,8 °C`. Ni la liste de points 08/2023, ni les pages
  du plugin NWPM, ni les notices ne le nomment ; le dossier `chauffage-dimplex` le classe
  « ≈ emplacement de température générique ». Publié dans Home Assistant, son historique se
  compare aux températures déjà nommées et au compresseur, ce qui tranche par corrélation sur
  un cycle réel (démarrage, dégivrage, ECS) sans rien écrire sur le contrôleur.
- Ce que la version ne fait pas : elle ne nomme pas le registre, et elle n'ajoute aucune entité
  pour `.2[44]` (sonde non raccordée, `−49,4 °C`), ni pour `.1[78]`, `.1[172]`, `.1[192]`.
- Tests : 34, dont un qui verrouille l'OID, l'étage lent, l'échelle et le refus d'un libellé
  inventé.

## 0.9.4 — 2026-10-19

**`.2[11]` cesse d'être « sans libellé » : c'est le miroir du décalage de courbe.**

- La variable `analog_11` devient `curve_shift_mirror` (« Miroir du décalage de courbe »),
  avec l'unité **K**. Sa valeur est mesurée sur le régulateur : `10 × (décalage − 19)`, soit
  le réglage en dixièmes de kelvin — la même convention que le registre écrivable `.3[1]`,
  vérifiée sur huit valeurs le même jour (§ 18 de `DECISIONS.md`).
- **Migration déclarée** dans `RENAMED_KEYS` : l'entité existante garde son `entity_id`
  (`sensor.carel_pcoweb_entree_analogique_11`) et donc son historique ; seule sa clé interne
  et son nom changent. Sans cette reprise, l'ancienne entité serait devenue orpheline et une
  seconde aurait été créée à côté.
- L'étage de scrutation ne change pas (étage lent) : ce n'est pas une valeur vivante, et le
  nombre de registres lus par cycle reste identique.
- Tests : 33, dont un qui vérifie que la migration est bien déclarée et que l'unité est le
  kelvin.

## 0.9.3 — 2026-10-19

**L'entité de réglage affiche la valeur prise par le régulateur dans la seconde, pas au cycle suivant.**

- La 0.9.2 avait remplacé `async_request_refresh()` par `async_refresh()` en croyant
  supprimer le délai d'affichage. **Mesure du même jour : ça ne suffit pas.** Après une
  écriture acceptée (registre `4`, miroir `−150`), l'entité est restée sur `−16` et ne s'est
  alignée qu'au cycle de scrutation suivant (20:39:37 pour une écriture à 18:39:07 UTC), soit
  jusqu'à 30 s pendant lesquelles l'interface semble revenir en arrière.
- Correctif réel : l'entité publie immédiatement la valeur **que le contrôleur a renvoyée**
  dans sa réponse d'écriture (`_pending`), et la conserve jusqu'à ce que la scrutation la
  confirme. Ce n'est jamais la valeur demandée : si la carte répond autre chose, c'est la
  réponse qui est affichée, et si la scrutation annonce encore autre chose plus tard, c'est
  elle qui gagne — la carte reste la seule autorité.
- Tests : 33, inchangés (le comportement vit dans la couche Home Assistant).

## 0.9.2 — 2026-10-19

**L'entité de réglage affiche la valeur écrite tout de suite, pas 30 s plus tard.**

- `async_set_native_value` relisait la carte avec `async_request_refresh()`, qui passe
  par le *debounce* du coordinateur : l'entité gardait donc l'ancienne valeur jusqu'au
  cycle de scrutation suivant. Mesuré le 19/10/2026 sur l'instance : écriture de `−15`
  acceptée par le régulateur (registre `4`, miroir `−150`), mais entité encore à `−16`
  pendant 30 s — l'interface semblait revenir en arrière alors que la carte avait pris
  la valeur. Remplacé par `async_refresh()`, qui relance la lecture immédiatement.
- Les tests ne changent pas (33) : ce comportement est dans la couche Home Assistant,
  pas dans la logique pure.

## 0.9.1 — 2026-10-19

**Plus aucune lecture de MIB dans la boucle d'événements, même au premier ordre.**

- Le moteur SNMP était déjà construit dans un thread, mais pysnmp résout les
  varbinds au premier `get_cmd` et charge à ce moment-là `PYSNMP-SOURCE-MIB`,
  `PYSNMP-MIB` et `SNMPv2-TM` : 6 `listdir` + 3 `open` **dans la boucle**, que
  Home Assistant signalait par deux avertissements `Detected blocking call` à
  chaque démarrage. Ces MIB sont désormais préchargées par `build_engine()`,
  appelé lui aussi dans un thread. Mesure : 6/3 avant, **0/0** après ; les
  cycles suivants étaient déjà à zéro.
- Tests : 33 (un test de plus, qui vérifie le préchargement).

## 0.8.0 — 2026-10-19

**Les deux codes qui restaient ouverts sont tranchés : la mémoire des alarmes se
décode, et l'état `10` se lit avec le registre des blocages.**

- **Le sixième emplacement d'une mémoire d'alarmes est enfin nommé.** Il valait
  `6` face à un écran qui affichait « Haute pression », alors que la table des
  défauts place « Hochdruck » à `17` — l'écart laissé ouvert le 16/10/2026. La
  réponse était dans les pages du plugin NWPM du régulateur : `h_history.html`
  **décode lui-même** `var(0,2,78)` et `var(0,2,84)` avec une **liste d'alarmes
  propre**, où « Haute pression » vaut `6`. Ce ne sont pas deux tables
  contradictoires mais **deux numérotations parallèles** : le registre des défauts
  `.2[13]` et la liste d'alarmes de la mémoire. La liste est transcrite dans
  `const.py` (`ALARM_MEMORY_CODES`, `0…20`), identique dans les trois paquets du
  plugin (2013, 2021).
- **Le capteur de mémoire d'alarmes passe de `· code 6` à `· Haute pression
  (code 6)`** : le nom est publié, **le code brut reste visible**, et un code
  absent de la liste reste brut (`· code 42`) — la phrase n'invente pas de nom.
- **L'état `10` était documenté depuis le début.** La page décode `.2[14]` = `10`
  en « Sperre » et la cause se lit dans `.2[94]` (`Wärmepumpe Sperre`). Sur les
  23 occurrences relevées du 16 au 18/10/2026, **deux** portaient `7` (EVU/EJP)
  avec l'entrée de blocage active — cause vérifiée — et **vingt et une** portaient
  `0`, machine tenue à l'arrêt sans blocage nommé : ce dernier cas reste ouvert
  et est écrit comme tel.
- **La table des défauts `.2[13]` est complétée de quatre valeurs** que seule la
  page du plugin nomme (`18` blocage par entrée digitale, `21`/`22` régulateur 2,
  `30` extension E/S) ; les deux états `1` et `2` qu'elle nomme aussi restent
  dehors, ce ne sont pas des défauts.
- **Un libellé trompeur corrigé dans la veille** `chauffage-hp-monitor` : elle
  présentait `6` comme « antigel (champ observé dans la mémoire d'alarmes) »,
  alors que `6` est l'antigel **du registre des défauts** — la mémoire lit l'autre
  liste.
- Tests : **31** (au lieu de 29). **Aucune écriture** sur le contrôleur : la
  nouvelle table vient de documents déjà présents, et les relevés cités sont des
  lectures SNMP.
- **Déployée sur l'instance le 19/10/2026 et vérifiée en direct** : copie SSH dans
  `/config/custom_components/carel_pcoweb` (sauvegarde `carel_pcoweb-0.7.0-20261019`
  hors de `custom_components/`, 14 fichiers comparés par `md5sum`), puis
  redémarrage. Après redémarrage : **45 entités, aucune `unavailable`**, un
  capteur de l'étage rapide daté de moins d'une minute, et la mémoire d'alarmes
  qui sort enfin en clair — `19/10/26 11:47 · Haute pression (code 6)`. Le
  tableau de bord `dashboard-chauffage` reçoit une carte **« Erreurs (en clair) »**
  (état, défaut, blocage, et les deux mémoires).
  Un fichier périmé vivait sur l'instance et pas dans le dépôt
  (`translations/strings.json`, du 15/10) : il a été sorti dans les sauvegardes,
  pour que l'arborescence déployée soit exactement celle du dépôt.

## 0.7.0 — 2026-10-17

**Le contrôleur porte un nom : Carel pCO3. Et l'entrée des pressostats est
décrite par son constructeur.**

- **Le régulateur est un Carel pCO3**, et ce n'est plus une déduction seule : la
  documentation Carel du pCO3 publie **le bornier J8 tel que l'annexe A-XII du
  manuel WPM l'imprime pour cette machine** — `J8-1 ID13H`, `J8-2 ID13`,
  `J8-3 IDC13`, `J8-4 ID14`, `J8-5 ID14H`. Deux sources indépendantes se
  rejoignent sur le bornier des deux pressostats. Le brochage est repris dans
  `const.py` (`J8_PINOUT`) et fixé par un test. À distinguer : ce que l'on
  interroge en SNMP est la **carte réseau pCOWeb** posée sur le pCO3.
- **Ce que la documentation Carel décide pour la lecture** : les entrées
  numériques sont opto-isolées ; `J8` et `J19` sont en **catégorie III 230 Vac**,
  `J5`/`J7`/`J20` en **catégorie I 24 Vac/Vdc** ; `ID13` et `ID14` **partagent le
  commun `IDC13`**, donc les deux voies sont forcément à la même tension.
- **La conséquence est écrite noir sur blanc dans le code** : un faux contact
  dans la boucle et une entrée dégradée produisent **le même symptôme** dans les
  deux entités de pressostat. L'intégration publie l'état du régulateur ; elle
  ne dit pas laquelle des deux causes est la bonne.
- **Une limite de l'intégration, nommée au lieu d'être laissée implicite** :
  le pCO3 ne détecte pas une impulsion plus courte que **400 ms** sur un contact
  fermé (200 ms sur un contact ouvert). L'étage `fast` (30 s par défaut) publie
  un état, jamais des impulsions : il ne verra pas un défaut de cet ordre. Une
  veille dédiée est l'instrument qu'il faut pour ça — l'intégration ne prétend
  pas le remplacer.
- **La procédure d'usine Dimplex entre dans le README** : la mesure au bornier
  J8 (commun ↔ entrée 24 V, seuil constructeur **20 V AC**) et le « Service Kit
  J8 » (2 × 47 nF classe X2, 275 V AC) qui compense une entrée haute impédance
  vieillissante. La perturbation électromagnétique que Carel demande d'éviter
  (éloigner les câbles d'entrée des câbles de puissance) est citée à sa source,
  pas supposée.
- **Aucun registre ajouté, aucune écriture.** Cette version n'ajoute pas
  d'entité : elle documente du matériel, avec des sources vérifiables.
- Tests : 29.

## 0.6.0 — 2026-10-16

**Le niveau professionnel de l'afficheur, deux réglages confirmés, et une corrélation horodatée.**

- **Deux capteurs ajoutés.**
  - « Hystérésis consigne retour circuit 1 » (`…2.22.0`, en kelvins). L'écran
    *Réglages > Hysteresis circ.1 > Temp. consig. ret.* affiche `2.0 K` ; le registre lit `20` au
    même instant. La liste de points 08/2023 borne ce réglage à 5…50, donc en dixièmes de kelvin :
    trois sources concordantes.
  - « Optimisation pompe de chauffage » (`…1.106.0`, *activée* / *désactivée*). L'écran
    *Réglages > Optim. Installation > Pompe chauffage* répond `Non` ; le registre lit `1`, ce qui
    correspond au `1 = Nein` du libellé. **Preuve plus faible que la précédente** : ce libellé vient
    d'un relevé de voisinage de ligne, pas d'une source constructeur directe. C'est écrit dans le
    code et dans `DECISIONS.md` § 15.
- **Les menus de l'afficheur sont désormais numérotés et complets** : `1 REGLAGES`,
  `2 CARACT.EXPLOIT`, `3 HISTORIQUE`, `4 SORTIES`, `5 ENTREES`, `6 FONC. SPECIALE`, `7 MODEM`. La
  notice décrivait les quatre derniers sans jamais donner leur numéro.
- **Le sens de commutation des entrées est vérifié, plus déduit.** Les 78 photos du 16/10/2026 portent
  leur heure de prise, et le service de veille lisait le contrôleur toutes les 10 s à ce moment-là :
  chaque écran a donc été rapproché de l'échantillon le plus proche (écart ≤ 3 s). **Vingt écrans sur
  vingt concordent** — « Contact fermé » = `0`, « Contact ouvert » = `1`, « Arrêt » = `0`,
  « Marche » = `1`. Cela confirme `on_values` sur les entrées, et notamment que `.1[55]` (fin de
  dégivrage) est à `1` quand le dégivrage n'est pas terminé.
- **Un faux désaccord levé.** Un relevé du soir donnait `.1[56]` (blocage distributeur) à `1` alors
  que l'écran de 15:02 disait « Contact fermé ». Il n'y avait pas de contradiction : à l'instant de
  la photo le registre valait bien `0`, et l'entrée a changé d'état plus tard. **Comparer deux
  instants différents fabrique de fausses contradictions** : la règle est maintenant de corréler à
  l'instant, pas à la journée.
- **Télédiagnostic relevé** : le menu `MODEM` est renseigné sur cette installation (adresse `001`,
  code `1234`, 19200 bauds, tonalité). La notice § 9 prévoit exactement cette adresse et cette plage
  de code : le raccordement à distance est **armé** et permet de lire la mémoire de défauts sans se
  déplacer. Noté dans le README.
- **Documentation** : les libellés français que l'afficheur écrit en face des entrées et des sorties
  (`Melangeur ouvert/ferme`, `Pompe supplément.`, `2e generat. chal.`, `Protection moteur`,
  `Blocage distrib.`, `Contact ext. bloque`…) sont consignés dans `const.py`, au-dessus des variables
  concernées.
- Tests : 28.

## 0.5.1 — 2026-10-16

**Les notices de l'appareil deviennent une source : libellés du mode de fonctionnement et accès aux
menus de l'afficheur.**

- **Une troisième source entre dans la liste** : les deux notices constructeur de l'appareil — le
  manuel d'utilisation « WärmepumpenManager » et les instructions de montage et de mise en service —
  qui documentent l'afficheur mural N14 de cette installation. Elles rejoignent la liste de points
  08/2023 et les pages du plugin NWPM, et leurs numéros de chapitre sont cités là où elles tranchent.
- **Mode de fonctionnement** : les cinq libellés passent à la lettre de la notice (§ 5) — *Été,
  Automatique, Vacances, Fête, 2e générateur de chaleur* — au lieu des mots anglais. Les codes sont
  inchangés : le seul ancrage mesuré reste l'écran « Réglages > Mode de fonct. » qui affichait
  « Auto » le 16/10/2026 alors que le registre valait 1. Le **sixième mode** annoncé par la notice
  (Refroidissement) n'est pas inscrit : il ne s'active qu'avec un régulateur de rafraîchissement
  absent ici, et son code n'a jamais été observé. Un test empêche qu'on l'ajoute à l'estime.
- **Mémoire des alarmes** : sa source documentaire est citée (manuel § 8.3 : « dernier » et
  « avant-dernier dysfonctionnement avec date, heure et cause »). Le sixième champ est donc bien la
  cause — il reste brut, l'accord entre les deux tables de défauts n'étant toujours pas tranché.
- **README** : deux sections ajoutées — comment atteindre les trois niveaux de menu de l'afficheur,
  et ce que le constructeur ne fournit plus (réponse écrite du 16/10/2026 : plus aucun fichier pour
  la carte NWPM, mise à jour du régulateur citée en « L20.7 » sans rapport avec la lignée H).
- Tests : 27.

## 0.5.0 — 2026-10-16

**L'afficheur mural devient une source : la mémoire des alarmes est lue par SNMP.**

- **Deux capteurs ajoutés** — « Mémoire alarmes n°1 » et « Mémoire alarmes n°2 ». Chaque
  mémoire occupe six emplacements consécutifs de la table analogique (`.2[73..78]` et
  `.2[79..84]`), assemblés en une phrase `JJ/MM/AA HH:MM · code N`. L'écran
  *Historique > Mém. alarmes* affichait 09:00 le 05/04/26 (n°1) et 01:40 le 06/04/26
  (n°2) ; les six valeurs de chaque bloc reproduisent exactement ces couples. Douze
  valeurs sur douze.
- **Le code reste brut, volontairement.** L'afficheur nomme « Haute pression » les deux
  défauts enregistrés, or la table documentaire place « Hochdruck » au code 17 et le
  code 6 à « Frostschutz ». Tant que ce désaccord n'est pas tranché, publier un nom
  serait affirmer un décodage que les sources se contredisent encore : le capteur
  affiche le numéro, et l'avertissement est dans `const.py` au-dessus de `FAULT_CODES`.
- **Quatre libellés confirmés par une troisième source** — les menus *Historique* de
  l'afficheur donnent le nom et la valeur des compteurs d'heures : compresseur 1
  (24 978 h), ventilateur (24 265 h), 2e générateur (5 456 h) et **pompe de chauffage**
  M13 (29 283 h). Ce dernier point ferme le doute ouvert : `.2[68]` est bien la pompe de
  chauffage, jamais la pompe à chaleur.
- **Cinq libellés faux retirés** — `.2[75..79]` portait « 2e générateur de chaleur »,
  « Pompe de chauffage », « Pompe ECS », « Thermoplongeur » et « Pompe piscine », repris
  des pages `j_*`. Ces pages décrivent l'espace d'adressage J/L ; ce contrôleur tourne
  en `WPM_H_55`, et l'afficheur le prouve. Un test empêche le retour de ces noms.
- **Nouveau : registres composites.** Une variable peut désormais déclarer plusieurs
  registres (`extra_oids`) et fabriquer sa valeur à partir de tous (`combine`). Les OID
  supplémentaires entrent une seule fois dans la requête groupée de l'étage — l'étage
  lent passe de 25 à 37 registres pour deux entités de plus, une requête toutes les
  5 minutes.
- Tests : 26 (dont 2 nouveaux sur la mémoire des alarmes). Vérifié en lecture sur le
  contrôleur réel : les deux mémoires s'assemblent en `05/04/26 09:00 · code 6` et
  `06/04/26 01:40 · code 6`.

## 0.4.2 — 2026-10-16

**Retrait d'un capteur qui affirmait une date fausse.**

- La 0.4.1 exposait « Contrôleur — démarré le », calculé en retranchant le `sysUpTime` SNMP de
  l'instant de lecture. **C'était faux.** Mesure du 16/10/2026 : la carte annonce 361 jours alors
  que son noyau déclare 23 h — `/proc/uptime` lu par FTP donne 83 810 s, `/proc/stat` un
  démarrage au 15/10/2026 15:53 (horloge de la carte, en avance de ~5,5 h : allumage réel vers
  10:25). L'agent SNMP de cette carte calcule donc `sysUpTime` sur une base fausse.
- Le capteur est retiré, et un test empêche son retour.
- Le compteur brut reste exposé comme **témoin du défaut** : « pCOWeb — compteur de marche SNMP
  (non fiable) ». Un nom qui ne prétend rien vaut mieux qu'une date inventée.
- La leçon vaut au-delà de ce cas : sur ce contrôleur, la durée de marche réelle se lit par FTP
  (`/proc/uptime`), pas par SNMP.
- Tests : 24.

## 0.4.1 — 2026-10-16

**« Démarré le » devient une date, et non plus une durée en secondes.**

- Nouveau capteur `2.1.…` — le même registre que la durée de fonctionnement (`sysUpTime`,
  en centièmes de seconde) — exposé en **date de mise sous tension** du contrôleur
  (`device_class: timestamp`, sans `state_class` : une date ne s'agrège pas). Le calcul
  retranche la durée de l'instant de lecture ; les deux termes avancent ensemble, la
  valeur est donc stable et indépendante de la cadence de lecture.
- La durée brute reste exposée : c'est la donnée du contrôleur, utile au diagnostic.
- `2.1.2.67` s'appelle désormais « Heures 2e générateur (E10) », le nom que lui donne la
  liste de points 08/2023 § 6.2 — « heures chaudière fioul » désignait la même sortie vue
  par le générateur.
- Tests : 23. Vérifié sur le contrôleur réel : `3121753165` centièmes de seconde donnent
  361 jours de fonctionnement.

## 0.4.0 — 2026-10-16

**Entrées et sorties numériques identifiées, borne par borne.** Six entités en plus,
et une règle nouvelle pour décider ce qui a le droit d'en devenir une.

- **Six registres ajoutés**, tous dans l'étage lent (aucune requête en plus : le GET
  groupé de 5 min passe de 21 à 27 OID) :
  `2.1.1.55` fin de dégivrage (pressostat E3, borne `N1-J5-ID7`),
  `2.1.1.60` protection moteur compresseur (M1/M3, `N1-J5-ID6`),
  `2.1.1.61` protection moteur ventilateur (M2, `N1-J5-ID5`),
  `2.1.1.63` blocage externe (`N1-J5-ID4`),
  `2.1.1.86` et `2.1.1.87` vanne mélangeuse du 2e générateur (`N1-J14-NO7`,
  `N1-J15-NO8`).
- **`TERMINALS`** (dans `const.py`) : la table indice SNMP → borne du bornier →
  repère du schéma, tirée de l'annexe A-XII du manuel WPM 2006/2007 et recoupée
  avec la liste de points 08/2023 et les pages `h_inputs.html` / `h_outputs.html`.
  Un test refuse désormais tout registre numérique nommé qui n'aurait pas de borne.
- **Sens de commutation respecté** : la fin de dégivrage s'allume sur contact
  **fermé** (`0`) et les défauts sur contact **ouvert** (`1`), conformément au § 6.3
  du manuel. Une entrée d'alarme ne peut donc plus se lire à l'envers.
- **Libellés précisés** : haute et basse pression deviennent des *pressostats*
  (F4, `N1-J8-ID13` ; F5, `N1-J8-ID14`), `2.1.1.83` devient le **2e générateur de
  chaleur (E10)**, `2.1.1.84` la **pompe de chauffage du circuit 1 (M13)**.
- **Ce qui n'entre pas** (dix-sept registres) : les fonctions non installées sur
  cette machine — thermostat ECS, piscine, antigel F6, contrôle du débit (réservé
  aux PAC eau), gaz chaud F7, point de rosée N5, basse pression eau glycolée B2,
  pompe ECS M18, thermoplongeur E9, vanne M22 en ouverture, vanne 4 voies, vanne
  d'inversion, variante N2 du WPM 2006 R, piscine et rafraîchissement. Le § 6.3 du
  manuel les conditionne à une configuration absente, et les sept entrées
  concernées lisent `1` à l'état flottant : les exposer produirait de fausses
  alarmes. Un test interdit leur retour par inadvertance.
- Tests : 22 au lieu de 18. **Aucune écriture** sur le contrôleur : les valeurs
  citées viennent de `GET` SNMP en lecture seule.

## 0.3.0 — 2026-10-15

**Libellés issus du dictionnaire des registres du WPM_H_55**, et trois registres en plus.

- 35 variables (23 capteurs, 12 capteurs binaires) au lieu de 31.
- Trois registres ajoutés : `compressor` (`2.1.1.80.0`, compresseur 1 en marche),
  `heating_pump` (`2.1.1.84.0`, pompe de chauffage M13) et `lock_code` (`2.1.2.94.0`,
  code de blocage, 8 valeurs nommées).
- 22 libellés corrigés, dont trois erreurs d'interprétation :
  `2.1.1.82` n'est pas « Heat pump » mais le **ventilateur / pompe primaire (M11)** ;
  `2.1.1.88` n'est pas le circulateur de chauffage mais le **circulateur additionnel
  (M16)** ; `2.1.1.90` et `2.1.1.92` sont la **pompe de chauffage du circuit 2 (M15)**
  et la **vanne mélangeuse du circuit 2 (M22)**.
- `2.13` devient **Code de défaut** (Störmeldungen, 19 valeurs), `2.14` **Code d'état**
  (Statusmeldungen, 30 valeurs, 0 = arrêt) et `2.94` **Code de blocage**
  (Wärmepumpe Sperre).
- Libellés français et anglais revus (`translations/fr.json`, `translations/en.json`,
  `strings.json`) ; la provenance de chaque libellé est documentée en tête de `const.py`.
- **Reprise des entités existantes** : `RENAMED_KEYS` liste les anciennes clés, et
  `_async_migrate_renamed_entities()` (appelée au démarrage, avant toute création
  d'entité) donne la clé actuelle à l'entité déjà enregistrée. Un renommage ne crée
  donc plus de doublon ni d'entité orpheline, et l'historique reste attaché à la
  même entité lorsqu'on passe de la 0.2.0 à cette version.
- Tests : 18, dont un nouveau qui vérifie que chaque registre de la table est
  identifiable dans la liste de points.
- **Aucune écriture** sur le contrôleur : la version a été déployée et vérifiée en
  lecture seule (lectures SNMP `GET` uniquement).

> Après ce changement de libellés, Home Assistant conserve les `entity_id` déjà créés :
> sept entités gardent donc leur ancien identifiant (`entree_analogique_8`,
> `consigne_circuit_de_chauffage`, `digital_46`, `digital_79`, `entree_analogique_11`,
> `_25`, `_26`) avec le nouveau nom. Les quinze entités dont le registre a réellement
> changé ont d'abord laissé quinze doublons orphelins (50 lignes au registre pour 35
> registres) ; ils ont été retirés et les tableaux de bord réécrits (voir
> `DECISIONS.md` § 10). Les mises à jour suivantes sont couvertes par la reprise
> automatique ci-dessus.

## 0.2.0 — 2026-10-15

Seize registres bruts réintégrés dans un étage lent : les cartes du tableau de bord
« registres » retrouvent leurs entités, sans requête supplémentaire (un seul `GET`
groupé toutes les 5 min). Voir `DECISIONS.md` § 9.

## 0.1.0 — 2026-10-15

Première version, **lecture seule**.

- Configuration par l'interface (adresse, port, communauté SNMP), vérification réelle
  de la présence d'un contrôleur Carel pCOWeb avant l'enregistrement.
- 16 entités : 10 capteurs et 6 capteurs binaires, adresses vérifiées sur le contrôleur.
- Deux cadences de lecture (30 s pour les valeurs vivantes, 300 s pour les compteurs
  d'heures), réglables dans les options.
- Un seul échange avec le contrôleur à la fois : les deux cadences partagent un client
  sérialisé, pour ne jamais empiler deux requêtes sur ce petit contrôleur.
- Aucune écriture : les communautés en lecture seule (`public`) suffisent.
