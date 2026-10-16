# Carel pCOWeb — pompe à chaleur Dimplex (Home Assistant)

Intégration Home Assistant, **en lecture seule**, pour les pompes à chaleur Dimplex
pilotées par un contrôleur **Carel pCOWeb** (agent SNMP propriétaire, OID entreprise
`1.3.6.1.4.1.9839`).

Elle remplace ~111 capteurs YAML `platform: snmp` par une intégration propre :
une seule configuration, des entités nommées, deux cadences de lecture, et aucune
écriture sur le contrôleur.

## Pourquoi

Le contrôleur est une carte **ARM 16 Mo** (Linux 2.4, gcc 2.95, build 2006). En YAML,
Home Assistant relisait chaque capteur toutes les 10 secondes, soit environ
**666 lectures par minute** — mesuré à environ 11 % du CPU de la carte.
L'intégration garde seulement les variables utiles (16 rapides, 27 lentes), groupées par cadence, et lit
chaque étage **en une seule requête** :

| Étage | Contenu | Cadence par défaut | Requêtes/minute |
|---|---|---|---|
| `fast` | températures, mode, codes d'état / défaut / blocage, alarmes (16 registres) | 30 s | ~2 |
| `slow` | compteurs d'heures, mémoire des alarmes, démarrage contrôleur, registres bruts, entrées et sorties numériques (27 variables, 37 registres) | 300 s | ~0,2 |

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

**25 capteurs** — températures extérieure (R1), retour circuit 1 (R2), départ PAC (R9),
eau chaude sanitaire (R3), circuit 2 (R5), circuit 3 (R13), ambiante (RT/RTH) ; consignes
retour circuit 1, circuit 2 et circuit 3 ; mode de fonctionnement ; codes d'état (30
valeurs), de défaut (19 valeurs) et de blocage (8 valeurs) ; heures compresseur,
ventilateur (M11), chauffage fuel et pompe de chauffage (M13) ; démarrage du contrôleur ;
deux **mémoires d'alarmes** (date, heure et code brut du dernier défaut enregistré par
chaque mémoire) ; quatre entrées analogiques sans libellé documenté.

**18 capteurs binaires** — compresseur 1, ventilateur / pompe primaire (M11), pompe de
chauffage (M13), circulateur additionnel (M16), pompe de chauffage du circuit 2 (M15),
vanne mélangeuse du circuit 2 (M22), chaudière fuel, alarme haute pression, alarme basse
pression, blocage réseau (EVU), fin de dégivrage (E3), protections moteur compresseur et
ventilateur, blocage externe, vanne mélangeuse du 2e générateur (ouverture et fermeture),
deux digitaux sans libellé documenté.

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

- **Aucune écriture.** Seules des opérations SNMP `GET` sont implémentées ; aucune
  fonction `SET` n'existe dans le code, et la communauté par défaut ne le permettrait pas.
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
# logique pure : 27 tests, aucun accès réseau, aucun Home Assistant requis
python -m pytest tests/test_values.py -q

# sonde manuelle en lecture seule sur un contrôleur réel
python tests/live_probe.py 192.168.59.230 public
```

## Licence

MIT — voir `LICENSE`.
