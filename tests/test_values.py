"""Tests de la logique pure (aucun accès réseau, aucun Home Assistant requis)."""

from __future__ import annotations

import asyncio
import importlib
import re
import sys
import types
from pathlib import Path

PKG_DIR = Path(__file__).resolve().parents[1] / "custom_components" / "carel_pcoweb"
# On charge le composant comme un paquet isolé : __init__.py (qui importe Home Assistant) n'est pas exécuté.
_pkg = types.ModuleType("carel_under_test")
_pkg.__path__ = [str(PKG_DIR)]
sys.modules["carel_under_test"] = _pkg
const = importlib.import_module("carel_under_test.const")
client = importlib.import_module("carel_under_test.client")


def test_oids_et_cles_uniques():
    """Un OID = une variable, sauf alias déclaré : attrape les doublons d'OID.

    `other.integer28` était un doublon exact de `circuit_setpoint` (même OID, deux
    capteurs). Seul un alias inscrit dans `ALIASED_OIDS` — et justifié en commentaire —
    a le droit de faire exception. Un registre composite (mémoire d'alarmes) entre
    dans ce compte avec ses emplacements supplémentaires : deux variables ne doivent
    jamais lire le même emplacement.
    """
    oids = [oid for v in const.VARIABLES for oid in v.oids]
    keys = [v.key for v in const.VARIABLES]
    assert len(set(oids)) == len(oids), "un registre lu deux fois"
    assert len(set(keys)) == len(keys)
    assert all(o.startswith("1.3.6.1.") for o in oids)


def test_requete_par_etage_sans_doublon():
    """Une requête groupée n'énumère jamais deux fois le même registre."""
    for tier in (const.TIER_FAST, const.TIER_SLOW):
        oids = const.oids_for_tier(tier)
        assert len(set(oids)) == len(oids), tier
        attendus = {oid for v in const.variables_for_tier(tier) for oid in v.oids}
        assert len(oids) == len(attendus), tier


def test_champ_de_lecture_par_defaut_et_lecture_seule():
    """Toutes les variables sont lisibles, et l'écriture est derrière une porte.

    Depuis la 0.9.0 l'intégration sait écrire UN registre (le décalage de
    courbe). Le garde-fou n'est donc plus « aucune méthode d'écriture n'existe »
    mais « l'écriture n'est atteignable que par une porte explicite » : la
    plateforme `number` n'est créée que si l'option est cochée, et seule une
    variable porte `number=True`. Le test vérifie les deux.
    """
    assert const.variables_for_tier(const.TIER_FAST)
    assert const.variables_for_tier(const.TIER_SLOW)
    total = len(const.variables_for_tier(const.TIER_FAST)) + len(const.variables_for_tier(const.TIER_SLOW))
    assert total == len(const.VARIABLES)
    # Une seule variable écrivable, et c'est le décalage de courbe.
    ecrivables = [v.key for v in const.VARIABLES if v.number]
    assert ecrivables == ["heating_curve_shift"]
    # La porte est fermée par défaut, et la communauté d'écriture est distincte
    # de la communauté de lecture.
    assert const.DEFAULT_ENABLE_WRITES is False
    assert const.DEFAULT_WRITE_COMMUNITY != const.DEFAULT_COMMUNITY
    # L'écriture passe par une méthode dédiée, jamais par le silence d'un défaut.
    import inspect
    signature = inspect.signature(client.CarelPcoWebClient.async_set_int)
    assert "community" in signature.parameters
    assert signature.parameters["community"].default is inspect.Parameter.empty


def test_decalage_de_courbe_ecrivable():
    """Le seul registre écrivable : bornes vendeur, offset 19, et conversion.

    Bornes et offset viennent de l'interface vendeur du NWPM
    (`?script:var(0,3,1,0,38)`, curseur −19…+19 alimenté par `I1 - 19`), et la
    conversion a été vérifiée sur le régulateur le 19/10/2026 : le registre
    miroir `.2[11]` vaut `10 × (brut − 19)` sur huit valeurs testées.
    """
    decalage = const.VARIABLES_BY_KEY["heating_curve_shift"]
    assert decalage.oid == "1.3.6.1.4.1.9839.2.1.3.1.0"
    assert (decalage.number_min, decalage.number_max, decalage.number_step) == (-19, 19, 1)
    assert decalage.number_offset == 19
    assert decalage.unit == "K"
    assert decalage.tier == const.TIER_FAST
    # niveau = brut − 19, dans les deux sens
    assert decalage.number_value("3") == -16
    assert decalage.number_value("19") == 0
    assert decalage.number_value("38") == 19
    assert decalage.number_value(None) is None
    assert decalage.number_raw(-16) == 3
    assert decalage.number_raw(0) == 19
    assert decalage.number_raw(19) == 38
    # Hors bornes : refusé côté Home Assistant, jamais envoyé au régulateur.
    for interdit in (-20, 20, 38, -19.6):
        try:
            decalage.number_raw(interdit)
        except ValueError:
            continue
        raise AssertionError(f"niveau {interdit} accepté alors qu'il est hors bornes")
    # Le miroir du régulateur suit la même convention : brut du miroir =
    # 10 × (brut − 19), et l'entité du miroir divise par 10 (échelle 0,1).
    miroir = const.VARIABLES_BY_KEY["curve_shift_mirror"]
    brut = decalage.number_raw(-16)
    assert miroir.convert(str(10 * (brut - 19))) == brut - 19
    # Son unité est bien le kelvin : c'est un écart, pas une température.
    assert miroir.unit == "K"
    # Et la migration de clé est déclarée, sinon l'entité deviendrait orpheline.
    assert const.RENAMED_KEYS["analog_11"] == "curve_shift_mirror"


