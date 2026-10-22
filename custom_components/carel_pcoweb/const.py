"""Constantes et table des variables de l'intégration Carel pCOWeb (Dimplex).

Toutes les adresses de ce fichier ont été vérifiées en lecture sur le contrôleur
réel (Carel pCOWeb, OID entreprise 9839) le 15/10/2026, via la communauté `public`
en lecture seule. Aucune écriture n'est implémentée dans cette version.

D'où viennent les libellés
--------------------------
Trois sources concordantes quand elles existent :

* la liste de points officielle Dimplex / Glen Dimplex « Modbus RTU Anbindung »,
  édition 08/2023 (colonne `WPM_H`), valable pour les régulateurs WPM à partir de
  la version H50 — le contrôleur de cette installation tourne en `WPM_H_55` ;
* les pages HTML du plugin web NWPM du régulateur lui-même (`h_outputs.html`,
  `h_inputs.html`), qui affichent chaque variable avec son libellé allemand à côté
  de son indice (`var(0,TYPE,INDEX)`, mêmes indices que la table SNMP). Ces pages
  décodent aussi les codes : `h_index.html` pour le défaut, l'état et le blocage,
  `h_history.html` pour la cause rangée dans les mémoires d'alarmes — cette
  dernière liste est transcrite dans `ALARM_MEMORY_CODES` (voir § 17 de
  `DECISIONS.md`) ;
* les **notices constructeur de l'appareil**, ajoutées le 16/10/2026 : le manuel
  d'utilisation « WärmepumpenManager » (§ 8.1 Réglages, § 8.2 Caractéristiques
  d'exploitation, § 8.3 Historique, § 9.2 Messages de dysfonctionnements) et les
  instructions de montage et de mise en service (§ 5 Pré-configuration, § 6
  Configuration, § 5.5.3 table des défauts). Les deux décrivent l'afficheur mural
  N14 « für WPM 2007 » de cette installation, dont les menus ont été photographiés
  écran par écran et recoupés avec une lecture SNMP le même jour.

Un registre que ces sources laissent sans libellé garde un nom descriptif
(« sans libellé ») : c'est un choix, pas un oubli. Voir `DECISIONS.md` (§ 4, § 10
et § 14).

Ce que l'appareil contient : deux cartes, pas une
-----------------------------------------------
Le contrôleur qui répond en SNMP n'est pas le régulateur : c'est la **carte
réseau** Carel pCOWeb (`PCO100WB0`, l'agent SNMP de l'OID 9839) enfichée sur le
régulateur. Le régulateur du WPM 2006/2007 est un **Carel pCO3**. Deux indices
concordants, et aucun document Dimplex ne le nomme — c'est dit ainsi :

* un réparateur cherche le « Elektronikschema zu Dimplex WPM 2007plus > Carel
  PCO 3 » sur un forum de dépannage, pour la même série de machines ;
* et surtout : la **documentation Carel du pCO3 publie exactement le bornier J8**
  que l'annexe A-XII du manuel WPM imprime pour cette installation (voir
  `J8_PINOUT`) — `J8-1 ID13H`, `J8-2 ID13`, `J8-3 IDC13`, `J8-4 ID14`,
  `J8-5 ID14H`. C'est ce bornier que `TERMINALS` désigne pour les deux
  pressostats (indices 54 et 53).

Ce que cette documentation ajoute, et qui compte pour lire ces entrées (notice
technique pCO3, doc `+050003290` rév. 1.6, p. 12 ; manuel de la gamme pCO pour
les temps de détection) :

* les entrées numériques sont **opto-isolées** ; `J8` et `J19` appartiennent à
  la **catégorie III 230 Vac**, les autres (`J5`, `J7`, `J20`) à la
  **catégorie I 24 Vac/Vdc** ;
* `ID13` et `ID14` **partagent le commun `IDC13`** : les deux voies sont donc
  forcément à la même tension, et le bornier porte les deux formes de chacune
  (24 V sur `ID13`/`ID14`, 230 V sur `ID13H`/`ID14H`) ;
* **temps minimal de détection d'une impulsion** : ≈ 200 ms sur un contact
  normalement ouvert, ≈ 400 ms sur un contact normalement fermé. Une fausse
  ouverture vue par le régulateur dure **au moins 400 ms** : l'étage `fast`
  de cette intégration (30 s par défaut) publie un état, jamais des impulsions,
  et ne peut donc pas suivre un défaut de cet ordre — c'est écrit dans
  `DECISIONS.md` § 16, et c'est le rôle d'une veille dédiée ;
* Carel demande explicitement d'**éloigner les câbles de sonde et d'entrée
  numérique des câbles de puissance et des charges inductives** : la
  perturbation électromagnétique est documentée par le constructeur de la carte,
  pas supposée ici.

Lire l'appareil depuis son afficheur
------------------------------------
Trois niveaux de menu, atteints uniquement par des combinaisons de touches — il
n'existe aucun code d'accès (le seul code du manuel est celui du télédiagnostic) :

* **menu utilisateur** (`Choix` → Réglages / Caract. exploitation / Historique) :
  tenir MENU appuyée quelques secondes — le manuel § 8.1 écrit « env. 5 secondes »,
  le guide rapide relié au même document écrit « MENU ou ESC, 2 secondes » ;
* **pré-configuration** (mise en service) : ECHAP + MENU simultanément, env. 5 s —
  sortie par ECHAP ;
* **niveau étendu, réservé aux professionnels** : MENU + ENTREE simultanément,
  env. 5 s.

**Le menu `Choix` et sa numérotation (relevés sur l'afficheur, 16/10/2026).**
Le menu de niveau utilisateur compte trois entrées ; le niveau professionnel en
ajoute quatre, et l'afficheur les **numérote** — ce que la notice ne donne jamais :

| N° | Entrée | Niveau |
|---|---|---|
| 1 | `REGLAGES` | utilisateur |
| 2 | `CARACT.EXPLOIT` | utilisateur |
| 3 | `HISTORIQUE` | utilisateur |
| 4 | `SORTIES` | professionnel |
| 5 | `ENTREES` | professionnel |
| 6 | `FONC. SPECIALE` | professionnel |
| 7 | `MODEM` | professionnel |

**Menus `SORTIES` et `ENTREES` : un contrôle direct sur l'écran.** L'afficheur
écrit « Arrêt / Marche » en face de chaque sortie et « Contact ouvert / fermé » en
face de chaque entrée numérique — les deux pressostats `F4` (haute pression) et
`F5` (basse pression) sont donc lisibles **sans SNMP**, machine en marche. C'est le
geste le plus simple pour voir si une entrée décroche sur place.

**Télédiagnostic : le menu `MODEM` est renseigné sur cette installation** (relevé
du 16/10/2026) — `Protocole` = `Local`, `Adresse` = `001`, `Débit en bauds` =
`19200`, `Mode selection` = `TONALITE`, `Nombre sonneries avant réponse` = `1`,
`Mot de passe` = `1234`. La notice § 9 prévoit exactement cette adresse `001` et un
code dans la plage `0…1234…9999` : le raccordement à distance est donc **armé**, et
c'est un moyen de lire la mémoire de défauts sans se déplacer. Le code appartient à
l'appareil, pas à une personne.

Le guide rapide ajoute deux gestes utiles : ESC tenue 3 s ramène à l'affichage
standard, et une touche tenue 5 s active ou coupe le verrouillage du clavier.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable

DOMAIN = "carel_pcoweb"
NAME = "Carel pCOWeb"
MANUFACTURER = "Carel"
MODEL = "pCOWeb (CAREL PCOETH)"

# --- Configuration ---------------------------------------------------------
CONF_HOST = "host"
CONF_PORT = "port"
CONF_COMMUNITY = "community"
CONF_SCAN_FAST = "scan_interval_fast"
CONF_SCAN_SLOW = "scan_interval_slow"
CONF_SYS_DESCR = "sys_descr"
# --- Écriture (0.9.0, 19/10/2026) ------------------------------------------
# Deux réglages distincts, et deux seulement :
#
#   * `enable_writes` — la porte. Tant qu'elle est fermée, la plateforme
#     `number` n'est même pas créée : aucune entité écrivable n'existe dans
#     Home Assistant. C'est un choix, pas une commodité — une entité absente
#     ne peut pas être écrite par un automatisme ni par une erreur de clic.
#   * `write_community` — la communauté RW du contrôleur. Elle est SÉPARÉE de
#     la communauté de lecture : la lecture reste sur la communauté RO, et la
#     communauté d'écriture reste hors du chemin de scrutation (voir
#     DECISIONS.md § 6). Un contrôleur d'usine porte `carel` en RW et `public`
#     en RO, mais rien ne l'impose : d'où le réglage.
CONF_ENABLE_WRITES = "enable_writes"
CONF_WRITE_COMMUNITY = "write_community"

DEFAULT_PORT = 161
# Communauté RO du contrôleur : elle ne permet aucune écriture.
DEFAULT_COMMUNITY = "public"
# Communauté RW d'usine de la carte pCOWeb. Elle n'est utilisée que par les
# entités de la plateforme `number`, et seulement si `enable_writes` est coché.
DEFAULT_WRITE_COMMUNITY = "carel"
# Fermée par défaut : une mise à jour de l'intégration n'arme pas l'écriture.
DEFAULT_ENABLE_WRITES = False
DEFAULT_SCAN_FAST = 30
DEFAULT_SCAN_SLOW = 300
# Plancher volontaire : la carte est un ARM 16 Mo. Mesure du 15/10/2026 :
# ~10-15 ms de CPU par variable, indépendamment du regroupement des requêtes.
MIN_SCAN_FAST = 10

# --- OID d'identité -------------------------------------------------------
OID_SYS_DESCR = "1.3.6.1.2.1.1.1.0"
OID_SYS_UPTIME = "1.3.6.1.2.1.1.3.0"
OID_IF_PHYS_ADDRESS = "1.3.6.1.2.1.2.2.1.6"
# Registre connu (température circuit) : sert à reconnaître un pCOWeb.
OID_CAREL_PROBE = "1.3.6.1.4.1.9839.2.1.2.29.0"

TIER_FAST = "fast"
TIER_SLOW = "slow"

# Frontière, dans la table digitale (`…9839.2.1.1.<index>.0`), entre une E/S
# CÂBLÉE et un RÉGLAGE.
#
# Jusqu'à 99, les emplacements de cette table sont des entrées et des sorties
# qui existent physiquement : le bornier `N1-J5/J7/J8` (entrées `ID<n>`) et
# `N1-J12…J18` (sorties `NO<n>`) les porte, et une borne se vérifie sur le
# schéma de raccordement. À partir de 100, ce sont des paramètres de
# configuration — `.1[102]` « type de commutation du pressostat HP
# (Oeffner/Schliesser) », `.1[103]` idem pour la basse pression,
# `.1[106]` optimisation de la pompe de chauffage. **Un réglage n'a pas de
# borne** : le bornier ne dit rien de lui, et exiger une borne pour un réglage
# ferait inventer un câblage.
#
# Frontière OBSERVÉE sur cette installation, pas une règle publiée par le
# constructeur : c'est pourquoi elle est nommée ici plutôt que codée en dur
# dans un test.
FIRST_SETTING_INDEX = 100

# --- Codes du régulateur (WPM_H_55) ---------------------------------------
# Trois registres analogiques portent un code numérique. Chaque table est
# transcrite depuis la colonne `WPM_H` de la liste de points 08/2023, complétée
# par le document « Datenpunktliste » du régulateur (§ 5.5.1 à 5.5.3).
# Le libellé allemand d'origine est conservé en commentaire pour pouvoir
# remonter à la source.
STATUS_CODES: dict[str, str] = {
    "0": "Arrêt",  # Aus
    "1": "PAC en marche — chauffage",  # Wärmepumpe Ein Heizen
    # La liste de points donne le même texte pour 1 et 2 ; le code 2 existe
    # comme variante distincte dans la table H_55.
    "2": "PAC en marche — chauffage (variante 2)",
    "3": "PAC en marche — piscine",  # Wärmepumpe Ein Schwimmbad
    "4": "PAC en marche — ECS",  # Wärmepumpe Ein Warmwasser
    "5": "Chauffage + 2ᵉ générateur",  # + 2.Wärmeerzeuger
    "6": "Piscine + 2ᵉ générateur",
    "7": "ECS + 2ᵉ générateur",
    "8": "Pré-marche pompe primaire",  # Primärpumpenvorlauf
    "9": "Ringage chauffage",  # Heizung Spülen
    # Le code 10 ne dit pas la cause : il dit que le régulateur bloque la PAC et
    # que la cause est dans le registre des blocages `.2[94]` (voir `LOCK_CODES`).
    # Vérifié sur les relevés du 17/10/2026 : les deux occurrences d'un état 10
    # portaient `.2[94]` = 7 (EVU-Sperre), avec l'entrée de blocage EVU active.
    "10": "Blocage (voir code de blocage)",  # Sperre
    "11": "Limite de service basse",  # Untere Einsatzgrenze
    "12": "Seuil basse pression",  # Niederdruckgrenze
    "13": "Coupure basse pression",  # Niederdruckabschaltung
    "14": "Sécurité haute pression",  # Hochdrucksicherung
    "15": "Anti-cyclage",  # Schaltspielsperre
    "16": "Temps d'arrêt minimal",  # Mindeststandzeit
    "17": "Charge réseau (EVU)",  # Netzbelastung
    "18": "Surveillance du débit",  # Durchflussüberwachung
    "19": "2ᵉ générateur seul",  # 2.Wärmeerzeuger
    "20": "Basse pression eau glycolée",  # Niederdruck Sole
    "21": "PAC en marche — dégivrage",  # Wärmepumpe Ein Abtauen
    "22": "Limite de service haute",  # Obere Einsatzgrenze
    "23": "Blocage externe",  # Sperre Extern
    "24": "Mode rafraîchissement",  # Betriebsmodus Kühlung
    "25": "Protection antigel froid",  # Frostschutz Kälte
    "26": "Limite de départ",  # Vorlaufgrenze
    "27": "Garde point de rosée",  # Taupunktwächter
    "28": "Point de rosée",  # Taupunkt
    "29": "Rafraîchissement passif",  # Kühlen passiv
}

FAULT_CODES: dict[str, str] = {
    # Cette table décode le registre des défauts `.2[13]` (Störmeldungen). Elle
    # ne décode PAS la mémoire des alarmes : celle-ci range un numéro dans la
    # liste d'alarmes du régulateur, qui est une autre table — voir
    # `ALARM_MEMORY_CODES`. Les deux numérotent les mêmes noms différemment
    # (« Haute pression » vaut 17 ici et 6 là), et c'est ce qui avait fait
    # paraître contradictoires l'écran « Mém. alarmes » et le registre.
    #
    # Source : liste de points 08/2023, colonne `WPM_H` (défauts 0, 3…23).
    # Quatre valeurs de plus (18, 21, 22, 30) viennent de la page `h_index.html`
    # du plugin NWPM, seule source qui les nomme ; elle est d'accord avec la
    # liste de points sur toutes les autres lignes. Les deux états `1` et `2`
    # qu'elle nomme aussi (« limite d'utilisation manuelle », « démarrage rapide
    # manuel ») ne sont pas repris : ce ne sont pas des défauts.
    "0": "Aucun défaut",  # kein Fehler
    "3": "Charge compresseur",  # Last Verdichter
    "4": "Codage",  # Codierung
    "5": "Basse pression",  # Niederdruck
    "6": "Protection antigel",  # Frostschutz
    "7": "Sonde extérieure — court-circuit ou rupture",
    "8": "Sonde retour — court-circuit ou rupture",
    "9": "Sonde ECS — court-circuit ou rupture",
    "10": "Sonde antigel — court-circuit ou rupture",
    "11": "Sonde circuit 2 — court-circuit ou rupture",
    "12": "Sonde protection gel — court-circuit ou rupture",
    "13": "Basse pression eau glycolée",  # Niederdruck Sole
    "14": "Protection moteur primaire",  # Motorschutz Primär
    "15": "Débit",  # Durchfluss
    "16": "Eau chaude sanitaire",  # Warmwasser
    "17": "Haute pression",  # Hochdruck
    "18": "Blocage par entrée digitale",  # dig. Sperreingang — page plugin seule
    "19": "Thermostat gaz chaud",  # Heissgasthermostat
    "20": "Limite de service rafraîchissement",  # Einsatzgrenze Kühlung
    "21": "Régulateur 2",  # Regler 2 — page plugin seule
    "22": "Sonde du régulateur 2",  # Fühler Regler 2 — page plugin seule
    "23": "Écart de température",  # Temperatur Differenz
    "30": "Extension E/S",  # EA-Erweiterung — page plugin seule
}

# --- Liste d'alarmes du régulateur : le décodage de la mémoire des alarmes ---
# ATTENTION : ce n'est PAS la table des codes de défaut ci-dessus. Le sixième
# emplacement d'une mémoire d'alarmes (`.2[78]` et `.2[84]`) range un numéro
# dans la LISTE D'ALARMES du régulateur, et cette liste numérote autrement :
# « Haute pression » y vaut 6, alors que la table des défauts la place à 17.
#
# Ce qui tranche, et qui ferme la question laissée ouverte le 16/10/2026 : les
# pages web du plugin NWPM livrées avec le WPM décodent elles-mêmes ces deux
# emplacements, avec exactement cette liste — `http/index/h_history.html` teste
# `var(0,2,78)` et `var(0,2,84)` et écrit le libellé du défaut. La table est
# identique dans les trois paquets disponibles (`h12 A149` de 2013, `h13` et
# `h13_Hx` de 2021). Recoupement décisif : l'écran « Historique > Mém. alarmes »
# affichait « Haute pression » face au code 6 (relevé du 16/10/2026), ce que
# cette liste explique et que la table des défauts ne pouvait pas expliquer.
#
# Libellés allemands repris de `http/lang/de_language.js`, français de
# `fr_language.js` du même paquet.
ALARM_MEMORY_CODES: dict[str, str] = {
    "0": "Codage",  # AlarmCodierung
    "1": "Protection antigel",  # Frostschutz
    "2": "Basse pression",  # Niederdruck
    "3": "Charge compresseur",  # Last Verdichter
    "4": "Basse pression eau glycolée",  # Niederdruck Sole
    # La page dédouble ce code selon `.1[142]` : ventilateur quand il vaut 0,
    # pompe primaire quand il vaut 1. Ce registre n'est pas lu ici, donc les
    # deux causes sont nommées au lieu d'en choisir une.
    "5": "Protection moteur (ventilateur ou pompe primaire)",
    "6": "Haute pression",  # Hochdruck — vérifié face à l'écran le 16/10/2026
    "7": "Débit",  # Durchfluss
    "8": "Thermostat gaz chaud",  # Heissgasthermostat
    "9": "Écart de température",  # Temperaturdifferenz
    "10": "Eau chaude sanitaire",  # Warmwasser
    "11": "Entrée de blocage digitale",  # dig. Sperreingang
    "12": "Limite de service",  # Einsatzgrenze
    "13": "Régulateur 2",  # Regler 2
    "14": "Sonde du régulateur 2",  # Fühler Regler 2 (la page teste aussi 15)
    "15": "Sonde du régulateur 2",  # Fühler Regler 2
    "16": "Sonde retour",  # Ruecklauffuehler
    "17": "Sonde ECS",  # Warmwasserfuehler
    "18": "Sonde antigel",  # Frostschutzfuehler
    "19": "Sonde du 2e circuit de chauffage",  # Fuehler Heizkreis 2
    "20": "Température hors gel",  # Eingefrierschutztemperatur
}

LOCK_CODES: dict[str, str] = {
    # La liste de points ne nomme pas la valeur 0 (comme pour les deux tables
    # ci-dessus, où 0 = « rien ») : 1 à 7 sont nommées, 0 signifie aucun blocage.
    "0": "Aucun blocage",
    "1": "Température extérieure",  # Außentemperatur
    "2": "Bivalent alternatif",  # Bivalent-Alternativ
    "3": "Bivalent régénératif",  # Bivalent-Regenerativ
    "4": "Retour",  # Rücklauf
    "5": "ECS",  # Warmwasser
    "6": "Contrôle système",  # Systemkontrolle
    "7": "Blocage réseau (EVU)",  # EVU-Sperre
}


@dataclass(frozen=True)
class CarelVariable:
    """Une variable du contrôleur, avec sa conversion en valeur Home Assistant."""

    key: str
    oid: str
    name: str
    tier: str = TIER_FAST
    scale: float = 1.0
    unit: str | None = None
    device_class: str | None = None
    state_class: str | None = None
    binary: bool = False
    binary_class: str | None = None
    # Valeur brute considérée comme "allumée" (binary_sensor).
    on_values: tuple[str, ...] = ("1",)
    # Correspondance brute -> texte (capteurs à états).
    enums: dict[str, str] = field(default_factory=dict)
    # Registre composite : quelques emplacements qu'il faut lire ENSEMBLE pour
    # n'en faire qu'une valeur (une mémoire d'alarmes est stockée en six
    # emplacements consécutifs). `oid` reste le premier d'entre eux — la lecture
    # simple et le test d'unicité des registres gardent donc leur sens — et
    # `combine` fabrique la valeur à partir des bruts de tous les `oids`.
    extra_oids: tuple[str, ...] = ()
    combine: Callable[[dict[str, Any]], Any] | None = None
    # Réglage ÉCRIVABLE exposé en entité `number` (0.9.0, 19/10/2026).
    #
    # La valeur native est `brut - number_offset` : le décalage de courbe du
    # régulateur se lit « niveau = brut − 19 », convention publiée par le
    # constructeur ET retrouvée sur le registre miroir `.2[11]` du régulateur
    # lui-même (`miroir = 10 × (brut − 19)`, mesuré sur huit valeurs le
    # 19/10/2026). Les bornes sont celles de l'interface vendeur
    # (`?script:var(0,3,1,0,38)`), pas une plage devinée.
    #
    # `number=True` n'arme rien à lui seul : la plateforme `number` n'existe que
    # si l'option `enable_writes` de l'entrée de configuration est cochée.
    number: bool = False
    number_offset: float = 0.0
    number_min: float = 0.0
    number_max: float = 0.0
    number_step: float = 1.0

    # Commutateur ÉCRIVABLE exposé en entité `switch` (0.10.0, 20/10/2026).
    #
    # Reprise exacte des deux interrupteurs YAML `platform: snmp` de
    # `/config/switch.yaml`, qui écrivaient déjà avec la communauté RW `carel` :
    #
    #   * `dimplex.switch.auto`           `.3[6]`, `payload_on: 1`, `payload_off: 0` ;
    #   * `dimplex.switch.highpressure.reset` `.1[79]`, `payload_on: 0`,
    #     `payload_off: 1` — inversion VOULUE et conservée telle quelle.
    #
    # `switch_on_raw` sert à la fois d'état logique (« allumé ») et de valeur
    # écrite par `turn_on` ; `switch_off_raw` de valeur écrite par `turn_off`.
    # Les deux registres ne partagent donc pas la même convention, et c'est
    # précisément pourquoi elle est portée par la donnée, pas par le code.
    switch: bool = False
    switch_on_raw: int = 1
    switch_off_raw: int = 0
    # Bouton MOMENTANÉ (0.11.0, 20/10/2026) : une impulsion, pas un niveau.
    #
    # `button_pulse_raw` est écrit, puis `button_rest_raw` après une attente
    # courte (voir `PULSE_SECONDS` dans `button.py`). C'est le modèle juste pour
    # un ordre du type « réinitialiser » : l'ancien interrupteur YAML laissait la
    # valeur active (1) écrite indéfiniment, ce qui n'est pas un bouton poussoir.
    button: bool = False
    button_pulse_raw: int = 1
    button_rest_raw: int = 0
    # `entity_id` du YAML d'origine. Il est réattribué à l'entité de
    # l'intégration pour que les tableaux de bord et l'automatisation « Alarme HP
    # Dimplex » (qui fait `switch.turn_off`) continuent de fonctionner sans être
    # modifiés — un changement d'`entity_id` casserait les deux silencieusement.
    legacy_entity_id: str | None = None
    # Sélecteur ÉCRIVABLE exposé en entité `select` (0.12.0, 22/10/2026).
    #
    # Le registre visé est le mode de fonctionnement du régulateur (`.3[6]`),
    # que la liste de points Dimplex 08/2023 nomme `BA_aktiv` — « Betriebsmodus »,
    # R/W, bornes 0…6. Il est donc écrivable, et c'est déjà par lui que
    # `switch.yaml` changeait Auto/arrêt (`1`/`0`). Les options du sélecteur sont
    # tirées de `enums` : le sélecteur et le capteur `mode` ne peuvent pas se
    # contredire sur le sens d'un code, et aucun libellé n'est recopié.
    select: bool = False

    @property
    def oids(self) -> tuple[str, ...]:
        """Tous les registres à lire pour cette variable."""
        return (self.oid, *self.extra_oids)

    def value(self, readings: dict[str, Any]) -> Any:
        """Valeur d'entité, à partir des bruts lus pour l'étage de cette variable."""
        if self.combine is not None:
            return self.combine(readings)
        return self.convert(readings.get(self.oid))

    def convert(self, raw: Any) -> float | int | str | None:
        """Convertit la valeur brute lue sur le contrôleur."""
        if raw is None:
            return None
        text = str(raw).strip()
        if not text:
            return None
        if text in ("No Such Instance currently exists at this OID",
                    "No Such Object currently exists at this OID",
                    "No Such Instance", "No Such Object"):
            return None
        if self.enums:
            return self.enums.get(text)
        try:
            number = float(text) * self.scale
        except ValueError:
            return None
        if self.scale == 0.1:
            return round(number, 1)
        if self.scale in (1.0, 0.01):
            return int(round(number))
        return round(number, 3)

    def is_on(self, raw: Any) -> bool | None:
        """État logique d'un binary_sensor."""
        if raw is None:
            return None
        return str(raw).strip() in self.on_values

    def is_switch_on(self, raw: Any) -> bool | None:
        """État logique d'un commutateur écrivable, comparé à `switch_on_raw`.

        On ne réutilise pas `on_values` : un `switch` n'a que deux états, et
        l'égalité stricte à la valeur brute allumée évite qu'une valeur
        inattendue (3, `No Such Instance`) passe pour « allumé ».
        """
        if raw is None:
            return None
        try:
            return int(str(raw).strip()) == self.switch_on_raw
        except (TypeError, ValueError):
            return None

    def switch_raw(self, turn_on: bool) -> int:
        """Valeur brute à écrire pour allumer ou éteindre le commutateur."""
        return self.switch_on_raw if turn_on else self.switch_off_raw

    def number_value(self, raw: Any) -> float | None:
        """Niveau d'un réglage `number`, à partir du registre brut.

        Le registre porte une valeur brute bornée (0…38 pour le décalage de
        courbe) ; l'entité expose le niveau tel que l'afficheur le montre
        (`brut − 19`, donc −19…+19).
        """
        if raw is None:
            return None
        try:
            return int(str(raw).strip()) - self.number_offset
        except (TypeError, ValueError):
            return None

    def number_raw(self, level: Any) -> int:
        """Valeur brute à écrire pour un niveau natif donné.

        Le calcul est centralisé ici pour que la conversion soit testable sans
        Home Assistant — et pour qu'un changement d'offset ne se retrouve pas
        recopié à trois endroits dans la plateforme.
        """
        brut = int(round(float(level) + self.number_offset))
        minimum = int(round(self.number_min + self.number_offset))
        maximum = int(round(self.number_max + self.number_offset))
        if not minimum <= brut <= maximum:
            raise ValueError(
                f"{self.key}: niveau {level} hors bornes "
                f"({self.number_min}…{self.number_max})"
            )
        return brut

    @property
    def select_options(self) -> tuple[str, ...]:
        """Options d'un sélecteur, dans l'ordre des codes bruts.

        Tirées de `enums` — la table qui sert déjà au capteur — pour qu'un seul
        endroit décide du sens d'un code. L'ordre suit le code brut (0, 1, 2…),
        pas l'ordre d'écriture du dictionnaire : c'est celui que le régulateur
        parcourt avec sa touche « Modus ».
        """
        paires: list[tuple[int, str]] = []
        for code, label in self.enums.items():
            try:
                paires.append((int(code), label))
            except (TypeError, ValueError):
                continue
        return tuple(label for _, label in sorted(paires))

    def select_option(self, raw: Any) -> str | None:
        """Option affichée par un sélecteur, à partir du registre brut.

        Un code absent de la table rend `None` (état « inconnu ») au lieu d'un
        libellé inventé : si le régulateur est dans un mode non catalogué — le
        refroidissement, par exemple — l'entité le dit au lieu de mentir.
        """
        option = self.convert(raw)
        return option if isinstance(option, str) else None

    def select_raw(self, option: str) -> int:
        """Code brut à écrire pour l'option choisie.

        Refuse une option qui n'est pas dans la table : c'est le garde-fou qui
        empêche d'envoyer au régulateur un code jamais observé.
        """
        for code, label in self.enums.items():
            if label == option:
                try:
                    return int(code)
                except (TypeError, ValueError):
                    break
        raise ValueError(
            f"{self.key}: mode inconnu « {option} » "
            f"(attendu : {', '.join(self.select_options)})"
        )


