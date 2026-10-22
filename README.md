# Carel pCOWeb — pompe à chaleur Dimplex (Home Assistant)

Intégration Home Assistant, **en lecture** et **écriture sur option** (quatre commandes,
derrière une porte fermée par défaut), pour les pompes à chaleur Dimplex
pilotées par un contrôleur **Carel pCOWeb** (agent SNMP propriétaire, OID entreprise
`1.3.6.1.4.1.9839`).

Deux cartes, pas une : la carte qui **répond** est la carte réseau Carel **pCOWeb**
(`PCO100WB0`, celle qui porte l'agent SNMP) ; elle est enfichée sur le
**régulateur**, un **Carel pCO3** — voir *Le régulateur : un Carel pCO3* plus bas.

Elle remplace ~111 capteurs YAML `platform: snmp` par une intégration propre :
une seule configuration, des entités nommées, deux cadences de lecture, et aucune
écriture sur le contrôleur.

## Pourquoi

Le contrôleur est une carte **ARM 16 Mo** (Linux 2.4, gcc 2.95, build 2006). En YAML,
Home Assistant relisait chaque capteur toutes les 10 secondes, soit environ
**666 lectures par minute** — mesuré à environ 11 % du CPU de la carte.
L'intégration garde seulement les variables utiles (17 rapides, 30 lentes), groupées par cadence, et lit
chaque étage **en une seule requête** :

| Étage | Contenu | Cadence par défaut | Requêtes/minute |
|---|---|---|---|
| `fast` | températures, mode, codes d'état / défaut / blocage, décalage de courbe (17 registres) | 30 s | ~2 |
| `slow` | compteurs d'heures, mémoire des alarmes, démarrage contrôleur, registres bruts, entrées et sorties numériques (30 variables, 40 registres) | 300 s | ~0,2 |

Débit réellement reçu par le contrôleur, mesuré sur son propre compteur `snmpInPkts`
avant/après la réduction : **~28 requêtes/minute** (contre 666), soit **−96 %**.

## Installation

1. HACS → Intégrations → menu ⋮ → *Dépôts personnalisés*.
2. Ajouter l'URL de ce dépôt, catégorie *Intégration*.
3. Installer, puis redémarrer Home Assistant.
4. Paramètres → Appareils et services → *Ajouter une intégration* → **Carel pCOWeb**.

### Configuration

| Champ | Défaut | Remarque |
|---|---|---|
| Adresse | — | IP ou nom du contrôleur, ex. `192.168.59.230` |
| Port SNMP | `161` | |
| Communauté SNMP | `public` | communauté **lecture seule** ; elle suffit |

L'intégration vérifie d'abord que la cible répond bien et qu'il s'agit d'un pCOWeb
(`sysDescr` + lecture d'un registre Carel connu) : en cas d'erreur, aucun appareil
n'est créé. L'identifiant unique de l'appareil est son adresse MAC, donc changer
l'adresse IP ne crée pas de doublon.

Les deux cadences et la communauté se règlent ensuite dans **Options**.

## Entités

**28 capteurs** — températures extérieure (R1), retour circuit 1 (R2), départ PAC (R9),
eau chaude sanitaire (R3), circuit 2 (R5), circuit 3 (R13), ambiante (RT/RTH) ; consignes
retour circuit 1, circuit 2 et circuit 3 ; mode de fonctionnement ; codes d'état (30
valeurs), de défaut (23 valeurs) et de blocage (8 valeurs) ; heures compresseur,
ventilateur (M11), chauffage fuel et pompe de chauffage (M13) ; démarrage du contrôleur ;
deux **mémoires d'alarmes** (date, heure et cause décodée du dernier défaut enregistré
par chaque mémoire — la mémoire a sa propre liste de codes, voir plus bas) ;
**hystérésis de la consigne de retour circuit 1** et **optimisation de la
pompe de chauffage** (les deux réglages confirmés le 16/10/2026) ; quatre entrées
analogiques sans libellé documenté, dont `.2[7]` qui est publiée **pour être observée** (son
historique se compare aux températures nommées, ce qui doit trancher ce qu'elle mesure).

**18 capteurs binaires** — compresseur 1, ventilateur / pompe primaire (M11), pompe de
chauffage (M13), circulateur additionnel (M16), pompe de chauffage du circuit 2 (M15),
vanne mélangeuse du circuit 2 (M22), chaudière fuel, alarme haute pression, alarme basse
pression, blocage réseau (EVU), fin de dégivrage (E3), protections moteur compresseur et
ventilateur, blocage externe, vanne mélangeuse du 2e générateur (ouverture et fermeture),
deux digitaux sans libellé documenté.

**1 sélecteur, 1 réglage, 1 commutateur, 1 bouton** (écriture armée seulement) — le
**mode de fonctionnement** en `select` (Été, Automatique, Vacances, Fête, 2e générateur de
chaleur), le décalage de courbe de chauffe en `number`, le mode automatique en `switch` et
la réinitialisation haute pression en `button`. Voir *Sécurité et limites* plus bas : sans
l'option « Armer l'écriture », ces quatre entités n'existent pas.

Chaque libellé vient de **deux sources concordantes** quand elles existent : la liste de
points officielle Glen Dimplex « Modbus RTU Anbindung » (08/2023, colonne `WPM_H`, valable
pour les régulateurs WPM à partir de la version H50 — ce contrôleur tourne en `WPM_H_55`)
et les pages HTML du plugin web NWPM du régulateur lui-même, qui affichent le libellé
allemand à côté de chaque indice. Une **troisième source** est venue s'y ajouter le
16/10/2026 : les menus de l'**afficheur mural** (élément de commande N14), photographiés
écran par écran et recoupés avec une lecture SNMP du même instant. C'est elle qui a
tranché les quatre compteurs d'heures — et qui a révélé la mémoire des alarmes. Depuis
le 16/10/2026, ses écrans sont photographiés **avec leur heure de prise** et recoupés
avec le journal du même instant : c'est ce qui a confirmé, sans ambiguïté, que « Contact
fermé » vaut `0` et « Contact ouvert » vaut `1`. Un registre que ces sources laissent
sans libellé garde un nom descriptif (« sans libellé ») : c'est un choix documenté dans
`DECISIONS.md` (§ 10), pas un oubli.

### Deux listes de codes, à ne pas confondre

Le régulateur numérote ses défauts **deux fois**, et c'est la source d'une confusion qui a
tenu trois jours :

| Registre | Ce qu'il contient | Liste appliquée | « Haute pression » |
|---|---|---|---|
| `.2[13]` | le défaut **courant**, latché jusqu'à acquittement | messages de défaut (`FAULT_CODES`, 23 valeurs) | `17` |
| `.2[78]` et `.2[84]` | le 6ᵉ emplacement des **mémoires d'alarmes** | liste d'alarmes du régulateur (`ALARM_MEMORY_CODES`, 21 valeurs) | **`6`** |

La seconde liste n'a pas été devinée : les pages web du plugin NWPM livrées avec le WPM
décodent elles-mêmes ces deux emplacements (`h_history.html`), et la table est identique
dans les trois paquets disponibles (2013, 2021). C'est ce qui a permis de nommer la cause
affichée — « Haute pression » face au code `6` — au lieu de publier un chiffre nu.
Le code brut reste **toujours** écrit dans la phrase (`… · Haute pression (code 6)`), y
compris quand la liste ne connaît pas le code (`… · code 42`).

Deux autres codes méritent d'être lus ensemble : l'**état `10`** (« Sperre ») ne nomme pas
sa cause, il renvoie au registre des blocages `.2[94]` — qui lisait `7` (`EVU-Sperre`) sur
les deux seules occurrences où l'entrée de blocage EVU était active. Détail et cas restant
ouvert : `DECISIONS.md` § 17.

Toutes les adresses sont vérifiées en lecture sur un contrôleur réel
(Carell pCOWeb, firmware A1.3.4 / B1.2.1) ; elles sont documentées dans
`custom_components/carel_pcoweb/const.py`, avec le facteur d'échelle
(les températures sont renvoyées multipliées par 10).

Un renommage de clé ne laisse jamais d'entité orpheline : au démarrage,
l'intégration donne la clé actuelle à l'entité déjà enregistrée (`RENAMED_KEYS`),
donc l'entité et son historique suivent le renommage au lieu d'être dupliquées.

## Lire l'appareil sur son afficheur

L'élément de commande mural (N14, « für WPM 2007 ») est la référence pour les noms : il affiche le
libellé constructeur et la valeur au même instant. Ses menus ne s'ouvrent **que par des
combinaisons de touches** — il n'existe aucun code d'accès (le seul code des notices est celui du
télédiagnostic) :

| Niveau | Combinaison | Contenu |
|---|---|---|
| Utilisateur | tenir **MENU** appuyée quelques secondes | `Choix` → Réglages / Caract. exploitation / Historique |
| Pré-configuration (mise en service) | **ECHAP + MENU** ensemble, env. 5 s (sortie : ECHAP) | loi d'exploitation, circuits, ECS, piscine, codage |
| Étendu, réservé aux professionnels | **MENU + ENTREE (↵)** ensemble, env. 5 s | ajoute Sorties, Entrées, Fonctions spéciales, Modem |

Le manuel d'utilisation (§ 8.1) écrit « env. 5 secondes », le guide rapide relié au même document
écrit « MENU ou ESC, 2 secondes » : les deux valeurs sont reproduites telles quelles. Deux gestes
utiles de plus, d'après le guide rapide : ESC tenue 3 s ramène à l'affichage standard, et une touche
tenue 5 s active ou coupe le verrouillage du clavier.

Le menu `Choix` **numérote** ses entrées, et le niveau professionnel en ajoute quatre — la notice les
décrit sans jamais les numéroter, les relevés du 16/10/2026 les donnent tels quels :
`1 REGLAGES`, `2 CARACT.EXPLOIT`, `3 HISTORIQUE`, `4 SORTIES`, `5 ENTREES`, `6 FONC. SPECIALE`,
`7 MODEM`.

Deux conséquences pratiques :

- les menus **`SORTIES`** et **`ENTREES`** affichent « Arrêt / Marche » et « Contact ouvert / fermé »
  en face de chaque organe. Les deux pressostats `F4` (haute pression) et `F5` (basse pression) sont
  donc lisibles **sur l'écran, sans SNMP** — le moyen le plus direct de voir si une entrée décroche
  pendant qu'on est devant la machine.
- le menu **`MODEM`** de cette installation est **renseigné** : `Protocole` = `Local`,
  `Adresse` = `001`, `Débit en bauds` = `19200`, `Mode selection` = `TONALITE`, `Nombre sonneries
  avant réponse` = `1`, `Mot de passe` = `1234`. La notice (§ 9) prévoit exactement cette adresse
  `001` et un code dans la plage `0…1234…9999` : le **télédiagnostic est armé**. Un technicien peut
  donc lire la mémoire de défauts à distance, sans se déplacer.

## Le régulateur : un Carel pCO3

Recherche du 17/10/2026. Le régulateur du WPM 2006/2007 est un **Carel pCO3**. Deux
sources indépendantes se rejoignent, et **aucun document Dimplex ne nomme la carte** —
c'est écrit comme tel dans `DECISIONS.md` § 16 :

- un réparateur cherche le schéma « *Elektronikschema zu Dimplex WPM 2007plus > Carel
  PCO 3* » sur un forum de dépannage, pour la même série de machines ;
- et surtout : la **documentation Carel du pCO3 publie le bornier J8** tel que l'annexe
  A-XII du manuel WPM l'imprime pour cette installation — `J8-1 ID13H`, `J8-2 ID13`,
  `J8-3 IDC13`, `J8-4 ID14`, `J8-5 ID14H`. C'est le bornier que la table `TERMINALS`
  du code désigne pour les deux pressostats.

| Broche | Repère | Ce que c'est |
|---|---|---|
| `J8-1` | `ID13H` | entrée 13, **230 Vac** — pressostat haute pression F4 (indice SNMP `54`) |
| `J8-2` | `ID13` | entrée 13, **24 Vac/Vdc** — le même contact, autre tension |
| `J8-3` | `IDC13` | **commun des entrées 13 et 14** (pôle négatif en continu) |
| `J8-4` | `ID14` | entrée 14, **24 Vac/Vdc** — pressostat basse pression F5 (indice `53`) |
| `J8-5` | `ID14H` | entrée 14, **230 Vac** — le même contact, autre tension |

Trois conséquences que la documentation Carel impose, et qui sont dans le code :

- les entrées numériques sont **opto-isolées** ; `J8` et `J19` sont en **catégorie III
  230 Vac**, les autres (`J5`, `J7`, `J20`) en **catégorie I 24 Vac/Vdc** ;
- `ID13` et `ID14` **partagent le commun `IDC13`** : les deux voies sont forcément à la
  même tension ;
- **temps minimal de détection d'une impulsion** : ≈ 200 ms sur un contact normalement
  ouvert, ≈ 400 ms sur un contact normalement fermé. Une fausse ouverture vue par le
  régulateur dure donc **au moins 400 ms** — la boucle des deux pressostats n'est pas un
  contact sec alimenté par le régulateur, elle vient de l'unité extérieure.

Carel demande par ailleurs d'**éloigner les câbles de sonde et d'entrée numérique des
câbles de puissance et des charges inductives** : la perturbation électromagnétique est
un risque que le constructeur de la carte documente lui-même.

**Et une honnêteté qui compte pour lire ces entités** : un faux contact dans la boucle
et une entrée dégradée produisent **le même symptôme** — `.1[54]` qui passe à `1`. Cette
intégration publie l'état vu par le régulateur ; elle ne dit pas laquelle des deux causes
est la bonne.

## L'alarme haute pression : la procédure d'usine, dix minutes au multimètre

Le WPM ne mesure **aucune pression** : il lit un contact (pressostat F4, dans l'unité
extérieure). Le constructeur a une procédure chiffrée pour savoir si c'est l'entrée du
régulateur qui décroche. Elle a été envoyée par le service client Dimplex, avec le kit,
et recopiée publiquement :

| Mesure | Bornes | Attendu |
|---|---|---|
| Voie haute pression, 230 V | `IDC13` ↔ `ID13H` | ≈ **230 V AC** — le signal est présent |
| Voie haute pression, 24 V | `IDC13` ↔ `ID13` | **> 20 V AC** = entrée saine ; **< 20 V** = poser le **Service Kit J8** |
| Voie basse pression, 230 V | `IDC13` ↔ `ID14H` | ≈ **230 V AC** |
| Voie basse pression, 24 V | `IDC13` ↔ `ID14` | **> 20 V AC** |

(Les deux voies partagent le **même commun** `IDC13` : c'est lui qui sert de référence aux
quatre mesures.)

Le **Service Kit J8** est composé de **deux condensateurs 47 nF classe X2, 275 V AC**,
posés sur les voies 230 V. Ils **symétrisent** une entrée AC haute impédance qui, sans
eux, est asymétrique — d'où les fausses détections. En pratique, ce kit est renouvelé
tous les ~5 ans, parce que c'est l'entrée de la carte qui continue de vieillir : le kit
compense, il ne répare pas.

Deux précautions, parce que c'est du 230 V : mesure **hors tension** capot retiré avant
de brancher les pointes, multimètre **TRMS à impédance ≥ 1 MΩ**, et on ne touche jamais
`ID13H`/`ID14H` en cours de mesure.

**Et ce que cette intégration ne peut pas faire ici.** Elle lit l'état du régulateur à
la cadence de l'étage `fast` (30 s par défaut) : elle publie un **état**, jamais des
impulsions. Un défaut qui dure quelques secondes n'existe pas pour elle, alors qu'il
existe pour le régulateur dès 400 ms. Pour voir ces événements-là, il faut une veille
dédiée qui échantillonne beaucoup plus vite que Home Assistant — ici, un service hors
Home Assistant lit ce même contrôleur plusieurs fois par seconde.

## Ce que le constructeur ne fournit plus (16/10/2026)

Interrogé par écrit, Glen Dimplex Thermal Solutions répond que la **carte réseau NWPM est obsolète
et n'est plus maintenue** : aucun fichier de mise à jour n'existe plus chez eux. Une mise à jour du
régulateur existe (« la plus récente est en L20.7 »), mais **ce numéro ne correspond pas à la lignée
H de ce régulateur** (`WPM_H_55`) et le constructeur la juge sans intérêt tant que la régulation
fonctionne. Il n'y a plus de cartes d'échange KNX/Modbus, et les cartes actuelles sont
incompatibles avec un WPM 2006. Les questions sur la table des symboles du logiciel H et sur la
relecture de l'application du régulateur sont restées sans réponse.

Conséquence pratique : la seule mise à jour de la carte dont on dispose est le paquet
`A1.4.9 / B1.2.4` déjà présent, que le wiki du constructeur déconseille sur les cartes **Rev. 3.00**
— celle-ci est une **Rev. 1**, ce qui n'exclut rien mais ne confirme rien. Un flash reste un geste
risqué, à décider explicitement. C'est aussi pourquoi cette intégration documente l'appareil
elle-même plutôt que d'attendre une source constructeur.

## Sécurité et limites

- **Écriture : quatre commandes, derrière une porte.** Depuis la 0.9.0, l'intégration sait
  écrire **le décalage parallèle de la courbe de chauffe** (`…9839.2.1.3.1.0`). Depuis la
  0.10.0, elle reprend aussi le **mode automatique** qui vivait dans `switch.yaml`
  (`…9839.2.1.3.6.0`, `1` = Auto, `0` = arrêt). Depuis la 0.11.0, la **réinitialisation haute
  pression** (`…9839.2.1.1.79.0`) n'est plus un interrupteur mais un **bouton** : une impulsion
  `1` puis retour à `0`, au lieu d'un niveau laissé écrit indéfiniment. Depuis la 0.12.0, le
  **mode de fonctionnement** complet est un **sélecteur** sur ce même registre `.3[6]` : cinq
  modes au lieu de Auto/arrêt. Les entités `number`, `switch`, `select` et `button` n'existent
  que si l'option **« Armer l'écriture »** est cochée, la porte est fermée par défaut, et
  l'écriture utilise une **communauté SNMP d'écriture distincte** de celle de la lecture. Le
  cycle de rafraîchissement, lui, ne fait que des `GET` avec la communauté de lecture. Toute
  valeur écrite est **relue** sur le contrôleur.
- **Les `entity_id` du YAML sont conservés là où c'est possible.** Le commutateur garde
  `switch.dimplex_switch_auto`, donc les cartes du tableau de bord continuent de fonctionner.
  Le reset HP devient `button.carel_pcoweb_reinitialisation_haute_pression` : un bouton ne peut
  pas reprendre le nom d'un interrupteur, l'automatisation « Alarme HP Dimplex » a donc été
  basculée de `switch.turn_off` vers `button.press`.
- **Ce qui est écrivable, et à quel prix.** Le mode de fonctionnement est déclaré **R/W** par
  la liste de points constructeur (`BA_aktiv`, bornes 0…6) : le sélecteur écrit donc les cinq
  modes catalogués. Mais `1` = Automatique est la **seule** correspondance mesurée à l'afficheur ;
  pour `0`, `2`, `3` et `4`, c'est la documentation qui parle. Un protocole de vérification
  (choisir le mode, relire le capteur, lire l'écran mural au même instant, revenir en
  Automatique) est décrit dans `DECISIONS.md` § 23. Le **refroidissement** n'est pas proposé :
  son code n'a jamais été observé ici et le régulateur de rafraîchissement n'est pas installé.
- **Ce qui n'est pas écrivable.** La consigne retour (`…2.28.0`) est **calculée** par la
  régulation : elle se lit, elle ne s'écrit pas. Les autres réglages identifiés (consigne
  ambiante, consigne fixe, hystérésis, durée des modes Vacances et Fête) restent en lecture
  tant que leur écriture n'a pas été testée.
- **Un seul échange à la fois.** Les deux cadences partagent un client sérialisé par
  un verrou : jamais deux requêtes simultanées sur la carte.
- Les cadences sont bornées (plancher 10 s pour les valeurs vivantes).
- Les variables absentes (`No Such Instance`) rendent l'entité indisponible au lieu
  de publier une valeur fausse.
- Le contrôleur expose par ailleurs FTP et telnet : voir `DECISIONS.md` (durcissement
  volontairement reporté).
- L'export CSV du contrôleur (`/config/latest_csv.cgi`) est **indisponible par
  construction** : il dépend du journaliseur, lui-même dépendant de cinq variables
  superviseur que le programme pCO n'envoie pas. Ce n'est pas un problème de droits.
- L'horloge du contrôleur dérive (**3 h 29** mesurées le 16/10/2026) pour la même raison :
  voir `clockcfg` dans `DECISIONS.md`.

## Développement

```bash
# 52 tests, aucun accès réseau : logique pure + plateformes switch/button sur client factice
python -m pytest tests -q

# sonde manuelle en lecture seule sur un contrôleur réel
python tests/live_probe.py 192.168.59.230 public
```

## Licence

MIT — voir `LICENSE`.
