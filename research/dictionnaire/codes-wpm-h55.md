# Codes d état du WPM 2006 plus (WPM_H_55) — décodage pour Home Assistant

Généré le 2026-10-15 depuis la liste de points officielle du NWPM
(section 5.5, **colonne « H-Software »** = espace d index du régulateur H_55).
Ces mêmes valeurs sont reproduites à l identique dans le document vendeur
« Modbus RTU Anbindung » 08/2023 (colonne WPM_H), ce qui les corrobore.

Rappel : chaque emplacement est lu en SNMP `1.3.6.1.4.1.9839.2.1.<TYPE>.<INDEX>.0`.
Valeur `0` = aucun défaut / aucun blocage actif.

## Statusmeldungen — table SNMP `.2[14]` (analogique, code d état lu par la carte)

| Valeur | Allemand (officiel) | Français |
|---:|---|---|
| 0 | Aus | arrêt |
| 1 | Wärmepumpe Ein Heizen | PAC en chauffe |
| 2 | Wärmepumpe Ein Heizen | PAC en chauffe |
| 3 | Wärmepumpe Ein Schwimmbad | PAC en chauffe piscine |
| 4 | Wärmepumpe Ein Warmwasser | PAC en ECS |
| 5 | Wärmepumpe Ein Heizen + 2.Wärmeerzeuger | PAC chauffe + 2e générateur |
| 6 | Wärmepumpe Ein Schwimmbad + 2.Wärmeerzeuger | PAC piscine + 2e générateur |
| 7 | Wärmepumpe Ein Warmwasser + 2.Wärmeerzeuger | PAC ECS + 2e générateur |
| 8 | Primärpumpenvorlauf | pré-démarrage pompe primaire |
| 9 | Heizung Spülen | rinçage chauffage |
| 10 | Sperre (siehe Wert für Sperren J-Software) | blocage (voir code Sperren, logiciel J) |
| 11 | Untere Einsatzgrenze | limite de fonctionnement basse |
| 12 | Niederdruckgrenze | seuil basse pression |
| 13 | Niederdruckabschaltung | coupure basse pression |
| 14 | Hochdrucksicherung | sécurité haute pression |
| 15 | Schaltspielsperre | blocage anti-cyclage |
| 16 | Mindeststandzeit | temps d arrêt minimal |
| 17 | Netzbelastung | limitation réseau (EVU) |
| 18 | Durchflussüberwachung | surveillance du débit |
| 19 | 2.Wärmeerzeuger | 2e générateur |
| 20 | Niederdruck Sole | basse pression eau glycolée |
| 21 | Wärmepumpe Ein Abtauen | PAC en dégivrage |
| 22 | Obere Einsatzgrenze | limite de fonctionnement haute |
| 23 | Sperre Extern | blocage externe |
| 24 | Betriebsmodus Kühlung | mode rafraîchissement |
| 25 | Frostschutz Kälte | protection antigel froid |
| 26 | Vorlaufgrenze | limite de départ |
| 27 | Taupunktwächter | garde point de rosée |
| 28 | Taupunkt | point de rosée |
| 29 | Kühlen passiv | rafraîchissement passif |

## Störmeldungen — table SNMP `.2[13]` (analogique, code de défaut)

| Valeur | Allemand (officiel) | Français |
|---:|---|---|
| 0 | kein Fehler | aucun défaut |
| 3 | Last Verdichter | charge compresseur |
| 4 | Codierung | codage (résistance de codage) |
| 5 | Niederdruck | basse pression |
| 6 | Frostschutz | antigel |
| 7 | Aussenfühler Kurzschluss oder Bruch | sonde extérieure : court-circuit ou rupture |
| 8 | Rücklauffühler Kurzschluss oder Bruch | sonde retour : court-circuit ou rupture |
| 9 | Warmwasserfühler Kurzschluss oder Bruch | sonde ECS : court-circuit ou rupture |
| 10 | Frostschutzfühler Kurzschluss oder Bruch | sonde antigel : court-circuit ou rupture |
| 11 | 2.Heizkreis Fühler Kurzschluss oder Bruch | sonde 2e circuit : court-circuit ou rupture |
| 12 | Eingefrierschutzfühler Kurzschluss oder Bruch | sonde protection gel : court-circuit ou rupture |
| 13 | Niederdruck Sole | basse pression eau glycolée |
| 14 | Motorschutz Primär | protection moteur primaire |
| 15 | Durchfluss | débit |
| 16 | Warmwasser | ECS |
| 17 | Hochdruck | haute pression |
| 19 | Heissgasthermostat | thermostat gaz chaud |
| 20 | Einsatzgrenze Kühlung | limite rafraîchissement |
| 23 | Temperatur Differenz | écart de température |

## Sperren — table SNMP `.2[94]` (analogique, code de blocage)

| Valeur | Allemand (officiel) | Français |
|---:|---|---|
| 1 | Außentemperatur | température extérieure |
| 2 | Bivalent-Alternativ | bivalent alternatif |
| 3 | Bivalent-Regenerativ | bivalent régénératif |
| 4 | Rücklauf | retour |
| 5 | Warmwasser | ECS |
| 6 | Systemkontrolle | contrôle système |
| 7 | EVU-Sperre | blocage fournisseur (tarif EVU) |

## Utilisation côté Home Assistant

Un `template sensor` lit la valeur brute (entier) puis la traduit avec ces tables :

```jinja
{% set s = states('sensor.carel_pcoweb_status')|int(0) %}
{{ {0:'arrêt', 1:'PAC en chauffe', 4:'PAC en ECS', 21:'PAC en dégivrage', 23:'blocage externe'}.get(s, s) }}
```

Les trois valeurs sont à `0` sur l installation au 15/10/2026 : aucun défaut, aucun blocage, arrêt.
Surveiller `.2[13]` (défauts) et `.2[94]` (blocages) : toute valeur non nulle mérite une notification.