def _v(key, oid, name, **kwargs) -> CarelVariable:
    return CarelVariable(key=key, oid=oid, name=name, **kwargs)


def _alarm_memory_reader(first_index: int) -> Callable[[dict[str, Any]], str | None]:
    """Lecteur d'une mémoire d'alarmes : six emplacements consécutifs de la table 2.

    Mise au jour le 16/10/2026 en comparant l'écran « Historique > Mém. alarmes »
    de l'afficheur mural à la lecture SNMP du même moment : les six valeurs
    coïncident avec l'heure, la minute, l'année, le mois, le jour et un code.

    Depuis le 19/10/2026, ce code est **nommé** avec `ALARM_MEMORY_CODES` — la
    liste d'alarmes du régulateur, que ses propres pages web utilisent pour
    décoder ces deux emplacements. C'est une autre numérotation que
    `FAULT_CODES` : « Haute pression » y vaut 6, et l'écran affichait bien
    « Haute pression » face à ce 6. Le code brut reste écrit dans la phrase,
    pour qu'un décalage futur entre la table et l'appareil reste visible.

    La fonction renvoie une phrase de la forme `JJ/MM/AA HH:MM · Haute pression
    (code 6)`, ou `JJ/MM/AA HH:MM · code 42` pour un code absent de la liste, ou
    `None` quand la mémoire est vide.
    """

    def lire(readings: dict[str, Any]) -> str | None:
        bruts = [readings.get(f"1.3.6.1.4.1.9839.2.1.2.{first_index + offset}.0")
                 for offset in range(6)]
        try:
            heure, minute, annee, mois, jour, code = (int(str(valeur).strip())
                                                      for valeur in bruts)
        except (TypeError, ValueError):
            return None
        if (heure, minute, annee, mois, jour) == (0, 0, 0, 0, 0):
            return None
        quand = f"{jour:02d}/{mois:02d}/{annee:02d} {heure:02d}:{minute:02d}"
        nom = ALARM_MEMORY_CODES.get(str(code))
        if nom is None:
            return f"{quand} · code {code}"
        return f"{quand} · {nom} (code {code})"

    return lire


