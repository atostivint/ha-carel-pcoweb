"""Les plateformes `switch` et `button` exercées sans Home Assistant.

Le dépôt n'embarque pas Home Assistant dans ses dépendances de test. Ce fichier
installe donc le minimum de modules `homeassistant.*` que `switch.py`,
`button.py` et `entity.py` importent, puis exécute les vraies plateformes contre
un client SNMP factice. Ce qui est prouvé ici, par exécution :

* la porte `enable_writes` est consultée **avant** toute création d'entité ;
* le commutateur Auto reprend son `entity_id` du `switch.yaml` d'origine ;
* `turn_on` / `turn_off` écrivent les valeurs brutes du YAML, avec la communauté
  RW de l'entrée (et non celle de lecture) ;
* le bouton reset HP envoie une **impulsion** (1 puis 0), et non un niveau ;
* une réponse du contrôleur différente de la demande lève, au lieu de publier un
  état que la carte n'a pas pris — y compris si la remise au repos échoue.
"""

from __future__ import annotations

import asyncio
import importlib
import sys
import types
from pathlib import Path

PKG_DIR = (
    Path(__file__).resolve().parents[1] / "custom_components" / "carel_pcoweb"
)


def _module(name: str) -> types.ModuleType:
    module = types.ModuleType(name)
    sys.modules[name] = module
    return module


_module("homeassistant")
_module("homeassistant.components")
_module("homeassistant.helpers")

_core = _module("homeassistant.core")


class HomeAssistant:  # noqa: D101 - substitut minimal
    pass


_core.HomeAssistant = HomeAssistant

_config_entries = _module("homeassistant.config_entries")


class ConfigEntry:  # noqa: D101 - substitut minimal
    def __init__(self, entry_id: str, data: dict, options: dict) -> None:
        self.entry_id = entry_id
        self.data = data
        self.options = options


_config_entries.ConfigEntry = ConfigEntry

_exceptions = _module("homeassistant.exceptions")


class HomeAssistantError(Exception):
    pass


_exceptions.HomeAssistantError = HomeAssistantError

_device_registry = _module("homeassistant.helpers.device_registry")


class DeviceInfo(dict):  # noqa: D101 - substitut minimal
    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)


_device_registry.DeviceInfo = DeviceInfo

_entity_platform = _module("homeassistant.helpers.entity_platform")
_entity_platform.AddEntitiesCallback = object

_update_coordinator = _module("homeassistant.helpers.update_coordinator")


class _Subscriptable:
    def __class_getitem__(cls, item):  # noqa: N805
        return cls


class CoordinatorEntity(_Subscriptable):  # noqa: D101 - substitut minimal
    def __init__(self, coordinator) -> None:
        self.coordinator = coordinator
        self.hass = None

    @property
    def available(self) -> bool:
        return True


class UpdateFailed(Exception):
    pass


class DataUpdateCoordinator(_Subscriptable):  # noqa: D101 - substitut minimal
    def __init__(self, hass, logger, name=None, update_interval=None) -> None:
        self.hass = hass
        self.data: dict = {}


_update_coordinator.CoordinatorEntity = CoordinatorEntity
_update_coordinator.DataUpdateCoordinator = DataUpdateCoordinator
_update_coordinator.UpdateFailed = UpdateFailed

_switch_component = _module("homeassistant.components.switch")


class SwitchEntity(_Subscriptable):  # noqa: D101 - substitut minimal
    entity_id = None

    def async_write_ha_state(self) -> None:
        self.state_written = True


_switch_component.SwitchEntity = SwitchEntity

_button_component = _module("homeassistant.components.button")


class ButtonEntity(_Subscriptable):  # noqa: D101 - substitut minimal
    entity_id = None


_button_component.ButtonEntity = ButtonEntity

_select_component = _module("homeassistant.components.select")


class SelectEntity(_Subscriptable):  # noqa: D101 - substitut minimal
    entity_id = None

    @property
    def options(self):
        """Comme `SelectEntity` de Home Assistant : les options déclarées."""
        return self._attr_options

    def async_write_ha_state(self) -> None:
        self.state_written = True


_select_component.SelectEntity = SelectEntity

_pkg = sys.modules.get("carel_under_test")
if _pkg is None:
    _pkg = types.ModuleType("carel_under_test")
    sys.modules["carel_under_test"] = _pkg
_pkg.__path__ = [str(PKG_DIR)]

const = importlib.import_module("carel_under_test.const")
switch_platform = importlib.import_module("carel_under_test.switch")
button_platform = importlib.import_module("carel_under_test.button")
select_platform = importlib.import_module("carel_under_test.select")


class FakeClient:
    """Client SNMP factice : enregistre les écritures, renvoie `accepted`."""

    def __init__(self, accepted: int | None = None) -> None:
        self.calls: list[tuple[str, int, str]] = []
        self.accepted = accepted

    async def async_set_int(self, oid: str, value: int, community: str) -> int:
        self.calls.append((oid, value, community))
        return value if self.accepted is None else self.accepted


