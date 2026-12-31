# Wie die Integration mit der App spricht

Die Integration registriert den Sicherungsort im Backup-Menü von Home Assistant. Sie verwaltet weder den Proton-Login noch einen eigenen Sicherungszeitplan.

- `custom_components/proton_drive_backup/config_flow.py` koppelt die App. Die Installations-ID bindet eine bestehende Kopplung an dieselbe App, auch wenn sich Schlüssel oder interne Adresse ändern.
- `backup.py` übersetzt die Operationen von Home Assistant in Aufrufe an die App. Das Löschen eines Backups wird nicht als unterstützte Operation angekündigt.
- `client.py` transportiert die Daten in Abschnitten. Er folgt keinen HTTP-Weiterleitungen mit dem lokalen Kopplungsschlüssel. Antwortet die App vorzeitig, muss die Integration auch das asynchrone Schließen der Backup-Quelle abwarten.

## Lokal testen

Der reine Transportlauf benötigt Python 3.12+ und `aiohttp`:

```sh
python -m pip install aiohttp
python -B -m unittest discover -s tests -t . -v
```

### Welche Core-Version zählt?

- **Ohne Home Assistant** laufen nur die Transporttests. Die Ausgabe kennzeichnet die übersprungenen HA-Tests. Mit `PROTON_BACKUP_REQUIRE_HA=1` bricht der Lauf bei fehlendem Core ab.
- **Lokal** laufen die HA-Tests bewusst mit der installierten Core-Version. So fällt nach einem Update auf, wenn Home Assistant etwa die Einrichtung oder die Backup-Schnittstelle ändert. Ein erfolgreicher Lauf mit einer anderen Version ist ein zusätzlicher Hinweis und erweitert die zugesicherte Unterstützung nicht.
- **Vor der Veröffentlichung** müssen beide festgelegten Versionen in [GitHub Actions](.github/workflows/tests.yml) bestehen. Wenn nur eine weitere lokale Version scheitert, notiere die Core-Version und den betroffenen Test. Wiederhole ihn mit beiden Vergleichsversionen in getrennten Umgebungen und prüfe die Schnittstellenänderung, bevor du die Erwartungen anpasst.

Die tatsächlich verwendete Version zeigt `python -c "from homeassistant.const import __version__; print(__version__)"`. Die Versionsprüfung beeinflusst ausschließlich die Tests.

### Vollständiger Testlauf

Für die vollständigen HA-Adapter- und Konfigurationsablauftests ein eigenes Python-3.14-Testumfeld mit Home Assistant Core verwenden. Die lokale CI-Datei `.github/workflows/tests.yml` prüft die beiden festgelegten Core-Versionen `2026.11.2` und `2026.12.4`. Beide Matrixläufe sind verpflichtend und verwenden denselben vollständigen Testbefehl. Die Core-Version ist festgelegt; die nicht von Core festgelegten transitiven Abhängigkeiten sind kein vollständiger Paket-Lock.

```sh
python -m venv .venv-ha
. .venv-ha/bin/activate
python -m pip install 'homeassistant==2026.11.2'
PROTON_BACKUP_REQUIRE_HA=1 python -B -m unittest discover -s tests -t . -v
```

Unter PowerShell nach dem Erstellen der Umgebung:

```powershell
.\.venv-ha\Scripts\python.exe -m pip install 'homeassistant==2026.11.2'
$env:PROTON_BACKUP_REQUIRE_HA = '1'
.\.venv-ha\Scripts\python.exe -B -m unittest discover -s tests -t . -v
```

Für den neueren Vergleich eine getrennte Umgebung anlegen und `homeassistant==2026.12.4` installieren. `PROTON_BACKUP_REQUIRE_HA=1` verhindert, dass ein fehlendes HA-Paket als erfolgreicher Lauf mit ausschließlich übersprungenen HA-Tests erscheint. Ein eigener Regressionstest prüft dieses Verhalten auch auf Rechnern, auf denen HA installiert ist.

`test_config_flow_ha.py` startet den echten HA-Konfigurationsmanager über `flow.async_init` und `flow.async_configure`. Geprüft werden Erstkopplung, doppelte Installations-ID, ungültige Adresse bzw. Schlüssel, abgemeldete oder fehlerhaft antwortende App, erneute Authentifizierung und Änderung der App-Verbindung. Bei einer anderen Installations-ID bleiben bestehende Eintrags-ID, Ziel und Zugangsdaten erhalten; nach einer korrekten Änderung wird derselbe Eintrag aktualisiert und sein Neuladen angefordert. Fehler erlauben einen erneuten Versuch.

Jeder Fehlerfall schließt sein offenes Kopplungsformular auch bei einer fehlgeschlagenen Testprüfung. Ein Regressionstest löst gezielt eine falsche Erwartung aus und prüft anschließend, ob der Konfigurationsmanager noch einen offenen Vorgang für diese Integration meldet.

Dabei bleiben HA-Klassen, Formulare, Eintragsverwaltung und der ausgelieferte HTTP-Client echt. Nur das anschließende Einrichten bzw. Neuladen des Laufzeitagenten wird in den Ablauftests abgefangen; eigene Adaptertests prüfen dessen Einrichtung, Abmeldung und Backup-Operationen. Die HA-HTTP-Sitzungsfabrik wird für die Tests durch eine echte lokale `aiohttp`-Sitzung ersetzt. Dadurch müssen keine Netzwerk- oder Zeroconf-Dienste im Heimnetz gestartet werden. Alle HTTP-Gegenstellen laufen auf Loopback. Die Tests ersetzen HA nicht durch selbst geschriebene HA-Nachbildungen.

Ist zusätzlich das Begleit-Repository vorhanden, dessen `proton_drive_backup/rootfs/app` ins `PYTHONPATH` aufnehmen: Dann laufen auch die zwei repositoryübergreifenden Tests mit dem echten Client und der echten HTTP-Schnittstelle der App, ohne Proton-Konto. Ohne diese App-Quellen werden nur diese zwei Tests separat übersprungen; `PROTON_BACKUP_REQUIRE_HA` macht die App-Abhängigkeit nicht verpflichtend.

Diese Tests führen keine Sicherung oder Wiederherstellung auf einem produktiven System aus.