def test_commutateur_auto_repris_du_yaml():
    """L'interrupteur `dimplex.switch.auto` du YAML a un équivalent en code.

    OID, valeurs écrites et `entity_id` sont ceux du YAML relevé sur l'instance
    le 20/10/2026 : `dimplex.switch.auto` sur `.3[6]`, `1` = Auto, `0` = arrêt.
    """
    assert [v.key for v in const.SWITCHES] == ["auto_mode"]
    auto = const.SWITCHES_BY_KEY["auto_mode"]
    assert auto.switch is True
    assert auto.oid == "1.3.6.1.4.1.9839.2.1.3.6.0"
    assert auto.oid == const.VARIABLES_BY_KEY["mode"].oid
    assert (auto.switch_on_raw, auto.switch_off_raw) == (1, 0)
    assert auto.legacy_entity_id == "switch.dimplex_switch_auto"
    assert auto.tier == const.TIER_FAST


def test_selecteur_mode_partage_la_table_du_capteur():
    """Le sélecteur de mode écrit le registre que le capteur `mode` lit déjà.

    `.3[6]` est nommé `BA_aktiv` (« Betriebsmodus », R/W, 0…6) par la liste de
    points Dimplex 08/2023 : c'est ce qui autorise l'écriture. Le sélecteur ne
    crée aucune lecture supplémentaire, et sa table de libellés est celle du
    capteur — pas une copie.
    """
    assert [v.key for v in const.SELECTS] == ["operating_mode"]
    mode = const.SELECTS_BY_KEY["operating_mode"]
    capteur = const.VARIABLES_BY_KEY["mode"]
    assert mode.select is True
    assert mode.oid == capteur.oid
    assert mode.tier == const.TIER_FAST
    assert mode.enums is capteur.enums
    # une clé distincte du capteur : deux domaines, deux identifiants uniques
    assert mode.key != capteur.key
    # les options suivent l'ordre des codes bruts
    assert mode.select_options == (
        "Été",
        "Automatique",
        "Vacances",
        "Fête",
        "2e générateur de chaleur",
    )
    # sens code → libellé et libellé → code
    assert mode.select_option("1") == "Automatique"
    assert mode.select_option("0") == "Été"
    assert mode.select_raw("Vacances") == 2
    assert mode.select_raw("Fête") == 3
    # un code non catalogué ne devient pas un libellé, et un libellé inconnu
    # n'est jamais traduit en code
    assert mode.select_option("6") is None
    assert mode.select_option(None) is None
    try:
        mode.select_raw("Refroidissement")
    except ValueError as err:
        assert "inconnu" in str(err)
    else:
        raise AssertionError("un mode non catalogué a été accepté")


def test_bouton_reset_hp_est_une_impulsion():
    """Le reset HP n'est plus un niveau : c'est une impulsion 1 → 0.

    L'ancien `switch` YAML écrivait `1` par `turn_off` et ne remettait jamais
    `0`. Le bouton doit donc porter les deux valeurs, et le registre rester
    hors de `VARIABLES` (il est déjà lu par `digital_79`).
    """
    assert [v.key for v in const.BUTTONS] == ["highpressure_reset"]
    hp = const.BUTTONS_BY_KEY["highpressure_reset"]
    assert hp.button is True
    assert hp.switch is False
    assert hp.oid == "1.3.6.1.4.1.9839.2.1.1.79.0"
    assert hp.oid == const.VARIABLES_BY_KEY["digital_79"].oid
    assert (hp.button_pulse_raw, hp.button_rest_raw) == (1, 0)
    assert hp.tier == const.TIER_SLOW
    # Aucun `entity_id` historique : un bouton ne peut pas reprendre le nom
    # d'un interrupteur, et l'automatisation est mise à jour en conséquence.
    assert hp.legacy_entity_id is None


def test_commandes_sans_lecture_supplementaire():
    """Une commande ne coûte aucune requête : son registre est déjà lu.

    Les commutateurs et boutons ne sont pas dans `VARIABLES` (ce ne sont pas des
    grandeurs à cataloguer) ; leurs OID doivent donc déjà figurer dans l'étage
    de scrutation qui les concerne. Sinon leur état serait toujours `unknown`,
    ou il faudrait une requête de plus par cycle.
    """
    for variable in (*const.SWITCHES, *const.SELECTS, *const.BUTTONS):
        assert variable.key not in const.VARIABLES_BY_KEY
        assert variable.oid in const.oids_for_tier(variable.tier), variable.key


