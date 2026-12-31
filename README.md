# Proton Drive als Sicherungsort für Home Assistant

Sichere dein Home Assistant nach **Proton Drive**, ohne für jede Sicherung die App öffnen zu müssen. Diese Integration ergänzt das gewohnte Backup-Menü: Dort bestimmst du Inhalt, Zeitplan und Verschlüsselung. Die [Begleit-App](https://github.com/Fighterbomber001/Proton-drive-4-Homeassistant-App) übernimmt die Proton-Anmeldung und überträgt das Archiv.

[Einrichtung im Handbuch](HANDBUCH.md#installation-und-kopplung) · [App für Home Assistant OS](https://github.com/Fighterbomber001/Proton-drive-4-Homeassistant-App) · [Wiederherstellung](HANDBUCH.md#download-und-wiederherstellung-erproben)

## Neu in Version 1.0.2

Unter **Einstellungen → System → Backups** erkennst du den Speicherort **Proton Drive** am pink-lila Ordner von [Proton Drive](https://proton.me/drive). Die [Begleit-App ab 1.0.2](https://github.com/Fighterbomber001/Proton-drive-4-Homeassistant-App) zeigt das gleiche Symbol im App-Store. Deine bisherigen Sicherungsziele bleiben erhalten.

## Änderungen in Version 1.0.1

Die [Begleit-App 1.0.1](https://github.com/Fighterbomber001/Proton-drive-4-Homeassistant-App) hält intakte Sicherungen sichtbar, wenn ein anderes Archiv fehlt. Die Integration prüft in ihren Tests jetzt auch die Einrichtung, die erneute Anmeldung und den Wechsel der App-Adresse.

[Änderungen](CHANGELOG.md) · [Antworten auf die Codeprüfung und Testergebnisse](https://github.com/Fighterbomber001/Proton-drive-4-Homeassistant-App/blob/main/docs/review-2026-12-30.md)

## So sieht eine bestätigte Sicherung aus

Die Beispiele zeigen das Dashboard der **Begleit-App** mit erfundenen Sicherungsnamen, Größen und Zeiten. Es werden keine privaten Daten angezeigt.

![Ausschnitt der App mit bestätigten Proton-Sicherungen, ihren Sicherungsdaten und Größen](docs/bilder/dashboard-sicherungen.png)

**So liest du die Übersicht:** Das Datum der letzten bestätigten Sicherung entspricht dem neuesten Eintrag in der Tabelle. Die App zeigt bis zu 14 Einträge. Das ist kein Aufbewahrungslimit: Ältere Proton-Kopien werden deswegen nicht automatisch gelöscht.

<details>
<summary>Wie sieht eine laufende Übertragung aus?</summary>

![App-Dashboard mit verbundenem Konto und dem aktiven Upload „Automatische Sicherung“](docs/bilder/dashboard-upload.png)

Ein aktiver Upload und die Zahl der **wartenden** Uploads sind getrennte Angaben. Auch bei einer leeren Warteschlange kann gerade ein Archiv übertragen werden.

</details>

## Einrichtung

**Voraussetzungen:** Home Assistant OS auf amd64 (x86-64), Home Assistant Core ab 2026.11.2 und ein Proton-Konto mit ausreichend freiem Speicher.

1. Installiere die [Begleit-App](https://github.com/Fighterbomber001/Proton-drive-4-Homeassistant-App) unter **Einstellungen → Apps**. Aktiviere ihre native Backup-Anbindung, richte den lokalen Kopplungsschlüssel ein und melde dich in der App bei Proton an.
2. Füge dieses Repository unter **Einstellungen → Marketplace → Aus Link hinzufügen** hinzu. Installiere die Integration und folge gegebenenfalls der Aufforderung zum Core-Neustart.
3. Wähle **Einstellungen → Geräte & Dienste → Integration hinzufügen → Proton Drive**. Trage die interne App-Adresse und denselben lokalen Kopplungsschlüssel ein.
4. Wähle unter **Einstellungen → System → Backups** den zusätzlichen Sicherungsort **Proton Drive**. Teste eine kleine manuelle Sicherung und lade sie von diesem Ziel wieder herunter.

**Für den Notfall:** Bewahre den Home-Assistant-Notfallschlüssel getrennt auf und behalte einen weiteren Sicherungsort. Ein bestätigter Upload ersetzt keine erprobte Wiederherstellung.

**Aufbewahrung:** Diese Anbindung löscht keine Proton-Kopien. Die
Aufbewahrungsregeln von Home Assistant räumen Proton Drive deshalb nicht auf.
Die manuelle Bereinigung erklärt das
[Handbuch](HANDBUCH.md#ablage-und-aufbewahrung-in-proton-drive).

[Handbuch](HANDBUCH.md) · [Sicherheit](SECURITY.md) · [Disclaimer](DISCLAIMER.md)

Dies ist ein unabhängiges Community-Projekt, kein offizielles Produkt von Proton oder Home Assistant. „Proton“ und „Proton Drive“ sind Marken der Proton AG; siehe [Protons Nutzungsbedingungen](https://proton.me/legal/terms), Abschnitt 8. Die Proton-CLI wird von der separaten App beim Erstellen ihres Images von Proton bezogen und ist nicht Teil des Repository-Quellcodes.
