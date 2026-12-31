# 1.0.2

- Im Backup-Menü und unter Geräte & Dienste ersetzt der pink-lila Ordner von [Proton Drive](https://proton.me/drive) den Downloadpfeil. Das Symbol liegt auch für hochauflösende Bildschirme vor.
- Bestehende Kopplungen und Sicherungsziele bleiben unverändert.
- Der Kopplungstest räumt offene Formulare auch bei einer fehlgeschlagenen Prüfung auf. Ein neuer Test deckt diesen Fehlerfall ab.
- Die [Entwicklungsanleitung](ENTWICKLUNG.md) erklärt, wie lokale Tests mit anderen Core-Versionen und die beiden festen Vergleichsläufe zusammenpassen.

# 1.0.1

- Echte Home-Assistant-Konfigurationsabläufe für Koppeln, Duplikaterkennung,
  erneute Anmeldung, Adresswechsel und abweichende App-Identität getestet.
- Adaptertests laufen mit der installierten Home-Assistant-Version und werden
  nicht mehr bei einer abweichenden Patchversion still übersprungen.
- Verpflichtende Testläufe schlagen bei fehlendem Home Assistant fehl.
  Die Linux-Testmatrix prüft Core 2026.11.2 und 2026.12.4.
- Aufbewahrungsgrenze und manuelle Proton-Bereinigung im Handbuch erläutert.
  Die korrigierte Inventarabfrage und der Manifest-Cache gehören zur App 1.0.1.

# 1.0.0

Die Custom Integration registriert Proton Drive als zusätzlichen
Sicherungsort im Backup-Menü von Home Assistant. Sie delegiert Upload und
Download an die separat installierte Home Assistant OS App.