def test_etat_et_valeur_ecrite_du_commutateur_auto():
    """Le sens du commutateur Auto : `1` = allumé, `0` = éteint."""
    auto = const.SWITCHES_BY_KEY["auto_mode"]
    assert auto.is_switch_on("1") is True
    assert auto.is_switch_on("0") is False
    assert auto.is_switch_on(None) is None
    assert auto.is_switch_on("No Such Instance") is None
    assert auto.switch_raw(True) == 1
    assert auto.switch_raw(False) == 0


def test_conversion_temperature():
    """Le contrôleur renvoie les températures multipliées par 10."""
    setpoint = const.VARIABLES_BY_KEY["circuit_setpoint"]
    assert setpoint.convert("180") == 18.0
    assert setpoint.convert("155") == 15.5
    assert setpoint.convert("-49") == -4.9


def test_conversion_compteurs():
    assert const.VARIABLES_BY_KEY["compressor_runtime"].convert("24978") == 24978
    assert const.VARIABLES_BY_KEY["heatingpump_runtime"].convert("24265") == 24265


def test_conversion_uptime_en_secondes():
    """sysUpTime est en centièmes de seconde."""
    uptime = const.VARIABLES_BY_KEY["controller_uptime"]
    assert uptime.convert("3114908200") == 31149082


def test_conversion_etats():
    """Libellés du mode de fonctionnement, repris de la notice utilisateur (§ 5)."""
    assert const.VARIABLES_BY_KEY["mode"].convert("1") == "Automatique"
    assert const.VARIABLES_BY_KEY["mode"].convert("4") == "2e générateur de chaleur"
    assert const.VARIABLES_BY_KEY["mode"].convert("9") is None


def test_sixieme_mode_non_code():
    """Le sixième mode de la notice n'est PAS associé à un code deviné.

    La notice utilisateur § 5 annonce six modes (Refroidissement, Été, Automatique,
    Vacances, Fête, 2e générateur de chaleur), mais l'ordre du cycle diffère entre
    la notice et le guide rapide : il ne donne pas le codage. Le mode
    Refroidissement ne s'active qu'avec un régulateur de rafraîchissement raccordé,
    absent de cette installation, et le code 5 n'a jamais été observé : l'inscrire
    publierait une supposition comme un fait.
    """
    table = const.VARIABLES_BY_KEY["mode"].enums
    assert len(table) == 5
    # ancrage mesuré : l'écran « Réglages > Mode de fonct. » affichait « Auto »
    # le 16/10/2026 alors que le registre valait 1
    assert table["1"] == "Automatique"
    assert "Refroidissement" not in table.values()
    assert "5" not in table


def test_valeur_absente():
    hp = const.VARIABLES_BY_KEY["highpressure"]
    assert hp.convert("No Such Instance currently exists at this OID") is None
    assert hp.convert(None) is None
    assert hp.convert("") is None


def test_etats_binaires():
    assert const.VARIABLES_BY_KEY["highpressure"].is_on("1") is True
    assert const.VARIABLES_BY_KEY["highpressure"].is_on("0") is False
    assert const.VARIABLES_BY_KEY["highpressure"].is_on(None) is None
    assert const.VARIABLES_BY_KEY["additional_pump"].is_on("1") is True


def test_decoupage_des_requetes():
    assert client.chunked(range(45), 20) == [list(range(20)), list(range(20, 40)), list(range(40, 45))]
    assert client.chunked([], 20) == [[]]


def test_agregation_des_lectures():
    """async_get regroupe les paquets et renvoie toutes les valeurs."""
    class FauxClient(client.CarelPcoWebClient):
        def __init__(self):  # pas de réseau
            super().__init__("127.0.0.1", "public")

        async def _async_get_group(self, oids):
            return {oid: str(len(oid)) for oid in oids}

    faux = FauxClient()
    oids = [f"1.3.6.1.4.1.9839.9.{i}.0" for i in range(45)]
    resultat = asyncio.run(faux.async_get(oids))
    assert len(resultat) == 45
    assert set(resultat) == set(oids)


def test_moteur_snmp_cree_une_seule_fois():
    """Un moteur par client : le construire par requête rescannerait les MIB.

    Mesure du 15/10/2026 : 38 accès disque à la construction d'un moteur
    pysnmp, 0 ensuite. Un moteur neuf à chaque lecture bloquait donc la
    boucle d'événements de Home Assistant à chaque cycle.
    """
    c = client.CarelPcoWebClient("127.0.0.1", "public")
    assert c._engine is None
    asyncio.run(c.async_setup())
    premier = c._engine
    assert premier is not None
    asyncio.run(c.async_setup())
    assert c._engine is premier


