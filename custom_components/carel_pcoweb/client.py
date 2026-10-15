"""Client SNMP en lecture seule pour le contrôleur Carel pCOWeb.

Le contrôleur est un ARM 16 Mo : les requêtes sont groupées en un minimum
d'appels, sérialisées par un verrou, et jamais émises en parallèle.
Seules des opérations GET sont implémentées : aucune écriture.
"""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Iterable
from typing import Any

from pysnmp.hlapi.v3arch.asyncio import (
    CommunityData,
    ContextData,
    ObjectIdentity,
    ObjectType,
    SnmpEngine,
    UdpTransportTarget,
    get_cmd,
)

from .const import (
    DEFAULT_PORT,
    OID_CAREL_PROBE,
    OID_IF_PHYS_ADDRESS,
    OID_SYS_DESCR,
)

_LOGGER = logging.getLogger(__name__)

MAX_VARBINDS_PER_REQUEST = 20
NO_SUCH_VALUE = (
    "No Such Instance currently exists at this OID",
    "No Such Object currently exists at this OID",
    "No Such Instance",
    "No Such Object",
)


class CarelPcoWebError(Exception):
    """Erreur de base du client."""


class CarelPcoWebConnectionError(CarelPcoWebError):
    """Contrôleur injoignable (réseau, port, communauté)."""


class CarelPcoWebResponseError(CarelPcoWebError):
    """Réponse du contrôleur inattendue."""


def chunked(items: Iterable[Any], size: int) -> list[list[Any]]:
    """Découpe une liste en paquets de taille maximale `size`."""
    seq = list(items)
    return [seq[i:i + size] for i in range(0, len(seq), size)] or [[]]


class CarelPcoWebClient:
    """Interroge le contrôleur. Un seul échange à la fois."""

    def __init__(
        self,
        host: str,
        community: str,
        port: int = DEFAULT_PORT,
        timeout: float = 5.0,
        retries: int = 1,
    ) -> None:
        self.host = host
        self.community = community
        self.port = port
        self.timeout = timeout
        self.retries = retries
        self._lock = asyncio.Lock()
        self._engine: SnmpEngine | None = None

    async def async_setup(self) -> None:
        """Prépare le moteur SNMP, une fois, hors de la boucle d'événements.

        Construire un moteur pysnmp (et faire le tout premier échange) fait
        scanner ses répertoires de MIB : 38 accès disque au total, mesurés le
        15/10/2026. C'est de l'E/S bloquante, que Home Assistant refuse dans
        la boucle d'événements. On la fait donc dans un thread, une seule
        fois. Le moteur est ensuite réutilisé pour tous les échanges : en
        créer un par requête rejouerait ces 38 accès à chaque cycle.
        """
        if self._engine is None:
            self._engine = await asyncio.get_running_loop().run_in_executor(
                None, SnmpEngine
            )

    async def async_get(self, oids: list[str]) -> dict[str, Any]:
        """Lit une liste d'OID. Renvoie {oid: valeur brute ou None}."""
        if not oids:
            return {}
        async with self._lock:
            result: dict[str, Any] = {}
            for group in chunked(oids, MAX_VARBINDS_PER_REQUEST):
                if not group:
                    continue
                result.update(await self._async_get_group(group))
            return result

    async def _async_get_group(self, oids: list[str]) -> dict[str, Any]:
        if self._engine is None:
            await self.async_setup()
        transport = await UdpTransportTarget.create(
            (self.host, self.port), timeout=self.timeout, retries=self.retries
        )
        error_indication, error_status, error_index, var_binds = await get_cmd(
            self._engine,
            CommunityData(self.community, mpModel=1),
            transport,
            ContextData(),
            *[ObjectType(ObjectIdentity(oid)) for oid in oids],
            # Tous les OID sont numériques : aucune résolution de MIB.
            lookupMib=False,
        )
        if error_indication:
            raise CarelPcoWebConnectionError(
                f"{self.host}: {error_indication} (vérifier l'adresse, le port et la communauté SNMP)"
            )
        if error_status:
            index = int(error_index) - 1
            raising = oids[index] if 0 <= index < len(oids) else "?"
            raise CarelPcoWebResponseError(
                f"{self.host}: {error_status.prettyPrint()} sur {raising}"
            )
        values: dict[str, Any] = {}
        for oid, var_bind in zip(oids, var_binds):
            text = var_bind[1].prettyPrint()
            values[oid] = None if text in NO_SUCH_VALUE else text
        return values

    async def async_probe(self) -> tuple[str, str | None]:
        """Vérifie qu'on parle bien à un pCOWeb. Renvoie (sysDescr, MAC)."""
        values = await self.async_get([OID_SYS_DESCR, OID_CAREL_PROBE])
        description = values.get(OID_SYS_DESCR)
        if description is None:
            raise CarelPcoWebConnectionError(
                f"{self.host}: aucune réponse SNMP (communauté SNMP incorrecte ou SNMP désactivé)"
            )
        if values.get(OID_CAREL_PROBE) is None and "CAREL" not in str(description).upper():
            raise CarelPcoWebConnectionError(
                f"{self.host}: réponse SNMP mais ce n'est pas un contrôleur Carel pCOWeb"
            )
        return str(description), await self._async_mac()

    async def _async_mac(self) -> str | None:
        """Adresse MAC de la première interface (identifiant stable)."""
        try:
            values = await self.async_get([
                f"{OID_IF_PHYS_ADDRESS}.1", f"{OID_IF_PHYS_ADDRESS}.2",
            ])
        except CarelPcoWebError:
            return None
        for value in values.values():
            if value is None:
                continue
            text = str(value)
            if "0x" in text:
                hexa = text.split("0x")[-1].strip()
                if len(hexa) == 12:
                    return ":".join(hexa[i:i + 2] for i in range(0, 12, 2)).upper()
            if ":" in text and len(text) == 17:
                return text.upper()
        return None
