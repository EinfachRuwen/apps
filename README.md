# Ruwens Apps

Sammelt meine Android- und iOS-Apps an einer Stelle. Neue Apps und Updates erscheinen von selbst.

**Einrichten:** https://einfachruwen.github.io/apps am Handy öffnen.

| | App | Adresse |
|---|---|---|
| Android | F-Droid Basic | `https://einfachruwen.github.io/apps/fdroid/repo` |
| iPhone, iPad | SideStore oder AltStore | `https://einfachruwen.github.io/apps/ios.json` |

## So kommt eine App hinein

- **Öffentliches Projekt:** ein Release mit einer `.apk` oder `.ipa` genügt. Der Lauf sucht alle zwei Stunden, sofort geht es mit `gh workflow run store.yml -R EinfachRuwen/apps`.
- **Privates Projekt:** das fertige Paket hier als Release anlegen, Tag `name-version`, zum Beispiel `tresorfeed-1.0.0`. Je Name zählt das neueste. Das Paket ist damit öffentlich, der Quellcode nicht.
- **Eigene iOS-Quelle:** Adresse in `apps.json` unter `iosQuellen` eintragen.

Name, Beschreibung und Kategorie für Android stehen in `apps.json`, Symbole in `symbole/<Paketname>.png`. Beides ist freiwillig.

## Regeln für Updates

- Android nimmt ein Update nur mit demselben Signaturschlüssel und einem höheren `versionCode` an.
- iOS braucht eine höhere Version oder Build-Nummer.

## Aufbau

`sammeln.py` lädt die Pakete, `fdroid update` signiert den Android-Index, `seite.py` baut die Startseite, `bauen.sh` ruft alles auf. Der Schlüssel des Index liegt nur in den Secrets (`STORE_SCHLUESSEL`, `STORE_PASSWORT`), nie im Projekt. Er unterschreibt die Liste, nicht die Apps.