def test_aucune_resolution_de_mib_et_aucun_moteur_jetable():
    """Les OID sont numériques : pas de résolution de MIB, un seul moteur.

    Le moteur est construit en un seul point (`build_engine`) et ce point est
    appelé dans un thread : c'est là que pysnmp lit ses MIB.
    """
    source = (PKG_DIR / "client.py").read_text(encoding="utf-8")
    assert "lookupMib=False" in source
    assert "self._engine" in source
    assert source.count("SnmpEngine()") == 1
    assert "None, build_engine" in source


def test_prechargement_des_mib_du_premier_ordre():
    """Le moteur arrive avec les MIB que le premier ordre réclame déjà chargées.

    Mesure du 19/10/2026 : au premier `get_cmd`, pysnmp charge PYSNMP-SOURCE-MIB,
    PYSNMP-MIB et SNMPv2-TM, soit 6 `listdir` + 3 `open` — dans la boucle
    d'événements, puisque c'est la résolution des varbinds qui les demande.
    `build_engine` les précharge hors boucle ; ce test vérifie qu'elles y sont.
    """
    moteur = client.build_engine()
    chargees = set(moteur.get_mib_builder().mibSymbols)
    assert set(client.EAGER_MIBS) <= chargees


def test_registres_identifies_par_la_liste_de_points():
    """Les registres que la liste de points officielle nomme (15/10/2026).

    Chaque adresse est vérifiée sur deux sources concordantes : la liste de
    points Dimplex 08/2023 (colonne WPM_H) et les pages HTML du plugin NWPM du
    régulateur (`h_outputs.html`, `h_inputs.html`), qui affichent le libellé
    allemand à côté de l'indice `var(0,TYPE,INDEX)` — même couple que le SNMP.
    """
    attendus = {
        # analogiques
        "hotwater_temperature": "1.3.6.1.4.1.9839.2.1.2.30.0",
        "return_temperature": "1.3.6.1.4.1.9839.2.1.2.29.0",
        "flow_temperature": "1.3.6.1.4.1.9839.2.1.2.31.0",
        "circuit2_setpoint": "1.3.6.1.4.1.9839.2.1.2.32.0",
        "circuit2_temperature": "1.3.6.1.4.1.9839.2.1.2.33.0",
        "circuit3_setpoint": "1.3.6.1.4.1.9839.2.1.2.34.0",
        "circuit3_temperature": "1.3.6.1.4.1.9839.2.1.2.35.0",
        "room_temperature": "1.3.6.1.4.1.9839.2.1.2.36.0",
        "heatingpump_runtime": "1.3.6.1.4.1.9839.2.1.2.68.0",
        # digitaux
        "compressor": "1.3.6.1.4.1.9839.2.1.1.80.0",
        "fan_primary_pump": "1.3.6.1.4.1.9839.2.1.1.82.0",
        "heating_pump": "1.3.6.1.4.1.9839.2.1.1.84.0",
        "additional_pump": "1.3.6.1.4.1.9839.2.1.1.88.0",
        "heating_pump_circuit2": "1.3.6.1.4.1.9839.2.1.1.90.0",
        "mixing_valve_circuit2": "1.3.6.1.4.1.9839.2.1.1.92.0",
    }
    for cle, oid in attendus.items():
        assert const.VARIABLES_BY_KEY[cle].oid == oid, cle


def test_registres_sans_libelle_conserves():
    """Cinq emplacements que les sources laissent sans nom.

    Ils restent exposés (tableau de bord de diagnostic) sous un nom descriptif :
    leur donner un nom métier inventerait une sémantique. La table des noms de
    ces variables appartient au projet pCO (EasyTools), pas aux documents
    Dimplex.

    `.2[11]` n'en fait plus partie depuis la 0.9.4 : sa valeur est mesurée sur
    le régulateur (`10 × (décalage − 19)`, le miroir du réglage de courbe), donc
    il est nommé et il a une unité.
    """
    sans_nom = {"analog_7", "analog_8", "analog_25", "analog_26", "digital_46", "digital_79"}
    assert sans_nom <= set(const.VARIABLES_BY_KEY)
    for cle in sans_nom:
        assert "unlabelled" in const.VARIABLES_BY_KEY[cle].name, cle
        assert const.VARIABLES_BY_KEY[cle].tier == const.TIER_SLOW, cle


def test_conversion_registres_bruts():
    assert const.VARIABLES_BY_KEY["analog_8"].convert("123") == 12.3
    assert const.VARIABLES_BY_KEY["room_temperature"].convert("-55") == -5.5
    assert const.VARIABLES_BY_KEY["digital_79"].is_on("1") is True
    assert const.VARIABLES_BY_KEY["digital_79"].is_on("0") is False
    assert const.VARIABLES_BY_KEY["digital_79"].binary is True


