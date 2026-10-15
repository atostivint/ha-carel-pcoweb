# Journal des changements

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
