# chauffage-dimplex — consignes de travail (fichier lu automatiquement par Claude Code)

Ce dossier contient la rétro-ingénierie du régulateur Dimplex **WPM 2006 plus** (logiciel `WPM_H_55`)
et de sa carte de communication Carel **pCOWeb** (`192.168.59.230`), faite pour une intégration
Home Assistant. Le corpus existant (registre de 621 variables, dictionnaire, extractions de manuels)
est un travail réel sur un appareil réel.

## Loi du projet : lecture seule

L'appareil est une pompe à chaleur qui chauffe la maison. Aucune action ne peut le perturber.

* **Interdit** : `snmpset`, FTP `STOR`/`DELE`/`RENAME`, toute écriture HTTP, tout flashage de
  firmware, tout redémarrage de la carte ou du régulateur, toute modification dans Home Assistant.
* **Autorisé** : `snmpget` / `snmpwalk` en communauté `public` (lecture pure) sur `192.168.59.230`,
  la lecture de tous les fichiers de ce dossier, et l'écriture **uniquement** sous
  `prompt-claude/resultats/`.
* En cas de doute : ne pas exécuter, écrire ce qu'il faudrait faire et demander.

## Où est quoi

| Chemin | Contenu |
|---|---|
| `prompt-claude/PROMPT-claude-dimplex.md` | **Le cahier des charges complet de la mission.** Le lire en entier d'abord. |
| `prompt-claude/bundle/` | 21 extraits prêts à l'emploi (documentation verbatim, registre, tableaux) — évite de se perdre dans le corpus de 42 Mo. |
| `prompt-claude/resultats/` | **Le seul endroit où écrire les livrables.** |
| `docs/dictionnaire/` | Le registre (`registre-variables.csv`), le rapport d'avancement, les séries temporelles (`serie.csv`, un point par minute). |
| `textes/` | Extraction texte des manuels Dimplex (trilingue). |
| `docs/internet/` | Documentation constructeur récupérée (liste de points officielle, wiki). |
| `docs/plugins/` | Interfaces web vendeur extraites (attention : espace d'adresses **J/L**, pas H). |

## Vérité et preuve

* Espace SNMP = `1.3.6.1.4.1.9839.2.1.<table>.<index>.0` ; trois tables `.1` (digital), `.2`
  (analogique), `.3` (entier), 207 emplacements chacune. La sentinelle `-858993460` = emplacement libre.
* La **colonne H** de la documentation vendeur est cette espace d'index. La colonne **J/L** ne l'est
  pas : ne jamais reporter un libellé J/L sur un index H.
* Chaque affirmation doit porter : sa source (fichier + section, ou relevé SNMP daté) et son niveau
  de preuve (`A` deux sources concordantes, `B` une source + valeurs live cohérentes, `C` hypothèse
  à préfixer « ≈ », `D` indécidable → proposer l'expérience).
* **Aucun nom inventé.** Les noms vendeur allemands se recopient verbatim, jamais traduits.
* Un nom d'entité Home Assistant ne se renomme pas : les identifiants `sensor.dimplex_*` sont figés.

## Pièges déjà connus (ne pas les rejouer)

* Le WPM 2006 **R** (chauffage + rafraîchissement, deux régulateurs `N1`/`N2`) n'est pas notre
  appareil : c'est un WPM 2006 **plus**. N'utiliser que la section 3.1 (`N1`) de l'annexe.
* L'analyse statique de la carte est épuisée : l'image applicative ne contient **aucun** nom de
  variable, `cbg.dat` n'a que des noms génériques (`Digital 12`), et le programme du régulateur
  **n'est pas sur la carte** (lien symbolique vers un dossier vide).
* Le port 502 (Modbus TCP) est **fermé** ; son activation suppose un flashage de la carte, décision
  qui appartient à Alexandre et à personne d'autre.

## Langue et livrables

Tout livrable en **français**, noms vendeur allemands verbatim. Formats exacts demandés dans le
`PROMPT-claude-dimplex.md` (§8) : `mapping-entrees-sorties.csv`, `corrections-registre.csv`,
`rapport.md`, `experiences-a-faire.md` — dans `prompt-claude/resultats/`.