def test_analog_7_publie_pour_etre_observe():
    """`.2[7]` est publié pour être OBSERVÉ, pas pour être nommé.

    Trois choses sont verrouillées ici : le registre lu est bien celui qui porte
    une valeur vivante inexpliquée, il reste dans l'étage lent (un registre de
    plus dans le GET groupé, aucune requête de plus par minute), et son nom ne
    prétend rien — il ne doit jamais devenir un libellé inventé avant que la
    corrélation sur un cycle réel ait tranché.
    """
    v = const.VARIABLES_BY_KEY["analog_7"]
    assert v.oid == "1.3.6.1.4.1.9839.2.1.2.7.0"
    assert v.tier == const.TIER_SLOW
    assert v.scale == 0.1 and v.convert("181") == 18.1
    assert not v.binary and not v.number
    assert "unlabelled" in v.name
    assert v.oid in const.oids_for_tier(const.TIER_SLOW)
    # Le nombre de registres rapides ne bouge pas : 17, dans un seul GET.
    assert len(const.oids_for_tier(const.TIER_FAST)) == 17


def test_codes_etat_defaut_blocage():
    """Les trois registres de codes du WPM_H_55 : 2.1.2.13, .14 et .94."""
    etat = const.VARIABLES_BY_KEY["status_code"]
    defaut = const.VARIABLES_BY_KEY["fault_code"]
    blocage = const.VARIABLES_BY_KEY["lock_code"]
    assert etat.oid.endswith("2.14.0")
    assert defaut.oid.endswith("2.13.0")
    assert blocage.oid.endswith("2.94.0")
    assert etat.convert("0") == "Arrêt"
    assert etat.convert("4") == "PAC en marche — ECS"
    assert etat.convert("21") == "PAC en marche — dégivrage"
    assert defaut.convert("0") == "Aucun défaut"
    assert defaut.convert("7") == "Sonde extérieure — court-circuit ou rupture"
    assert blocage.convert("0") == "Aucun blocage"
    assert blocage.convert("7") == "Blocage réseau (EVU)"
    # un code absent de la table ne doit pas devenir un texte inventé
    assert etat.convert("99") is None
    assert defaut.convert("99") is None
    assert blocage.convert("99") is None
    # ce sont des capteurs à états : ni unité, ni statistique
    for variable in (etat, defaut, blocage):
        assert variable.unit is None
        assert variable.state_class is None
        assert variable.device_class == "enum"


def test_tables_de_codes_coherentes():
    """Chaque table ne contient que des libellés non vides."""
    for cle, taille in (("status_code", 30), ("fault_code", 23), ("lock_code", 8)):
        table = const.VARIABLES_BY_KEY[cle].enums
        assert len(table) == taille, cle
        assert all(isinstance(v, str) and v.strip() for v in table.values()), cle
    # les libellés sont uniques : un état ne peut pas en désigner deux
    assert len(set(const.STATUS_CODES.values())) == len(const.STATUS_CODES)


def test_etage_rapide_tient_dans_une_requete():
    """17 variables rapides : un seul GET groupé par cycle (paquet de 20).

    Le décalage de courbe (0.9.0) est de l'étage rapide : c'est un réglage que
    l'utilisateur change et qu'il veut voir revenir vite après écriture. Le
    paquet de 20 varbinds reste au-dessus.
    """
    rapides = const.variables_for_tier(const.TIER_FAST)
    assert len(rapides) == 17
    assert len(rapides) <= 20
    cles = {v.key for v in rapides}
    assert {"status_code", "fault_code", "lock_code"} <= cles
    assert {"compressor", "heating_pump", "additional_pump"} <= cles
    assert "heating_curve_shift" in cles


def test_entrees_et_sorties_numeriques_du_wpm_2006_plus():
    """Indice SNMP, borne de l'annexe A-XII, et sens de commutation (16/10/2026).

    Deux sources nomment chaque indice : la liste de points 08/2023 (§ 6.6 pour
    les entrées, § 6.7 pour les sorties, colonne `WPM_H`) et les pages
    `h_inputs.html` / `h_outputs.html` du régulateur lui-même. L'annexe A-XII du
    manuel WPM 2006/2007 donne la borne physique, et le § 6.3 le sens de
    commutation — c'est lui qui décide de `on_values`, sans quoi une entrée
    d'alarme se lit à l'envers.
    """
    attendus = {
        # clé : (indice, borne du bornier, valeur brute « surveillée »)
        "evu": ("56", "N1-J5-ID3", "1"),                       # ouvert = blocage
        "defrost_end_pressostat": ("55", "N1-J5-ID7", "0"),     # fermé = fin de dégivrage
        "compressor_motor_protection": ("60", "N1-J5-ID6", "1"),
        "fan_motor_protection": ("61", "N1-J5-ID5", "1"),
        "external_lock": ("63", "N1-J5-ID4", "1"),
        "lowpressure": ("53", "N1-J8-ID14", "1"),
        "highpressure": ("54", "N1-J8-ID13", "1"),
        "compressor": ("80", "N1-J12-NO1", "1"),
        "mixing_valve_generator2_open": ("86", "N1-J14-NO7", "1"),
        "mixing_valve_generator2_close": ("87", "N1-J15-NO8", "1"),
    }
    for cle, (index, borne, allume) in attendus.items():
        variable = const.VARIABLES_BY_KEY[cle]
        assert variable.oid == f"1.3.6.1.4.1.9839.2.1.1.{index}.0", cle
        assert variable.on_values == (allume,), cle
        assert const.TERMINALS[index][0] == borne, cle
    # le sens de commutation se vérifie dans le résultat, pas seulement en commentaire
    fin_degivrage = const.VARIABLES_BY_KEY["defrost_end_pressostat"]
    assert fin_degivrage.is_on("0") is True   # contact fermé : dégivrage terminé
    assert fin_degivrage.is_on("1") is False  # contact ouvert : pas en fin de dégivrage
    assert const.VARIABLES_BY_KEY["compressor_motor_protection"].is_on("1") is True
    assert const.VARIABLES_BY_KEY["external_lock"].is_on("1") is True


