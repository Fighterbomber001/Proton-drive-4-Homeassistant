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
