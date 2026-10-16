# Demande de firmware / logiciel — Glen Dimplex Thermal Solutions

**À** : mikael.camerel@gdts.one, technique@gdts.one
**De** : alexandre@tostivint.bzh
**Statut** : brouillon — rien n'est envoyé sans ta validation

**Objet : Dimplex LA 11 AS + WPM 2006 plus + NWPM — demande de fichiers firmware et de mise à jour logicielle (relance de la demande de novembre 2023)**

Bonjour,

Je vous avais sollicités en novembre 2023 pour les fichiers de mise à jour de mon module réseau NWPM ; la demande était restée sans réponse. Je reviens vers vous, car ma documentation est aujourd'hui assez avancée pour poser des questions précises.

Mon installation, à Saint-Jouan-de-l'Isle (22350) :

- Pompe à chaleur **Dimplex LA 11 AS**, n° d'article 339950 ;
- Régulateur **WPM 2006 plus**, n° de commande 452114.66.48, logiciel **WPM_H_55** (Boot 0403, Bios 0410) ;
- Module réseau **NWPM** (art. 356960), soit une carte **Carel pCOWeb** `PCO100WB0 Rev.1`, aujourd'hui en firmware **A1.3.4 / B1.2.1**, sans plugin installé.

L'appareil a une vingtaine d'années et je n'ai plus d'installateur qui puisse le suivre. Je le documente moi-même en lecture seule (SNMP, FTP, Home Assistant) et je souhaiterais pouvoir le maintenir dans la durée. Pourriez-vous m'indiquer :

1. **Firmware du module NWPM** — les fichiers `FLASH_APPS_Axxx.BIN` et `FLASH_SYS_Byyy.BIN` dans la dernière version compatible avec une carte `PCO100WB0 Rev.1`, ainsi que le plugin correspondant à mon régulateur (`WPM_H_55`). J'ai noté que la documentation cite A1.5.0 / A1.6.0 pour les cartes récentes, et que A1.4.9 ne doit pas être utilisé sur les cartes Rev. 3.00 : quelle est la version que vous préconisez pour une carte Rev. 1 ?
2. **Logiciel du régulateur** — mon WPM est en `WPM_H_55`. Une mise à jour vers la dernière version H est-elle disponible, et par quel moyen (commande de service, intervention, fichier fourni à un professionnel) ?
3. **Fichiers de l'application pCO du régulateur** (`.blb`, `.bin`, `.iup`) ou, à défaut, **la table des symboles / la liste des points du logiciel H** telle qu'elle existe dans le projet EasyTools. J'ai déjà le fichier de points KNX (H50–H63) : ce qui m'intéresse est ce qui n'y figure pas, notamment les points internes du régulateur.
4. **Relecture de l'application depuis le régulateur** — est-ce techniquement supporté (pCOLoad / Winload) ou faut-il passer par le fabricant ? Je préfère le demander plutôt que de tenter une manipulation non documentée sur une machine en service.

Je suis bien entendu preneur de toute documentation technique complémentaire sur le logiciel H, y compris en allemand ou en anglais.

Avec mes remerciements,

Alexandre Tostivint
alexandre@tostivint.bzh

---

## Notes (pas dans le mail)

- **Historique** : 1er contact 07/08/2023 → notices transmises le 04/09/2023 par Mikael Camerel → demande des firmwares le 11/11/2023 → relance le 15/11/2023 → **aucune réponse depuis** (~3 ans). Le fil Gmail d'origine est archivé dans `mails/Sat_11_Nov_2023_140401_+0100_Re__Help_18bbe7b6.md` et `mails/Wed_15_Nov_2023_161655_+0100_Re__Help_18bd38e8.md`.
- **Ce qu'on sait déjà, et pourquoi la demande est précise** : image A1.4.9/B1.2.4 déjà en local (paquet plugin `Nwpm_h12_a149.zip`) ; matrice de compatibilité du wiki Dimplex (A1.4.9/A1.5.0/A1.5.4 interdits sur Rev 3.00) ; table de points Modbus RTU 08/2023 avec colonne `WPM_H` ; fichier de points KNX H50–H63 ; flash complet de la carte sauvegardé le 16/10/2026 (`dump-carte-20261016/`).
- **Questions ouvertes pour Alexandre** :
  - Ajouter un numéro de mobile dans la signature ? (Le fil de 2023 n'en portait pas.)
  - Faut-il mettre en copie l'installateur d'origine (Quentin / Ariane Bernard, BST) ?
  - Faut-il joindre une preuve d'achat de la machine ou du module NWPM (facture Rep-Tronic du 30/11/2023 pour le kit condensateurs, achat eBay du module) ? Une demande de firmware par un particulier peut être refusée sans justificatif de propriété.
- **Alternative** : la page Dimplex « Serviceauftrag Software-Update » (`dimplex.de` → Kundendienst) propose une commande de mise à jour logicielle du régulateur — voie payante, mais officielle, à mentionner si les fichiers sont refusés.