def test_fonctions_non_installees_non_exposees():
    """Un registre conditionné à une configuration absente ne devient pas une entité.

    Ces fonctions (thermostat ECS, piscine, antigel, contrôle du débit réservé aux
    PAC eau, gaz chaud, point de rosée, basse pression eau glycolée, thermoplongeur,
    piscine, rafraîchissement, variante N2 du WPM 2006 R) ne sont pas installées —
    et elles lisent 1 à l'état flottant : les exposer produirait de fausses alarmes.
    """
    ecartes = {"57", "58", "59", "62", "64", "65", "66", "85", "89",
               "91", "93", "94", "95", "96", "97", "98", "99"}
    exposes = set()
    for variable in const.VARIABLES:
        trouve = re.search(r"\.9839\.2\.1\.1\.(\d+)\.0$", variable.oid)
        if trouve:
            exposes.add(trouve.group(1))
    assert not (ecartes & exposes), sorted(ecartes & exposes)


def test_tout_registre_numerique_nomme_a_une_borne():
    """Un registre numérique nommé doit avoir sa borne documentée.

    Le bornier est la seule donnée qui dise *où* le régulateur agit : une entrée ou
    une sortie nommée sans borne est un nom sans câblage. Trois cas échappent à
    cette exigence, et chacun pour une raison différente :

    * les emplacements que personne ne nomme (`digital_46`, `digital_79`) ;
    * les RÉGLAGES de la table digitale à partir de `FIRST_SETTING_INDEX` — un
      paramètre comme l'optimisation de la pompe (`…1.106.0`) n'a pas de borne,
      et lui en demander une reviendrait à inventer un câblage.
    """
    sans_borne = []
    for variable in const.VARIABLES:
        trouve = re.search(r"\.9839\.2\.1\.1\.(\d+)\.0$", variable.oid)
        if not trouve or "unlabelled" in variable.name:
            continue
        index = int(trouve.group(1))
        if index >= const.FIRST_SETTING_INDEX:
            assert variable.tier == const.TIER_SLOW, variable.key
            continue
        if trouve.group(1) not in const.TERMINALS:
            sans_borne.append(variable.key)
    assert sans_borne == [], sans_borne
    # le bornier ne documente que des indices de la table 1
    assert all(i.isdigit() for i in const.TERMINALS)


def test_aucune_date_de_demarrage_fabriquee():
    """Garde-fou : le `sysUpTime` SNMP de cette carte ne date PAS son allumage.

    Mesure du 16/10/2026 : la carte annonce 361 jours alors que son noyau declare 23 h
    (`/proc/uptime` = 83 810 s par FTP, `/proc/stat` btime = 15/10/2026 15:53 avec une
    horloge en avance de ~5,5 h). L'agent SNMP calcule donc son compteur sur une base
    fausse. Une version precedente en deduisait un capteur « demarre le » — il affirmait
    une date fausse. Il ne doit pas revenir.
    """
    assert "controller_started" not in const.VARIABLES_BY_KEY
    compteur = const.VARIABLES_BY_KEY["controller_uptime"]
    assert compteur.device_class == "duration"          # une duree brute, pas une date
    assert "unreliable" in compteur.name                # le nom ne pretend rien
    assert compteur.convert("3120000000") == 31200000


def test_migration_des_cles_renommees():
    """Chaque ancienne clé renommée désigne une variable qui existe aujourd'hui.

    L'ancienne clé ne doit plus être utilisée (sinon l'entité serait recréée) et
    aucune clé actuelle ne doit être visée deux fois (sinon la reprise sauterait
    une entité au second passage).
    """
    cles = {v.key for v in const.VARIABLES}
    assert const.RENAMED_KEYS
    for ancienne, actuelle in const.RENAMED_KEYS.items():
        assert ancienne not in cles, ancienne
        assert actuelle in cles, actuelle
    assert len(set(const.RENAMED_KEYS.values())) == len(const.RENAMED_KEYS)


