#!/usr/bin/env python3
"""Sammelt Android- und iOS-Apps aus den Releases aller öffentlichen Projekte des Kontos.

Ergebnis in `bau/`: `fdroid/repo/*.apk` samt Beschreibungen für `fdroid update`, `ios.json` für SideStore und AltStore.
Schlägt eine Quelle fehl, bricht der Lauf ab. Die zuletzt veröffentlichte Fassung bleibt dann stehen.
"""
import hashlib, io, json, os, pathlib, plistlib, re, shutil, sys, urllib.request, zipfile

EINST = json.loads(pathlib.Path("apps.json").read_text())
KONTO, BAU = EINST["konto"], pathlib.Path("bau")
HIER = os.environ.get("GITHUB_REPOSITORY", f"{KONTO}/apps").split("/")[1]
MAX = 400 << 20


def holen(url, api=False):
    kopf = {"User-Agent": "apps-sammlung"}
    if api:
        kopf["Accept"] = "application/vnd.github+json"
        if os.environ.get("GH_TOKEN"):
            kopf["Authorization"] = f"Bearer {os.environ['GH_TOKEN']}"
    for versuch in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=kopf), timeout=120) as a:
                d = a.read(MAX + 1)
            if len(d) > MAX:
                sys.exit(f"Zu groß: {url}")
            return d
        except OSError as f:
            if versuch == 3:
                raise
            print(f"Noch ein Versuch für {url}: {f}")


def api(pfad):
    return json.loads(holen(f"https://api.github.com/{pfad}", api=True))


def projekte():
    alle, seite = [], 1
    while True:
        x = api(f"users/{KONTO}/repos?per_page=100&page={seite}")
        alle += x
        if len(x) < 100:
            break
        seite += 1
    return sorted(p["name"] for p in alle if not p["private"] and p["name"] not in EINST["ausgeschlossen"])


def releases(projekt):
    """Neueste zuerst. In dieser Sammlung selbst zählt je App (Tag `name-version`) das neueste, sonst das neueste des Projekts."""
    r = sorted((x for x in api(f"repos/{KONTO}/{projekt}/releases?per_page=100") if not x["draft"]), key=lambda x: x["published_at"], reverse=True)
    for endung in (".apk", ".ipa"):
        gesehen = set()
        for x in r:
            dateien = [a for a in x["assets"] if a["name"].lower().endswith(endung)]
            app = x["tag_name"].rsplit("-", 1)[0] if projekt == HIER else projekt
            if dateien and app not in gesehen:
                gesehen.add(app)
                yield endung, x, dateien


def laden(a):
    d = holen(a["browser_download_url"])
    if a.get("digest") and a["digest"] != "sha256:" + hashlib.sha256(d).hexdigest():
        sys.exit(f"Prüfsumme falsch: {a['name']}")
    return d


def ios_eintrag(a, x):
    """Ohne mitgelieferte Quelle kommen die Angaben aus der App selbst."""
    d = laden(a)
    with zipfile.ZipFile(io.BytesIO(d)) as z:
        info = plistlib.loads(z.read(next(n for n in z.namelist() if re.fullmatch(r"Payload/[^/]+\.app/Info\.plist", n))))
    name = info.get("CFBundleDisplayName") or info["CFBundleName"]
    return {
        "name": name, "bundleIdentifier": info["CFBundleIdentifier"], "developerName": KONTO, "localizedDescription": name,
        "iconURL": next((b["browser_download_url"] for b in x["assets"] if b["name"].lower().endswith(".png")), f"https://github.com/{KONTO}.png"),
        "versions": [{"version": info["CFBundleShortVersionString"], "buildVersion": str(info["CFBundleVersion"]), "date": x["published_at"], "localizedDescription": (x["body"] or "")[:1500],
                      "downloadURL": a["browser_download_url"], "size": len(d), "sha256": hashlib.sha256(d).hexdigest(), "minOSVersion": info.get("MinimumOSVersion", "17.0")}],
        "appPermissions": {"entitlements": [], "privacy": {k: v for k, v in info.items() if k.startswith("NS") and k.endswith("UsageDescription")}},
    }


def main():
    repo, meta = BAU / "fdroid/repo", BAU / "fdroid/metadata"
    repo.mkdir(parents=True, exist_ok=True), meta.mkdir(parents=True, exist_ok=True)
    ios = {}

    def dazu(apps, woher):
        for a in apps:
            if ios.setdefault(a["bundleIdentifier"], a) is a:
                print(f"iOS      {a['name']} {a['versions'][0]['version']} ({woher})")

    for u in EINST["iosQuellen"]:
        dazu(json.loads(holen(u))["apps"], u)
    for p in projekte():
        for endung, x, dateien in releases(p):
            if endung == ".apk":
                for a in dateien:
                    (repo / f"{p}-{x['id']}-{re.sub(r'[^A-Za-z0-9._-]', '_', a['name'])}").write_bytes(laden(a))
                    print(f"Android  {a['name']} ({p}, {x['tag_name']})")
                continue
            quelle = next((b for b in x["assets"] if re.search(r"(sidestore|altstore|quelle).*\.json$", b["name"], re.I)), None)
            dazu(json.loads(laden(quelle))["apps"] if quelle else [ios_eintrag(a, x) for a in dateien], p)
    for kennung, m in EINST["android"].items():
        # JSON ist gültiges YAML
        (meta / f"{kennung}.yml").write_text(json.dumps(m, ensure_ascii=False, indent=1))
        symbol = pathlib.Path(f"symbole/{kennung}.png")
        if symbol.exists():
            (meta / kennung / "en-US/images").mkdir(parents=True, exist_ok=True)
            shutil.copy(symbol, meta / kennung / "en-US/images/icon.png")
    if not list(repo.glob("*.apk")) or not ios:
        sys.exit("Nichts gefunden, das kann nicht stimmen.")
    (BAU / "ios.json").write_text(json.dumps({"name": EINST["name"], "identifier": "io.github.einfachruwen.apps", "subtitle": "Meine eigenen Apps", "iconURL": f"{EINST['adresse']}/icon.png",
                                              "website": EINST["adresse"], "apps": sorted(ios.values(), key=lambda a: a["name"].lower()), "news": []}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
