#!/bin/bash
# Sammeln, Android-Index signieren, Seite bauen. Braucht store.p12, STORE_PASSWORT und fdroidserver.
set -euo pipefail
cd "$(dirname "$0")"
rm -rf bau seite
python3 sammeln.py
cp config.yml icon.png store.p12 bau/fdroid/ && chmod 600 bau/fdroid/config.yml bau/fdroid/store.p12
(cd bau/fdroid && fdroid update --create-metadata --pretty)
F=$(keytool -list -v -keystore store.p12 -storepass:env STORE_PASSWORT -alias apps 2>/dev/null | grep -m1 'SHA256:' | sed 's/.*SHA256: *//')
python3 seite.py "$F"
# Nichts Geheimes darf in der Seite landen
if find seite \( -name '*.p12' -o -name 'config.yml' -o -name '*.jks' \) | grep -q .; then echo "Schlüssel in der Seite!"; exit 1; fi