# Modes de fonctionnement du régulateur — table partagée par le capteur `mode`
# et le sélecteur `operating_mode`.
#
# La SEULE correspondance mesurée est `1` = Automatique (écran « Réglages > Mode
# de fonct. » photographié le 16/10/2026, registre lu au même instant). Les codes
# `0`, `2`, `3` et `4` sont ceux exposés jusqu'ici, sans observation directe : le
# sélecteur les écrit parce que la liste de points 08/2023 déclare `BA_aktiv`
# R/W sur 0…6, mais leur libellé reste à confirmer à l'afficheur (voir
# DECISIONS.md § 23). Un code non observé — le refroidissement — reste dehors.
MODE_ENUMS: dict[str, str] = {
    "0": "Été",
    "1": "Automatique",
    "2": "Vacances",
    "3": "Fête",
    "4": "2e générateur de chaleur",
}

# --- Table des variables (vérifiée sur le contrôleur le 15/10/2026) --------
# Table "ang" (analogique, 1.3.6.1.4.1.9839.2.1.2) : températures stockées x10.
# Table "dig" (digital,   1.3.6.1.4.1.9839.2.1.1) : 0/1 (0 = repos, 1 = marche).
# Table "int" (entier,    1.3.6.1.4.1.9839.2.1.3) : modes et consignes.
#
# Les codes d'état / défaut / blocage (2.1.2.13, .14 et .94) sont dans l'étage
# rapide : ce sont les trois valeurs qui expliquent ce que fait la machine à
# l'instant présent, et elles ne coûtent aucune requête supplémentaire (les
# seize variables rapides tiennent dans un seul GET groupé).
VARIABLES: tuple[CarelVariable, ...] = (
    _v("outside_temperature", "1.3.6.1.4.1.9839.2.1.2.27.0", "Outside temperature",
       scale=0.1, unit="\u00b0C", device_class="temperature", state_class="measurement"),
    _v("circuit_setpoint", "1.3.6.1.4.1.9839.2.1.2.28.0", "Heating circuit 1 return setpoint",
       scale=0.1, unit="\u00b0C", device_class="temperature", state_class="measurement"),
    _v("return_temperature", "1.3.6.1.4.1.9839.2.1.2.29.0", "Heating circuit 1 return temperature (R2)",
       scale=0.1, unit="\u00b0C", device_class="temperature", state_class="measurement"),
    _v("flow_temperature", "1.3.6.1.4.1.9839.2.1.2.31.0", "Heat pump flow temperature (R9)",
       scale=0.1, unit="\u00b0C", device_class="temperature", state_class="measurement"),
    # L'appareil propose SIX modes de fonctionnement (notice utilisateur § 5 :
    # Refroidissement, Été, Automatique, Vacances, Fête, 2e générateur de chaleur).
    # L'ordre du cycle affiché diffère d'un document à l'autre — § 5 du manuel et
    # guide rapide ne listent pas les modes dans le même ordre — il ne donne donc PAS
    # le codage. Le seul ancrage est mesuré : le 16/10/2026, l'écran « Réglages >
    # Mode de fonct. » affichait « Auto » alors que ce registre valait 1.
    # Les libellés reprennent la lettre de la notice ; les codes sont ceux exposés
    # jusqu'ici, inchangés. Le sixième mode (Refroidissement) ne s'active qu'avec un
    # régulateur de rafraîchissement raccordé, absent ici : son code n'est pas
    # vérifié et n'est donc PAS inscrit ci-dessous — un code deviné ferait passer
    # une supposition pour un fait.
    #
    # Cette table sert DEUX entités : le capteur `mode` (lecture) et le sélecteur
    # `operating_mode` (écriture, plateforme `select`). Une seule table, donc un
    # seul sens par code — recopier les libellés dans la plateforme aurait laissé
    # deux endroits diverger.
    _v("mode", "1.3.6.1.4.1.9839.2.1.3.6.0", "Operating mode",
       device_class="enum", enums=MODE_ENUMS),
    _v("status_code", "1.3.6.1.4.1.9839.2.1.2.14.0", "Status code",
       device_class="enum", enums=STATUS_CODES),
    _v("fault_code", "1.3.6.1.4.1.9839.2.1.2.13.0", "Fault code",
       device_class="enum", enums=FAULT_CODES),
    _v("lock_code", "1.3.6.1.4.1.9839.2.1.2.94.0", "Lock code",
       device_class="enum", enums=LOCK_CODES),
    _v("compressor", "1.3.6.1.4.1.9839.2.1.1.80.0", "Compressor 1 running", binary=True,
       binary_class="running", enums={"0": "off", "1": "on"}),
    _v("fan_primary_pump", "1.3.6.1.4.1.9839.2.1.1.82.0", "Fan / primary pump (M11)", binary=True,
       binary_class="running", enums={"0": "off", "1": "on"}),
    _v("heating_pump", "1.3.6.1.4.1.9839.2.1.1.84.0", "Heating pump (M13)", binary=True,
       binary_class="running", enums={"0": "off", "1": "on"}),
    _v("additional_pump", "1.3.6.1.4.1.9839.2.1.1.88.0", "Additional circulator (M16)", binary=True,
       binary_class="running", enums={"0": "off", "1": "on"}),
    _v("fuelbackup", "1.3.6.1.4.1.9839.2.1.1.83.0", "Fuel backup heater", binary=True,
       binary_class="running", enums={"0": "off", "1": "on"}),
    _v("highpressure", "1.3.6.1.4.1.9839.2.1.1.54.0", "High pressure alarm", binary=True,
       binary_class="problem", enums={"0": "OK", "1": "ALARM"}),
    _v("lowpressure", "1.3.6.1.4.1.9839.2.1.1.53.0", "Low pressure alarm", binary=True,
       binary_class="problem", enums={"0": "OK", "1": "ALARM"}),
    _v("evu", "1.3.6.1.4.1.9839.2.1.1.56.0", "Utility lock (EVU)", binary=True, enums={"0": "no", "1": "yes"}),

    # --- Compteurs d'heures et valeurs lentes ------------------------------
    # Les quatre compteurs ci-dessous sont confirmés par une TROISIÈME source
    # depuis le 16/10/2026 : les menus « Historique » de l'afficheur mural
    # (élément de commande N14) affichent le libellé et la valeur, et la valeur
    # lue coïncide exactement avec le registre SNMP (photos horodatées du
    # 16/10/2026 10:40, recoupées avec la lecture SNMP du même instant).
    _v("compressor_runtime", "1.3.6.1.4.1.9839.2.1.2.64.0", "Compressor runtime",
       tier=TIER_SLOW, unit="h", state_class="total_increasing"),
    # 2.1.2.66 = même sortie M11 vue en heures : l'afficheur la nomme
    # « Ventilateur, Durée de fonct. » (24265 h), la page h_outputs.html du
    # plugin NWPM « Ventilator/Primärpumpe ». Deux sources disent donc
    # « ventilateur », ce qui confirme le nom retenu ici.
    _v("fan_runtime", "1.3.6.1.4.1.9839.2.1.2.66.0", "Fan runtime",
       tier=TIER_SLOW, unit="h", state_class="total_increasing"),
    _v("fuelbackup_runtime", "1.3.6.1.4.1.9839.2.1.2.67.0", "Fuel backup runtime",
       tier=TIER_SLOW, unit="h", state_class="total_increasing"),
    # 2.1.2.68 = Heizungspumpe (M13) : ce n'est pas la pompe à chaleur
    # (le compresseur est compté en 2.1.2.64), c'est la pompe de chauffage.
    # L'afficheur écrit « Pompe chauffage, Durée de fonct. » (29283 h), ce qui
    # ferme le doute : une entité Home Assistant qui afficherait ce compteur
    # comme « heures pompe à chaleur » porte un nom faux.
    _v("heatingpump_runtime", "1.3.6.1.4.1.9839.2.1.2.68.0", "Heating pump runtime (M13)",
       tier=TIER_SLOW, unit="h", state_class="total_increasing"),
    # ATTENTION — ce compteur n'est PAS la durée de marche du contrôleur (mesuré le
    # 16/10/2026). La carte annonce 361 jours, alors que son propre noyau déclare 23 h :
    # `/proc/uptime` lu par FTP donne 83 810 s et `/proc/stat` un démarrage au
    # 15/10/2026 15:53 (horloge de la carte, en avance de ~5,5 h sur l'heure réelle, soit
    # un allumage vers 10:25). L'agent SNMP calcule son `sysUpTime` sur une base fausse.
    # Le registre reste exposé comme TÉMOIN du défaut, avec un nom qui ne prétend rien.
    _v("controller_uptime", OID_SYS_UPTIME, "pCOWeb SNMP uptime counter (unreliable)",
       tier=TIER_SLOW, scale=0.01, unit="s", device_class="duration", state_class="total_increasing"),

    # --- Registres identifiés par la liste de points 08/2023 ----------------
    # Ces registres alimentaient le tableau de bord de diagnostic sous le nom
    # « Entrée analogique NN ». La liste de points officielle leur donne un nom
    # précis : ils reprennent ici ce nom, avec la sonde d'origine entre
    # parenthèses. Les valeurs franchement négatives (≈ −49 °C) signalent une
    # sonde non raccordée, pas une panne du contrôleur.
    _v("hotwater_temperature", "1.3.6.1.4.1.9839.2.1.2.30.0", "Hot water temperature (R3)",
       tier=TIER_SLOW, scale=0.1, unit="\u00b0C", device_class="temperature",
       state_class="measurement"),
    _v("circuit2_setpoint", "1.3.6.1.4.1.9839.2.1.2.32.0", "Heating circuit 2 setpoint",
       tier=TIER_SLOW, scale=0.1, unit="\u00b0C", device_class="temperature",
       state_class="measurement"),
    _v("circuit2_temperature", "1.3.6.1.4.1.9839.2.1.2.33.0", "Heating circuit 2 temperature (R5)",
       tier=TIER_SLOW, scale=0.1, unit="\u00b0C", device_class="temperature",
       state_class="measurement"),
    _v("circuit3_setpoint", "1.3.6.1.4.1.9839.2.1.2.34.0", "Heating circuit 3 setpoint",
       tier=TIER_SLOW, scale=0.1, unit="\u00b0C", device_class="temperature",
       state_class="measurement"),
    _v("circuit3_temperature", "1.3.6.1.4.1.9839.2.1.2.35.0", "Heating circuit 3 temperature (R13)",
       tier=TIER_SLOW, scale=0.1, unit="\u00b0C", device_class="temperature",
       state_class="measurement"),
    _v("room_temperature", "1.3.6.1.4.1.9839.2.1.2.36.0", "Room temperature (RT/RTH Econ)",
       tier=TIER_SLOW, scale=0.1, unit="\u00b0C", device_class="temperature",
       state_class="measurement"),
    _v("heating_pump_circuit2", "1.3.6.1.4.1.9839.2.1.1.90.0", "Heating pump circuit 2 (M15)",
       tier=TIER_SLOW, binary=True, binary_class="running", enums={"0": "off", "1": "on"}),
    # M22 : 91 = ouverture, 92 = fermeture (page h_outputs.html du plugin NWPM).
    _v("mixing_valve_circuit2", "1.3.6.1.4.1.9839.2.1.1.92.0", "Mixing valve circuit 2 — closing (M22)",
       tier=TIER_SLOW, binary=True, enums={"0": "off", "1": "on"}),

    # --- Registres sans libellé dans les deux sources -----------------------
    # Ni la liste de points 08/2023 ni les pages du plugin NWPM ne nomment ces
    # emplacements pour WPM_H_55 : la table des noms appartient au projet pCO
    # (EasyTools). Le nom reste donc descriptif, et ne prétend rien de plus.
    # Coût : étage lent, un seul GET groupé toutes les 5 min pour ces sept.
    # Attention : 2.1.2.27.0 (température extérieure) et 2.1.2.28.0 (consigne)
    # sont déjà ci-dessus ; l'ancien YAML les reprenait sous les noms
    # `integer27` et `integer28`, un doublon d'OID qui n'existe plus.
    #
    # `.2[7]` est exposé pour être OBSERVÉ, pas pour être nommé. C'est le seul
    # emplacement analogique qui porte encore une valeur vivante sans
    # explication : 18,1 °C au relevé du 19/10/2026 à 22:17 UTC, alors que la
    # sonde extérieure (`.2[27]`) était à 9,2 °C et le départ à 19,8 °C. Ni la
    # liste de points 08/2023, ni les pages du plugin NWPM, ni les notices ne
    # le nomment : le dossier `chauffage-dimplex` le classe « ≈ emplacement de
    # température générique ». Le publier dans Home Assistant met son histoire
    # à côté des températures déjà nommées, ce qui permet de trancher par
    # corrélation sur un cycle réel (démarrage compresseur, dégivrage, ECS)
    # sans rien écrire sur le contrôleur. Coût : un registre de plus dans le
    # GET groupé de l'étage lent, donc les trois requêtes par minute restent
    # inchangées.
    _v("analog_7", "1.3.6.1.4.1.9839.2.1.2.7.0", "Analog input 7 (unlabelled)",
       tier=TIER_SLOW, scale=0.1, state_class="measurement"),
    _v("analog_8", "1.3.6.1.4.1.9839.2.1.2.8.0", "Analog input 8 (unlabelled)",
       tier=TIER_SLOW, scale=0.1, state_class="measurement"),
    _v("curve_shift_mirror", "1.3.6.1.4.1.9839.2.1.2.11.0",
       "Heating curve shift mirror",
       tier=TIER_SLOW, scale=0.1, unit="K", state_class="measurement"),
    _v("analog_25", "1.3.6.1.4.1.9839.2.1.2.25.0", "Analog input 25 (unlabelled)",
       tier=TIER_SLOW, scale=0.1, state_class="measurement"),
    _v("analog_26", "1.3.6.1.4.1.9839.2.1.2.26.0", "Analog input 26 (unlabelled)",
       tier=TIER_SLOW, scale=0.1, state_class="measurement"),
    _v("digital_46", "1.3.6.1.4.1.9839.2.1.1.46.0", "Digital 46 (unlabelled)",
       tier=TIER_SLOW, binary=True, enums={"0": "off", "1": "on"}),
    _v("digital_79", "1.3.6.1.4.1.9839.2.1.1.79.0", "Digital 79 (unlabelled)",
       tier=TIER_SLOW, binary=True, enums={"0": "off", "1": "on"}),

    # --- Entrées numériques du WPM 2006 plus (0.4.0, 16/10/2026) ------------
    # Sources concordantes : liste de points 08/2023 § 6.6 (colonne WPM_H) et
    # page `h_inputs.html` du régulateur, qui nomme chaque `var(0,1,INDEX)` —
    # plus l'affectation des bornes de l'annexe A-XII du manuel WPM 2006/2007
    # et le sens de commutation du § 6.3 (ce que signifie contact ouvert/fermé).
    #
    # Le sens de commutation décide de `on_values` : pour ces entrées, HA est
    # « allumé » quand la grandeur surveillée est vraie, pas quand le contact
    # est ouvert. C'est la seule lecture qui ne produise pas d'alarme inversée.
    #
    # Le régulateur est un Carel pCO3 (brochage du bornier J8 : `J8_PINOUT`
    # ci-dessous). Sur ce bornier, `ID13` et `ID14` partagent le commun `IDC13`
    # et appartiennent à la catégorie III 230 Vac : la boucle des deux
    # pressostats vient de l'unité extérieure par la ligne de commande, ce n'est
    # pas un contact sec alimenté par le régulateur. Conséquence assumée : un
    # faux contact dans cette boucle et une entrée dégradée produisent **le même
    # symptôme** dans ces deux entités — l'intégration publie l'état du
    # régulateur, elle ne dit pas laquelle des deux causes est la bonne.
    #
    # Écarté volontairement : `.1[57]` (thermostat ECS B3), `.1[58]` (thermostat
    # piscine B4), `.1[59]` (antigel F6), `.1[62]` (contrôle du débit, réservé
    # aux PAC eau), `.1[64]` (thermostat gaz chaud F7), `.1[65]` (point de
    # rosée N5) et `.1[66]` (basse pression eau glycolée B2) : le § 6.3 du
    # manuel les conditionne à une configuration absente ici, et les sept
    # lisent 1 à l'état flottant — les exposer produirait sept alarmes fausses.
    #
    # Ce que le menu « ENTREES » de l'afficheur écrit en face (16/10/2026) :
    #
    #   Haute pression      Pressostat    Contact fermé   →  `.1[54]` = 0
    #   Basse pression      Pressostat    Contact fermé   →  `.1[53]` = 0
    #   Fin degivrage       Pressostat    Contact ouvert  →  `.1[55]` = 1
    #   Protection moteur   Compresseur   Contact fermé   →  `.1[60]` = 0
    #   Protection moteur   Ventilateur   Contact fermé   →  `.1[61]` = 0
    #   Blocage distrib.                  Contact fermé   →  `.1[56]` = 0
    #   Contact ext. bloque               Contact fermé   →  `.1[63]` = 0
    #
    # Les sept valeurs ont été lues sur le contrôleur au moment même des photos
    # (écart maximum 3 s) : « Contact fermé » correspond bien à 0 et « Contact
    # ouvert » à 1. C'est la vérification qui manquait au sens de commutation,
    # et elle confirme `on_values` : `.1[55]` est à 1 quand le dégivrage n'est
    # PAS terminé, donc « allumé » = fermé = 0, comme ci-dessous.
    _v("defrost_end_pressostat", "1.3.6.1.4.1.9839.2.1.1.55.0",
       "Defrost end pressostat (E3)", tier=TIER_SLOW, binary=True,
       on_values=("0",), enums={"0": "closed", "1": "open"}),
    _v("compressor_motor_protection", "1.3.6.1.4.1.9839.2.1.1.60.0",
       "Compressor motor protection (M1/M3)", tier=TIER_SLOW, binary=True,
       binary_class="problem", enums={"0": "no fault", "1": "FAULT"}),
    _v("fan_motor_protection", "1.3.6.1.4.1.9839.2.1.1.61.0",
       "Fan motor protection (M2)", tier=TIER_SLOW, binary=True,
       binary_class="problem", enums={"0": "no fault", "1": "FAULT"}),
    _v("external_lock", "1.3.6.1.4.1.9839.2.1.1.63.0",
       "External lock", tier=TIER_SLOW, binary=True,
       binary_class="problem", enums={"0": "no lock", "1": "LOCKED"}),

    # --- Sorties numériques du 2e générateur (0.4.0, 16/10/2026) ----------
    # `86` et `87` portent la vanne mélangeuse du 2e générateur de chaleur
    # (chaudière fioul ici : `.1[163]` = 1). La liste de points 08/2023 § 6.7
    # la nomme « Mischer (M21) », la page `h_outputs.html` écrit
    # « Mischer 2.Wärmeerzeuger » ; l'annexe A-XII du manuel imprime le même
    # bornier (J14-NO7 / J15-NO8) avec un autre repère, M14 — le repère du
    # moteur de vanne sur le schéma de raccordement. Deux sources nomment le
    # registre, la troisième nomme le bornier : voir DECISIONS.md § 11.
    #
    # Ce que le menu « SORTIES » de l'afficheur écrit en face (16/10/2026,
    # valeurs lues sur le contrôleur la même seconde) :
    #
    #   Compresseur 1     Arrêt    →  `.1[80]` = 0
    #   Ventilateur       Arrêt    →  `.1[82]` = 0
    #   2e generat. chal. Arrêt    →  `.1[83]` = 0
    #   Melangeur ouvert  Arrêt    →  `.1[86]` = 0
    #   Melangeur ferme   Marche   →  `.1[87]` = 1
    #   Pompe chauffage   Marche   →  `.1[84]` = 1
    #   Pompe supplément. Arrêt    →  `.1[88]` = 0
    #
    # L'afficheur nomme donc lui-même ces sorties en français, et ses états
    # coïncident avec le registre : la correspondance registre ↔ organe ne
    # repose plus sur la seule liste de points.
    #
    # Écarté volontairement : `.1[85]` (pompe ECS M18, `.1[42]` = 0), `.1[89]`
    # (thermoplongeur E9, même condition), `.1[91]` (vanne M22 ouverture, dont
    # la fermeture `92` est exposée depuis la 0.2.0 comme témoin), `.1[93]`
    # et `.1[97]` (vanne 4 voies et vanne d'inversion, rafraîchissement),
    # `.1[94]`, `.1[96]` (variante N2 du WPM 2006 R), `.1[95]`, `.1[98]`,
    # `.1[99]` (piscine et rafraîchissement). Aucune de ces fonctions n'est
    # installée. Attention : `.1[163]` = 1 et `.1[52]` = 0, donc le registre 86
    # est bien la vanne du 2e générateur, pas celle d'un 3e circuit.
    _v("mixing_valve_generator2_open", "1.3.6.1.4.1.9839.2.1.1.86.0",
       "Mixing valve 2nd generator — opening (M21)", tier=TIER_SLOW, binary=True,
       binary_class="opening", enums={"0": "off", "1": "on"}),
    _v("mixing_valve_generator2_close", "1.3.6.1.4.1.9839.2.1.1.87.0",
       "Mixing valve 2nd generator — closing (M21)", tier=TIER_SLOW, binary=True,
       enums={"0": "off", "1": "on"}),

    # --- Mémoire des alarmes (afficheur, 16/10/2026) ------------------------
    # Deux mémoires de six emplacements chacune, lues ici comme des registres
    # composites : l'écran « Historique > Mém. alarmes No.1 / No.2 » affiche une
    # date, une heure et un défaut, et les six valeurs du registre les
    # reproduisent exactement.
    #
    # Le manuel d'utilisation § 8.3 nomme les deux entrées : « affichage du dernier
    # dysfonctionnement apparu avec DATE, HEURE et CAUSE » puis « affichage de
    # l'avant-dernier dysfonctionnement ». Le champ « cause » est donc bien le
    # sixième emplacement — et il est nommé depuis le 19/10/2026 par
    # `ALARM_MEMORY_CODES`, la liste d'alarmes du régulateur. C'est une autre
    # numérotation que celle du registre des défauts : 6 y vaut « Haute
    # pression », pas 17 (voir l'avertissement au-dessus de `ALARM_MEMORY_CODES`).
    #
    # `.2[73..78]` = mémoire n°1 (écran : 09:00, 05/04/26) ;
    # `.2[79..84]` = mémoire n°2 (écran : 01:40, 06/04/26).
    #
    # Les libellés « 2e générateur de chaleur », « Pompe de chauffage », « Pompe
    # ECS », « Thermoplongeur » et « Pompe piscine » que le registre portait
    # jusqu'ici sur `.2[75..79]` venaient des pages `j_*`, c'est-à-dire de
    # l'espace d'adressage J/L : ils sont faux ici. C'est l'afficheur, propre à
    # CETTE installation, qui tranche.
    #
    # Le numéro affiché n'est pas un ordre de fraîcheur : le 16/10/2026 la
    # mémoire n°2 portait la date la plus récente des deux (06/04 contre 05/04).
    # Les noms reprennent donc la numérotation de l'afficheur, sans rien
    # promettre sur ce que « n°1 » veut dire.
    _v("alarm_memory_1", "1.3.6.1.4.1.9839.2.1.2.73.0", "Alarm memory 1",
       tier=TIER_SLOW,
       extra_oids=("1.3.6.1.4.1.9839.2.1.2.74.0", "1.3.6.1.4.1.9839.2.1.2.75.0",
                   "1.3.6.1.4.1.9839.2.1.2.76.0", "1.3.6.1.4.1.9839.2.1.2.77.0",
                   "1.3.6.1.4.1.9839.2.1.2.78.0"),
       combine=_alarm_memory_reader(73)),
    _v("alarm_memory_2", "1.3.6.1.4.1.9839.2.1.2.79.0", "Alarm memory 2",
       tier=TIER_SLOW,
       extra_oids=("1.3.6.1.4.1.9839.2.1.2.80.0", "1.3.6.1.4.1.9839.2.1.2.81.0",
                   "1.3.6.1.4.1.9839.2.1.2.82.0", "1.3.6.1.4.1.9839.2.1.2.83.0",
                   "1.3.6.1.4.1.9839.2.1.2.84.0"),
       combine=_alarm_memory_reader(79)),

    # --- Réglages confirmés par l'afficheur (0.6.0, 16/10/2026) -------------
    # Deux registres que l'écran affiche en clair « 2.0 K » et « Non », et dont
    # la valeur lue sur le contrôleur au moment de la photo coïncide : 20 et 1.
    #
    # Ces deux réglages comptent pour le dossier « alarme haute pression » :
    # l'hystérésis de la consigne de retour règle le nombre de cycles courts, et
    # l'optimisation de la pompe décide si elle tourne en continu ou par à-coups.
    # Ils sont en lecture seule comme tout le reste — la version n'implémente
    # aucune écriture.

    # « Réglages > Hysteresis circ.1 > Temp. consig. ret. » = 2.0 K à l'écran,
    # `.2[22]` = 20. Liste de points 08/2023 (colonne WPM_H) : `P_HK_HYST`,
    # « Hysterese Rücklaufsolltemperatur », bornes 5…50 — donc une valeur en
    # dixièmes de kelvin, ce que confirme la lecture. La page
    # `h_settings_hkone.html` du plugin NWPM place ce réglage sur le circuit 1.
    _v("hysteresis_return_setpoint", "1.3.6.1.4.1.9839.2.1.2.22.0",
       "Hysteresis of circuit 1 return setpoint",
       tier=TIER_SLOW, scale=0.1, unit="K", state_class="measurement"),

    # « Réglages > Optim. Installation > Pompe chauffage » = Non à l'écran,
    # `.1[106]` = 1. Le registre porte « Optimisation pompe de chauffage
    # (Ja/Nein — 1 = Nein = optimisation désactivée) ». L'écran répond « Non »
    # et le registre lit 1 : les deux lectures concordent si l'écran demande
    # « l'optimisation est-elle active ? ». Le libellé vient d'un relevé de
    # voisinage de ligne (`ui-flag`), pas d'une source constructeur directe :
    # preuve plus faible que celle des registres voisins, consignée comme telle
    # dans DECISIONS.md § 15.
    _v("heating_pump_optimisation", "1.3.6.1.4.1.9839.2.1.1.106.0",
       "Heating pump optimisation",
       tier=TIER_SLOW, device_class="enum",
       enums={"0": "activée", "1": "désactivée"}),

    # --- Décalage parallèle de la courbe de chauffe (0.9.0, 19/10/2026) -----
    # LE réglage que l'utilisateur change au boîtier, et le seul registre
    # écrivable de cette intégration. Trois sources concordantes :
    #
    #   * l'interface vendeur du NWPM (`h_hkone.html` du plugin H13/Hx) dessine
    #     un curseur `min='-19' max='19' step='1'`, l'alimente avec
    #     `<%var(0,3,1)%>`, affiche `I1New = I1 - 19` et écrit par
    #     `?script:var(0,3,1,0,38)` — bornes officielles 0…38, niveau = brut − 19 ;
    #   * la liste de points Dimplex 08/2023 nomme l'adresse H `5002`
    #     « Parallelverschiebung », R/W, bornes 0…38, énumération `0: -19,
    #     1: -18, … 19: 0` : la même convention, en clair ;
    #   * le régulateur lui-même, mesuré le 19/10/2026 : le registre miroir
    #     `.2[11]` vaut `10 × (brut − 19)` sur huit valeurs testées (0, 1, 3, 4,
    #     6, 8, 10, 12), et la consigne retour calculée `.2[28]` suit puis
    #     revient exactement quand on restaure la valeur.
    #
    # L'afficheur mural ne montre ni degrés ni kelvins : une barre de cases,
    # 10 par côté du centre, chaque case valant 2 K (un cran = 1 K = une
    # demi-case). D'où l'unité `K` : c'est un ÉCART de courbe, pas une
    # température absolue.
    #
    # L'identification vient d'une corrélation sur le geste réel : Alexandre a
    # monté la consigne d'un cran au boîtier, le registre est passé de 2 à 3 à
    # la seconde près (et le candidat `.2[21]`, « consigne ambiante », n'a pas
    # bougé). Le test d'écriture supervisé du 19/10/2026 a ensuite montré que la
    # carte accepte un SET sur cet index, sans défaut, et que l'effet est
    # réversible. Voir DECISIONS.md § 18.
    _v("heating_curve_shift", "1.3.6.1.4.1.9839.2.1.3.1.0",
       "Heating curve parallel shift",
       tier=TIER_FAST, unit="K",
       number=True, number_offset=19, number_min=-19, number_max=19, number_step=1),
)

