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
L'intégration garde seulement les 16 valeurs utiles, groupées par cadence, et lit
chaque étage **en une seule requête** :

| Étage | Contenu | Cadence par défaut | Requêtes/minute |
|---|---|---|---|
| `fast` | températures, mode, états, alarmes (11 variables) | 30 s | ~2 |
| `slow` | compteurs d'heures, démarrage contrôleur (5 variables) | 300 s | ~0,2 |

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

**Capteurs** — température extérieure, consigne et température du circuit de
chauffage, température pompe à chaleur, mode de fonctionnement, heures compresseur /
ventilateur / chauffage fuel / pompe à chaleur, démarrage du contrôleur.

**Capteurs binaires** — compresseur, circulateur chauffage, chaudière fuel,
alarme haute pression, alarme basse pression, blocage réseau (EVU).

Toutes les adresses sont vérifiées en lecture sur un contrôleur réel
(Carell pCOWeb, firmware A1.3.4 / B1.2.1) ; elles sont documentées dans
`custom_components/carel_pcoweb/const.py`, avec le facteur d'échelle
(les températures sont renvoyées multipliées par 10).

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
- L'horloge du contrôleur dérive (environ 3 h 20) pour la même raison : voir
  `clockcfg` dans `DECISIONS.md`.

## Développement

```bash
# logique pure : 10 tests, aucun accès réseau, aucun Home Assistant requis
python -m pytest tests/test_values.py -q

# sonde manuelle en lecture seule sur un contrôleur réel
python tests/live_probe.py 192.168.59.230 public
```

## Licence

MIT — voir `LICENSE`.
