# Ce qui n'est pas dans cette archive

| Élément du dossier de travail | Pourquoi il est absent |
|---|---|
| `mails/` (66 fils), `mail_index.json`, `gmail_ids.json` | Correspondance privée (Gmail) et identifiants de messages. Ce sont des sources, pas des résultats. À publier seulement sur décision explicite. |
| `dump-carte-20261016/verify/` | Seconds tirages des deux partitions vivantes (13 Mio) : doublons servant à mesurer l'écart du journal (~6 ko). Le résultat est consigné dans le README du dump. |

Les identifiants présents dans `carte-systeme-fs/` (`userspwd`, `snmp`, `passwd`,
`.htpasswd`) sont les **valeurs d'usine Carel/Dimplex** : `userspwd` est identique au
fichier livré dans les paquets plugin publics du wiki Dimplex
(sha256 `853350c414a01180…`), et les communautés SNMP sont les valeurs par défaut
documentées. Aucun secret propre à cette installation n'y figure — mais la carte est
sur un réseau privé et ce dépôt doit rester **privé**.