# --- Commutateurs ÉCRIVABLES (0.10.0, 20/10/2026) --------------------------
#
# Ils ne sont PAS dans `VARIABLES` : ce sont des commandes, pas des grandeurs à
# cataloguer, et leurs registres sont déjà lus par `mode` (`.3[6]`). Les y
# remettre dupliquerait le même OID dans deux variables et casserait le test
# d'unicité — à raison : on n'interroge jamais deux fois la carte pour la même
# valeur.
#
# La porte d'écriture est la même que pour `number` : la plateforme `switch`
# n'existe que si l'option `enable_writes` est cochée. La valeur brute est celle
# du `switch.yaml` d'origine, vérifiée sur l'instance le 20/10/2026 : `.3[6]`
# lisait `1` (mode Auto). Voir DECISIONS.md § 21.
SWITCHES: tuple[CarelVariable, ...] = (
    _v("auto_mode", "1.3.6.1.4.1.9839.2.1.3.6.0", "Automatic mode",
       tier=TIER_FAST, switch=True,
       switch_on_raw=1, switch_off_raw=0,
       legacy_entity_id="switch.dimplex_switch_auto"),
)

# --- Sélecteurs ÉCRIVABLES (0.12.0, 22/10/2026) ----------------------------
#
# Le mode de fonctionnement complet, et pas seulement Auto/arrêt : la liste de
# points Dimplex 08/2023 nomme `.3[6]` `BA_aktiv` (« Betriebsmodus »), R/W,
# bornes 0…6, et le commutateur Auto écrit déjà sur ce registre (`1`/`0`).
# Le sélecteur ajoute donc les modes Vacances, Fête et 2e générateur, que
# `switch.yaml` n'exposait pas — sans nouvelle requête : le registre est déjà
# lu par `mode` (étage rapide).
#
# Comme les commutateurs et le bouton, il n'est PAS dans `VARIABLES` (c'est une
# commande, pas une grandeur) et n'existe que si l'option `enable_writes` est
# cochée. Sa clé diffère de `mode` : deux entités de domaines différents ne
# peuvent pas partager le même identifiant unique.
SELECTS: tuple[CarelVariable, ...] = (
    _v("operating_mode", "1.3.6.1.4.1.9839.2.1.3.6.0", "Operating mode",
       tier=TIER_FAST, select=True, enums=MODE_ENUMS),
)

