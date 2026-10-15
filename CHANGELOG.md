# Journal des changements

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
