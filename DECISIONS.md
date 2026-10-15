# Cas de décision

Fichier suivi volontairement en public : il liste ce qui est **tranché**, ce qui
**reste ouvert**, la preuve disponible, et la méthode prévue pour trancher.

Dernière mise à jour : 15/10/2026.

---

## 1. Registre d'écriture de la consigne — OUVERT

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

## 3. Identifiants d'entités (`entity_id`) — OUVERT

L'intégration crée ses entités sous l'appareil *Carel pCOWeb*, donc
`sensor.carel_pcoweb_*` — et non `sensor.dimplex_outside_temperature` comme les
capteurs YAML actuels. Deux options :

1. renommer les `entity_id` dans l'interface pour retrouver les anciens noms (les
   tableaux de bord et l'automatisation de la consigne ne bougent pas) ;
2. garder les nouveaux noms, plus lisibles, et mettre à jour tableaux de bord et
   automatisation (travail unique, historique perdu pour ces entités).

Non tranché : la migration (cut-over) se fera quand les deux jeux d'entités auront
tourné en parallèle quelques jours.

---

## 4. Nommage des variables — EN COURS DE VÉRIFICATION

Le journal de 48 h (toutes les 5 minutes, 621 registres) doit confirmer les libellés
des 16 variables retenues. Les noms publiés par l'intégration sont ceux des registres
**déjà vérifiés** ; toute autre variable reste hors du périmètre jusqu'à preuve.

Le capteur `dimplex.other.integer28` de la configuration YAML est un **doublon** exact
de `circuit.setpoint` (même OID `…2.1.2.28.0`) : il disparaît dans l'intégration. Le
YAML en place doit être nettoyé au prochain redémarrage.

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

## 6. Périmètre d'écriture — TRANCHÉ

Version 1 **lecture seule** : aucune écriture n'est implémentée. Les écritures
(commutation des deux interrupteurs, puis consigne) viendront dans une version
ultérieure, chacune après identification du registre et validation explicite.