# --- Boutons MOMENTANÉS (0.11.0, 20/10/2026) -------------------------------
#
# Le reset HP était un interrupteur YAML (`payload_on: 0`, `payload_off: 1`) :
# `switch.turn_off` écrivait `1` et **rien ne remettait jamais `0`**. Un ordre
# de réinitialisation est une impulsion, pas un niveau ; le bouton écrit donc la
# valeur active, attend `PULSE_SECONDS`, puis remet la valeur de repos.
#
# Le registre `.1[79]` reste un emplacement « hors bornes » de la liste de
# points : aucune source constructeur ne le nomme. Le geste reproduit donc
# exactement ce que faisait l'automatisation historique (écrire `1`), en
# ajoutant la remise à `0` qui manquait. Voir DECISIONS.md § 22.
BUTTONS: tuple[CarelVariable, ...] = (
    _v("highpressure_reset", "1.3.6.1.4.1.9839.2.1.1.79.0",
       "High pressure reset",
       tier=TIER_SLOW, button=True,
       button_pulse_raw=1, button_rest_raw=0),
)

# --- Affectation des bornes du bornier N1 (0.4.0, 16/10/2026) --------------
# Le bornier du WPM 2006 plus : `J5`, `J7` et `J8` portent les entrées
# numériques `ID<n>` ; `J12` à `J18` portent les sorties à relais `NO<n>`.
#
# Sources : annexe A-XII § 3.4 « Klemmenbelegung Wärmepumpenmanager » du manuel
# WPM 2006/2007 (trilingue), recoupée avec la liste de points 08/2023 (§ 6.6 et
# § 6.7, colonne `WPM_H`) et les pages `h_inputs.html` / `h_outputs.html` du
# régulateur. La borne est une donnée de câblage : elle dit où le régulateur
# pilote, indépendamment du nom que le logiciel donne au registre.
#
# Index de la table 1 → (borne du bornier, repère du schéma de raccordement).
# Les deux repères divergents de `86`/`87` sont conservés tels quels : l'annexe
# imprime le bornier avec un repère (M14), la liste de points nomme le registre
# avec un autre (M21). Voir DECISIONS.md § 11.
TERMINALS: dict[str, tuple[str, str]] = {
    "53": ("N1-J8-ID14", "F5"),
    "54": ("N1-J8-ID13", "F4"),
    "55": ("N1-J5-ID7", "E3"),
    "56": ("N1-J5-ID3", "EVU-Sperre"),
    "60": ("N1-J5-ID6", "M1 / M3"),
    "61": ("N1-J5-ID5", "M2"),
    "63": ("N1-J5-ID4", "Sperre Extern"),
    "80": ("N1-J12-NO1", "M1"),
    "81": ("N1-J13-NO2", "M3"),
    "82": ("N1-J13-NO3", "M11 / M2"),
    "83": ("N1-J13-NO4", "E10"),
    "84": ("N1-J13-NO5", "M13"),
    "85": ("N1-J13-NO6", "M18"),
    "86": ("N1-J14-NO7", "M14 (annexe) / M21 (liste de points)"),
    "87": ("N1-J15-NO8", "M14 (annexe) / M21 (liste de points)"),
    "88": ("N1-J16-NO9", "M16"),
    "89": ("N1-J16-NO10", "E9"),
    "90": ("N1-J16-NO11", "M15"),
    "91": ("N1-J17-NO12", "M22"),
    "92": ("N1-J18-NO13", "M22"),
}