class FakeCoordinator:
    def __init__(self, data: dict) -> None:
        self.data = data
        self.refreshed = 0

    def raw(self, variable):
        return self.data.get(variable.oid)

    async def async_refresh(self) -> None:
        self.refreshed += 1


class FakeCoordinators:
    def __init__(self, fast, slow) -> None:
        self.fast = fast
        self.slow = slow

    def for_variable(self, variable):
        return self.slow if variable.tier == const.TIER_SLOW else self.fast


class FakeRuntime:
    def __init__(self, client) -> None:
        self.client = client
        self.coordinators = FakeCoordinators(
            FakeCoordinator({"1.3.6.1.4.1.9839.2.1.3.6.0": "1"}),
            FakeCoordinator({"1.3.6.1.4.1.9839.2.1.1.79.0": "0"}),
        )
        self.description = "test"


def _entry(**options) -> ConfigEntry:
    return ConfigEntry(
        "entry-1", {"host": "192.168.59.230"}, options
    )


def test_porte_fermee_ne_cree_aucune_entite():
    """Sans `enable_writes`, la plateforme ne doit RIEN ajouter."""
    runtime = FakeRuntime(FakeClient())
    hass = types.SimpleNamespace(data={const.DOMAIN: {"entry-1": runtime}})
    added = []

    asyncio.run(
        switch_platform.async_setup_entry(
            hass, _entry(enable_writes=False), added.extend
        )
    )
    assert added == []


def test_commutateur_auto_avec_son_entity_id_du_yaml():
    """Porte ouverte : un commutateur, sous l'identifiant d'origine."""
    runtime = FakeRuntime(FakeClient())
    hass = types.SimpleNamespace(data={const.DOMAIN: {"entry-1": runtime}})
    added = []

    asyncio.run(
        switch_platform.async_setup_entry(
            hass,
            _entry(enable_writes=True, write_community="carel"),
            added.extend,
        )
    )
    assert {entity.entity_id for entity in added} == {
        "switch.dimplex_switch_auto",
    }


def test_ecritures_du_commutateur_et_communaute_rw():
    """Valeurs brutes du YAML, communauté RW, puis rafraîchissement."""
    client = FakeClient()
    runtime = FakeRuntime(client)
    hass = types.SimpleNamespace(data={const.DOMAIN: {"entry-1": runtime}})
    entities: dict[str, object] = {}

    asyncio.run(
        switch_platform.async_setup_entry(
            hass,
            _entry(enable_writes=True, write_community="carel"),
            lambda batch: entities.update({e.entity_id: e for e in batch}),
        )
    )
    auto = entities["switch.dimplex_switch_auto"]
    assert auto.is_on is True  # .3[6] = 1

    asyncio.run(auto.async_turn_off())
    asyncio.run(auto.async_turn_on())

    assert client.calls == [
        ("1.3.6.1.4.1.9839.2.1.3.6.0", 0, "carel"),
        ("1.3.6.1.4.1.9839.2.1.3.6.0", 1, "carel"),
    ]
    assert runtime.coordinators.fast.refreshed == 2
    assert runtime.coordinators.slow.refreshed == 0


def test_reponse_differente_leve():
    """Un `noError` sur une autre valeur est un refus déguisé : on lève."""
    client = FakeClient(accepted=1)
    runtime = FakeRuntime(client)
    hass = types.SimpleNamespace(data={const.DOMAIN: {"entry-1": runtime}})
    added = []
    asyncio.run(
        switch_platform.async_setup_entry(
            hass, _entry(enable_writes=True), added.extend
        )
    )
    auto = added[0]

    try:
        asyncio.run(auto.async_turn_off())
    except HomeAssistantError:
        return
    raise AssertionError("une réponse différente de la demande n'a pas levé")


def test_bouton_porte_fermee_ne_cree_aucune_entite():
    """Sans `enable_writes`, aucun bouton n'est exposé."""
    runtime = FakeRuntime(FakeClient())
    hass = types.SimpleNamespace(data={const.DOMAIN: {"entry-1": runtime}})
    added = []

    asyncio.run(
        button_platform.async_setup_entry(
            hass, _entry(enable_writes=False), added.extend
        )
    )
    assert added == []


def test_bouton_reset_hp_envoie_une_impulsion(monkeypatch):
    """Une impulsion 1 → 0, pas un niveau laissé écrit."""
    monkeypatch.setattr(button_platform, "PULSE_SECONDS", 0)
    client = FakeClient()
    runtime = FakeRuntime(client)
    hass = types.SimpleNamespace(data={const.DOMAIN: {"entry-1": runtime}})
    added = []

    asyncio.run(
        button_platform.async_setup_entry(
            hass,
            _entry(enable_writes=True, write_community="carel"),
            added.extend,
        )
    )
    assert len(added) == 1
    bouton = added[0]

    asyncio.run(bouton.async_press())

    assert client.calls == [
        ("1.3.6.1.4.1.9839.2.1.1.79.0", 1, "carel"),
        ("1.3.6.1.4.1.9839.2.1.1.79.0", 0, "carel"),
    ]
    assert runtime.coordinators.slow.refreshed == 1