def test_memoire_des_alarmes():
    """La mémoire d'alarmes : six emplacements assemblés en une phrase (16/10/2026).

    Découverte en comparant l'écran « Historique > Mém. alarmes » de l'afficheur
    mural à la lecture SNMP du même instant : les six valeurs reproduisent
    exactement l'heure, la minute, l'année, le mois, le jour et un code. Les
    valeurs de référence ci-dessous sont celles lues sur le contrôleur.
    """
    memoire = const.VARIABLES_BY_KEY["alarm_memory_1"]
    assert memoire.oid == "1.3.6.1.4.1.9839.2.1.2.73.0"
    assert memoire.oids == tuple(f"1.3.6.1.4.1.9839.2.1.2.{i}.0" for i in range(73, 79))
    assert memoire.tier == const.TIER_SLOW
    # une phrase ne porte ni unité ni statistique
    assert memoire.unit is None and memoire.state_class is None
    assert memoire.binary is False

    # écran du 16/10/2026 : « Mém. alarmes No.1 — 09:00 05/04/26 » + « Haute pression »
    bruts = {f"1.3.6.1.4.1.9839.2.1.2.{i}.0": str(v)
             for i, v in {73: 9, 74: 0, 75: 26, 76: 4, 77: 5, 78: 6}.items()}
    assert memoire.value(bruts) == "05/04/26 09:00 · Haute pression (code 6)"

    # écran du 16/10/2026 : « Mém. alarmes No.2 — 01:40 06/04/26 » + « Haute pression »
    memoire2 = const.VARIABLES_BY_KEY["alarm_memory_2"]
    assert memoire2.oid == "1.3.6.1.4.1.9839.2.1.2.79.0"
    bruts2 = {f"1.3.6.1.4.1.9839.2.1.2.{i}.0": str(v)
              for i, v in {79: 1, 80: 40, 81: 26, 82: 4, 83: 6, 84: 6}.items()}
    assert memoire2.value(bruts2) == "06/04/26 01:40 · Haute pression (code 6)"

    # une mémoire vide ne doit pas se lire comme une alarme de l'an 2000
    assert memoire.value({oid: "0" for oid in memoire.oids}) is None
    # une lecture incomplète n'invente ni date ni code
    assert memoire.value({}) is None
    assert memoire.value({memoire.oid: "9"}) is None
    # un code absent de la liste reste brut : la phrase ne lui invente pas un nom
    hors_liste = dict(bruts)
    hors_liste["1.3.6.1.4.1.9839.2.1.2.78.0"] = "42"
    assert memoire.value(hors_liste) == "05/04/26 09:00 · code 42"
    assert "42" not in const.ALARM_MEMORY_CODES

    # Les deux numérotations coexistent, et c'est le point qui a fermé la question
    # du 16/10/2026 : « Haute pression » vaut 17 dans le registre des défauts et
    # 6 dans la liste d'alarmes que lit la mémoire. Le libellé publié vient bien
    # de la seconde, pas de la première.
    assert const.FAULT_CODES["17"] == "Haute pression"
    assert const.ALARM_MEMORY_CODES["6"] == "Haute pression"
    assert const.FAULT_CODES["6"] == "Protection antigel"
    assert "code 6" in memoire.value(bruts)
    assert const.FAULT_CODES["6"] not in memoire.value(bruts)


def test_la_memoire_des_alarmes_suit_la_liste_du_regulateur():
    """La liste d'alarmes vient des pages du plugin, identiques dans les 3 paquets.

    La table est transcrite de `http/index/h_history.html`, qui décode lui-même
    `var(0,2,78)` et `var(0,2,84)` — c'est-à-dire les deux sixièmes emplacements
    des mémoires d'alarmes. Les libellés français viennent de
    `http/lang/fr_language.js` du même paquet.
    """
    # les 21 codes de la page, sans trou ni doublon
    assert set(const.ALARM_MEMORY_CODES) == {str(i) for i in range(21)}
    assert len(set(const.ALARM_MEMORY_CODES.values())) == 20  # seul 14/15 se répète
    assert const.ALARM_MEMORY_CODES["14"] == const.ALARM_MEMORY_CODES["15"]
    # les deux tables se recouvrent sans se contredire sur les noms : sept noms
    # sont communs, et chacun y porte un numéro différent
    communs = {nom for nom in const.FAULT_CODES.values()
               if nom in const.ALARM_MEMORY_CODES.values()}
    assert len(communs) >= 7, sorted(communs)


def test_le_code_etat_10_suppose_la_lecture_du_code_de_blocage():
    """`.2[14]` = 10 renvoie au registre des blocages, il ne nomme pas la cause.

    Vérifié sur les relevés du 17/10/2026 : les deux occurrences d'un état 10
    portaient `.2[94]` = 7 (EVU-Sperre), avec l'entrée de blocage EVU active.
    Un état 10 publié seul se lit donc avec le capteur de blocage à côté.
    """
    assert "Blocage" in const.STATUS_CODES["10"]
    assert const.LOCK_CODES["7"] == "Blocage réseau (EVU)"
    assert const.STATUS_CODES["10"] != const.LOCK_CODES["7"]