VARIABLES_BY_KEY: dict[str, CarelVariable] = {v.key: v for v in VARIABLES}
VARIABLES_BY_OID: dict[str, CarelVariable] = {v.oid: v for v in VARIABLES}
SWITCHES_BY_KEY: dict[str, CarelVariable] = {v.key: v for v in SWITCHES}
SELECTS_BY_KEY: dict[str, CarelVariable] = {v.key: v for v in SELECTS}
BUTTONS_BY_KEY: dict[str, CarelVariable] = {v.key: v for v in BUTTONS}

# --- Bornier J8 du régulateur (0.7.0, 17/10/2026) ------------------------
# Broche par broche, tel que la **documentation Carel du pCO3** le publie
# (notice technique pCO3, doc `+050003290` rév. 1.6, p. 12, et manuel de la
# gamme pCO). Il est repris ici parce qu'il sert au contrôle au multimètre
# décrit dans le README (« la procédure d'usine ») : c'est le seul endroit où
# l'électricité et le registre se rencontrent.
#
# Les deux pressostats sont sur ces broches : `ID13` = F4 haute pression
# (indice SNMP 54), `ID14` = F5 basse pression (indice 53), et les deux voies
# partagent le commun `IDC13` — donc obligatoirement la même tension.
J8_PINOUT: dict[str, str] = {
    "J8-1": "ID13H — entrée 13, 230 Vac : pressostat haute pression (F4, indice 54)",
    "J8-2": "ID13 — entrée 13, 24 Vac/Vdc : même contact (F4, indice 54), autre tension",
    "J8-3": "IDC13 — commun des entrées 13 et 14 (pôle négatif en continu)",
    "J8-4": "ID14 — entrée 14, 24 Vac/Vdc : pressostat basse pression (F5, indice 53)",
    "J8-5": "ID14H — entrée 14, 230 Vac : même contact (F5, indice 53), autre tension",
}

