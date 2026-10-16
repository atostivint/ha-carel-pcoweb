# Image mémoire de la carte Carel pCOWeb / NWPM — 16/10/2026

Sauvegarde **lecture seule** du flash complet de la carte réseau de la PAC
(`PCO100WB0 Rev.1`, 192.168.59.230), réalisée le 16/10/2026.

## Comment ça a été fait (aucune écriture sur la carte)

1. La carte expose son flash via des nœuds de périphériques (`/dev/mtd0..3`), illisibles
   par FTP (`550: not a plain file`).
2. Une session telnet en lecture seule a été ouverte avec le compte déjà enregistré
   pour cette carte dans `~/.netrc` (le même que `tools/fetch-pcoweb-fs.py`).
   Seules des commandes de lecture ont été lancées : `dd`, `cksum`, `ls`, `cat`.
3. La carte **a poussé** ses images vers Iris (192.168.59.225) avec son propre client
   busybox : `dd if=/dev/mtdN | ftpput ...` (busybox 1.1.1 ⇒ port 21 imposé).
   Un récepteur FTP temporaire sur Iris n'acceptait que l'IP de la carte ; il a été
   arrêté et ses identifiants jetables supprimés après l'opération.
4. Le journal de la carte (`/usr/local/root/flash/http/log`) continue d'écrire pendant
   l'opération : c'est la seule zone qui bouge (voir Vérification).

## Les quatre images

| Fichier | Taille | Partition (`/proc/mtd`) | sha256 | cksum |
|---|---|---|---|---|
| `mtd0_PCO-mapped-Flash.img` | 8 388 608 | mtd0 « PCO mapped Flash » — flash complet | `47e4b32fb7ec3e9708e8…` | 1980364667 |
| `mtd1_Block0-system.img` | 3 276 800 | mtd1 « Block0 » — block système (noyau + rootfs + JFFS2 système) | `632165527069b17a49de…` | 1346427409 |
| `mtd2_Backup.img` | 131 072 | mtd2 « Backup » | `25d77993bf956504ef36…` | 636479188 |
| `mtd3_Disk-JFFS2.img` | 4 980 736 | mtd3 « Disk JFFS2 » — disque utilisateur (`/usr/local/root/flash`) | `6fe07d985d683ce0c67e…` | 3487610663 |

Sommes de contrôle complètes : `manifest.json`. Le dossier `verify/` contient les
seconds tirages (voir ci-dessous).

## Vérification

* `mtd1` et `mtd2` : cksum POSIX **identiques** entre la carte et la copie locale.
* `mtd1` est **bit pour bit** la tête de `mtd0` (0 octet d'écart sur 3 276 800).
* `mtd0` et `mtd3` sont des partitions **vivantes** : un second tirage montre
  6 449 octets d'écart sur `mtd3` (0,13 %) et 6 520 sur `mtd0`, regroupés dans
  quelques plages à partir de 0x489d3b / 0x7c9f87 — la zone de journal que la carte
  réécrit pendant le transfert. Le reste est stable.
* Structure : `mtd1` = chargeur ARM (`00 00 a0 e1`…), noyau compressé (`1f 8b 08`
  à 0x3530), rootfs **cramfs** (0x7f400), puis JFFS2 ; `mtd3` commence par des nœuds
  JFFS2 (`85 19`). Les données JFFS2 étant compressées, les chaînes de version
  (`A1.3.4`, `B1.2.1`) ne sont **pas** lisibles en clair dans l'image — c'est normal.

## Format d'image constructeur « DVE » (décodé et vérifié)

Les fichiers officiels (`flash_sys_B124.bin`, `flash_apps_A149.bin`) ne sont pas du
flash brut : ils commencent par un en-tête de 20 octets :

```
0x00  "DVE "            (44 56 45 20)
0x04  uint32  longueur d'en-tête = 20
0x08  uint32  type   0 = système (FLASH_SYS) | 1 = applicatif (FLASH_APPS)
0x0C  uint32  longueur de la charge utile
0x10  uint32  somme de contrôle = ~crc32(charge utile), little-endian
0x14  charge utile
```

La formule de la somme a été **vérifiée sur les deux fichiers** officiels
(sys : 0xa4631549 = ~crc32(payload) ; apps : 0xd4138ecd = ~crc32(payload)).
Conséquence utile : tout fichier de mise à jour reçu (de Dimplex, d'un installateur
ou du portail Carel) peut être **validé avant flashage** — intégrité et type.

⚠️ En revanche, nos images brutes ne se recouvrent **pas** octet par octet avec les
charges utiles officielles (builds différents, zone finale rognée) : ne pas fabriquer
soi-même un `.bin` « DVE » à partir de ces dumps et le flasher. Ces images servent
d'archivage et de référence ; le flashage d'un firmware passe par les fichiers
constructeur et une décision explicite.

## Ce que ces images contiennent — et ce qu'elles ne contiennent pas

* **Contiennent** : tout le firmware de la carte réseau, en version **A1.3.4 / B1.2.1**
  (`A1` = applicatif, `B1` = système), c'est-à-dire l'« original » de la carte, plus la
  configuration et le disque utilisateur (mtd3).
* **Ne contiennent pas** : le programme du **régulateur WPM 2006 plus** (`WPM_H_55`).
  Celui-ci vit dans le pCO, pas sur la carte ; la carte ne sait que *pousser* une
  application vers le pCO (`pcoload`, dossier `pCO_Application`), jamais la relire.
  Toute mise à jour du WPM passe par Dimplex (commande de service « Software-Update »)
  ou par l'installateur.

## Reproduire

L'outillage est dans `tools/` ; la procédure complète (telnet lecture seule + ftpput,
pièges de la busybox 1.1.1, décodage de l'en-tête DVE) est décrite dans le skill
`devops/carel-pcoweb-flash-dump`. Relire les cksum **côté carte** avant toute
comparaison : un dump brut ne peut pas être vérifié contre lui-même si la zone de
journal est active.