def test_memoire_des_alarmes_remplace_les_libelles_de_l_espace_j():
    """`.2[73..84]` n'est plus lu au titre des pages de l'espace J/L.

    Le registre portait « 2e générateur de chaleur », « Pompe de chauffage »,
    « Pompe ECS », « Thermoplongeur » et « Pompe piscine » sur `.2[75..79]`,
    libellés repris des pages `j_*` — donc de l'autre variante d'adressage. Le
    contrôleur tourne en `WPM_H_55` : ces noms étaient faux, et l'afficheur le
    prouve. Chaque emplacement de la mémoire des alarmes n'a qu'un porteur.
    """
    for index in range(73, 85):
        oid = f"1.3.6.1.4.1.9839.2.1.2.{index}.0"
        porteurs = [v.key for v in const.VARIABLES if oid in v.oids]
        assert len(porteurs) == 1, (oid, porteurs)
    # les douze emplacements sont bien couverts par les deux mémoires
    couverts = {oid for cle in ("alarm_memory_1", "alarm_memory_2")
                for oid in const.VARIABLES_BY_KEY[cle].oids}
    assert couverts == {f"1.3.6.1.4.1.9839.2.1.2.{i}.0" for i in range(73, 85)}


def test_reglages_confirmes_par_l_afficheur():
    """Les deux réglages vérifiés le 16/10/2026, écran et registre face à face.

    Les deux valeurs ci-dessous sont celles observées simultanément : l'écran
    affichait « 2.0 K » et « Non », et le contrôleur lisait 20 et 1 sur ces deux
    registres pendant la prise de vue (écart ≤ 3 s, vérifié photo par photo).
    """
    hysteresis = const.VARIABLES_BY_KEY["hysteresis_return_setpoint"]
    assert hysteresis.oid == "1.3.6.1.4.1.9839.2.1.2.22.0"
    assert hysteresis.convert("20") == 2.0, "20 dixièmes de kelvin = 2,0 K"
    assert hysteresis.unit == "K"
    assert hysteresis.tier == const.TIER_SLOW

    optimisation = const.VARIABLES_BY_KEY["heating_pump_optimisation"]
    assert optimisation.oid == "1.3.6.1.4.1.9839.2.1.1.106.0"
    # l'écran répondait « Non » alors que le registre valait 1
    assert optimisation.convert("1") == "désactivée"
    assert optimisation.convert("0") == "activée"
    assert optimisation.tier == const.TIER_SLOW


def test_bornier_j8_confirme_par_la_documentation_du_pco3():
    """Le bornier des deux pressostats est le même des deux côtés du dossier.

    L'annexe A-XII du manuel WPM 2006/2007 donne la borne physique
    (`N1-J8-ID13` pour F4, `N1-J8-ID14` pour F5) et la liste de points 08/2023
    nomme les registres. La documentation Carel du pCO3 publie le brochage de
    ce même J8 : `ID13H`/`ID13`, le commun `IDC13`, `ID14`/`ID14H`. Les deux
    sources se rejoignent sur un point qui décide de la lecture : **les deux
    voies partagent le commun `IDC13`**, donc elles sont forcément à la même
    tension (24 Vac/Vdc ou 230 Vac).

    Ce test fixe aussi les deux nombres pris au constructeur : le seuil de la
    procédure d'usine (20 V AC) et le temps minimal de détection d'une
    impulsion (400 ms sur un contact fermé). Ce ne sont pas des réglages à
    ajuster au vu d'une mesure — s'ils changent, c'est la source qui change.
    """
    assert const.TERMINALS["54"] == ("N1-J8-ID13", "F4")
    assert const.TERMINALS["53"] == ("N1-J8-ID14", "F5")

    # le brochage publié par Carel, broche par broche
    assert const.J8_PINOUT["J8-1"].startswith("ID13H")
    assert const.J8_PINOUT["J8-2"].startswith("ID13 ")
    assert const.J8_PINOUT["J8-3"].startswith("IDC13")
    assert const.J8_PINOUT["J8-4"].startswith("ID14 ")
    assert const.J8_PINOUT["J8-5"].startswith("ID14H")
    # un seul commun pour les deux voies : la conséquence électrique
    assert "commun des entrées 13 et 14" in const.J8_PINOUT["J8-3"]
    # chaque broche employée par un pressostat cite son indice SNMP
    assert "indice 54" in const.J8_PINOUT["J8-2"]
    assert "indice 53" in const.J8_PINOUT["J8-4"]

    assert const.J8_FACTORY_MIN_VAC == 20
    assert (const.MIN_PULSE_MS_NO, const.MIN_PULSE_MS_NC) == (200, 400)