# Seuil de la **procédure d'usine Dimplex** pour ce bornier : mesurée entre le
# commun et l'entrée 24 V, une voie est saine au-dessus de 20 V AC ; en dessous,
# le constructeur fait poser le « Service Kit J8 » (deux condensateurs
# 47 nF classe X2 275 V AC), qui compense une entrée AC haute impédance
# vieillissante. Ces 20 V sont le seuil du constructeur, pas une invention :
# ils ne doivent pas être « ajustés » ici au vu d'une mesure.
J8_FACTORY_MIN_VAC = 20

# Temps minimal de détection d'une impulsion par les entrées numériques du pCO3
# (manuel de la gamme pCO). C'est la borne basse de ce que le régulateur
# lui-même peut voir : une ouverture de contact plus courte que `MIN_PULSE_MS_NC`
# n'existe pas pour lui. L'étage `fast` de cette intégration (30 s par défaut)
# publie un état et ne verra donc jamais un défaut de cet ordre — voir
# DECISIONS.md § 16. Ces valeurs bornent ce qu'on a le droit d'affirmer à partir
# des entités de cette intégration.
MIN_PULSE_MS_NO = 200
MIN_PULSE_MS_NC = 400

# Anciennes clés → clés actuelles (renommages de la 0.3.0).
#
# Renommer une clé change l'identifiant interne de l'entité (`unique_id`), et
# Home Assistant crée alors une entité en double : l'ancienne reste inscrite au
# registre sans plus être alimentée, et son historique reste attaché à elle.
# `_async_migrate_renamed_entities()` (§ __init__.py) réutilise donc l'entité
# existante : elle lui donne la clé actuelle et garde son `entity_id`, donc son
# historique. Voir DECISIONS.md § 10.
RENAMED_KEYS: dict[str, str] = {
    "heatpump": "fan_primary_pump",
    "circuit_pump": "additional_pump",
    "digital_90": "heating_pump_circuit2",
    "digital_92": "mixing_valve_circuit2",
    "integer_13": "fault_code",
    "analog_14": "status_code",
    "circuit_temperature": "return_temperature",
    "analog_30": "hotwater_temperature",
    "heatpump_temperature": "flow_temperature",
    "analog_32": "circuit2_setpoint",
    "analog_33": "circuit2_temperature",
    "analog_34": "circuit3_setpoint",
    "analog_35": "circuit3_temperature",
    "analog_36": "room_temperature",
    "heatpump_runtime": "heatingpump_runtime",
    # 0.9.4 (19/10/2026) : `.2[11]` n'est plus « sans libellé ». Mesuré sur le
    # régulateur, il vaut exactement `10 × (décalage − 19)`, soit le miroir du
    # réglage en dixièmes de kelvin. Le renommer était nécessaire pour que le
    # catalogue ne mente pas ; l'entité garde son `entity_id` et son historique.
    "analog_11": "curve_shift_mirror",
}


def variables_for_tier(tier: str) -> tuple[CarelVariable, ...]:
    """Variables d'un étage de rafraîchissement."""
    return tuple(v for v in VARIABLES if v.tier == tier)


def oids_for_tier(tier: str) -> list[str]:
    """Liste d'OID d'un étage, dans un ordre stable et sans doublon.

    Un registre nommé deux fois enverrait deux fois la même question au contrôleur :
    le dédoublonnage garde l'étage au coût minimal. Un registre composite (mémoire
    d'alarmes) apporte ses emplacements supplémentaires ici, une fois pour toutes.
    """
    vus: dict[str, None] = {}
    for variable in variables_for_tier(tier):
        for oid in variable.oids:
            vus.setdefault(oid, None)
    return list(vus)