def test_bouton_remise_au_repos_ratee_leve(monkeypatch):
    """Si la remise à 0 échoue, l'erreur le dit au lieu de la taire."""
    monkeypatch.setattr(button_platform, "PULSE_SECONDS", 0)

    class Bloquant(FakeClient):
        async def async_set_int(self, oid, value, community):
            self.calls.append((oid, value, community))
            return 1  # la carte refuse de redescendre

    runtime = FakeRuntime(Bloquant())
    hass = types.SimpleNamespace(data={const.DOMAIN: {"entry-1": runtime}})
    added = []
    asyncio.run(
        button_platform.async_setup_entry(
            hass, _entry(enable_writes=True), added.extend
        )
    )

    try:
        asyncio.run(added[0].async_press())
    except HomeAssistantError as err:
        assert "resté" in str(err)
        return
    raise AssertionError("une remise au repos ratée n'a pas levé")


# --- Sélecteur de mode de fonctionnement -----------------------------------


def _selects(entry_options, runtime=None, client=None):
    """Construit les sélecteurs de la plateforme, comme le ferait Home Assistant."""
    runtime = runtime or FakeRuntime(client or FakeClient())
    hass = types.SimpleNamespace(data={const.DOMAIN: {"entry-1": runtime}})
    added = []
    asyncio.run(
        select_platform.async_setup_entry(hass, _entry(**entry_options), added.extend)
    )
    return added, runtime


def test_selecteur_porte_fermee_ne_cree_aucune_entite():
    """Sans `enable_writes`, aucun sélecteur : la porte est la même partout."""
    added, _ = _selects({"enable_writes": False})
    assert added == []


def test_selecteur_mode_expose_le_registre_deja_lu():
    """Un seul sélecteur, sur le registre du capteur `mode`, avec ses options."""
    added, _ = _selects({"enable_writes": True, "write_community": "carel"})
    assert len(added) == 1
    selecteur = added[0]
    assert selecteur.variable.key == "operating_mode"
    assert selecteur.variable.oid == "1.3.6.1.4.1.9839.2.1.3.6.0"
    # mêmes libellés que le capteur, dans l'ordre des codes
    assert selecteur.options == [
        "Été",
        "Automatique",
        "Vacances",
        "Fête",
        "2e générateur de chaleur",
    ]
    # `.3[6]` = 1 sur le contrôleur factice : le sélecteur publie « Automatique »
    assert selecteur.current_option == "Automatique"


def test_selecteur_ecrit_le_code_du_mode_avec_la_communaute_rw():
    """« Vacances » écrit 2, avec la communauté RW, puis rafraîchit l'étage rapide."""
    client = FakeClient()
    added, runtime = _selects(
        {"enable_writes": True, "write_community": "carel"}, client=client
    )
    asyncio.run(added[0].async_select_option("Vacances"))

    assert client.calls == [("1.3.6.1.4.1.9839.2.1.3.6.0", 2, "carel")]
    assert runtime.coordinators.fast.refreshed == 1
    assert runtime.coordinators.slow.refreshed == 0


def test_selecteur_refuse_une_option_inconnue_sans_rien_envoyer():
    """Un mode absent de la table ne part jamais vers le régulateur."""
    client = FakeClient()
    added, _ = _selects({"enable_writes": True}, client=client)

    try:
        asyncio.run(added[0].async_select_option("Refroidissement"))
    except HomeAssistantError as err:
        assert "inconnu" in str(err)
        assert client.calls == []
        return
    raise AssertionError("une option inconnue n'a pas été refusée")


def test_selecteur_reponse_differente_leve():
    """Une carte qui répond un autre code n'a pas changé de mode : on lève."""
    client = FakeClient(accepted=1)
    added, _ = _selects({"enable_writes": True}, client=client)

    try:
        asyncio.run(added[0].async_select_option("Vacances"))
    except HomeAssistantError as err:
        assert "non appliqué" in str(err)
        return
    raise AssertionError("une réponse différente de la demande n'a pas levé")


def test_selecteur_code_non_catalogue_reste_inconnu():
    """Un code hors table (6, refroidissement) publie « inconnu », pas un libellé."""
    runtime = FakeRuntime(FakeClient())
    runtime.coordinators.fast.data["1.3.6.1.4.1.9839.2.1.3.6.0"] = "6"
    added, _ = _selects({"enable_writes": True}, runtime=runtime)
    assert added[0].current_option is None
