#!/usr/bin/env python3
"""Baut `seite/` aus `bau/`: Index für F-Droid, Quelle für SideStore und AltStore, Startseite fürs Handy."""
import html, json, pathlib, shutil, sys, urllib.parse

E, BAU, AUS = json.loads(pathlib.Path("apps.json").read_text()), pathlib.Path("bau"), pathlib.Path("seite")
finger = sys.argv[1].replace(":", "").strip().upper()
assert len(finger) == 64, "Fingerabdruck fehlt"
if AUS.exists():
    shutil.rmtree(AUS)
shutil.copytree(BAU / "fdroid/repo", AUS / "fdroid/repo", ignore=shutil.ignore_patterns("status"))
for d in ("icon.png",):
    shutil.copy(d, AUS / d)
shutil.copy(BAU / "ios.json", AUS / "ios.json")
(AUS / ".nojekyll").touch()

e = html.escape
index = json.loads((BAU / "fdroid/repo/index-v2.json").read_text())
def text(x): return next(iter(x.values())) if isinstance(x, dict) and x else (x or "")
def zeile(name, info, fassung, link): return f'<li><a href="{e(link)}"><b>{e(name)}</b><span>{e(info)}</span></a><i>{e(fassung)}</i></li>'
android, ios = [], []
for k, p in index["packages"].items():
    v = max(p["versions"].values(), key=lambda v: v["manifest"]["versionCode"])
    android.append((text(p["metadata"].get("name")) or k, text(p["metadata"].get("summary")), v["manifest"]["versionName"], f"fdroid/repo{v['file']['name']}"))
for a in json.loads((BAU / "ios.json").read_text())["apps"]:
    ios.append((a["name"], a.get("subtitle", ""), a["versions"][0]["version"], a["versions"][0]["downloadURL"]))
listen = {n: "\n".join(zeile(*x) for x in sorted(l, key=lambda x: x[0].lower())) for n, l in (("android", android), ("ios", ios))}
fd, js = f"{E['adresse']}/fdroid/repo?fingerprint={finger}", f"{E['adresse']}/ios.json"
q = urllib.parse.quote(js, safe="")
(AUS / "index.html").write_text(f"""<!doctype html>
<html lang="de"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self'; style-src 'unsafe-inline'">
<title>{e(E['name'])}</title><link rel="icon" href="icon.png">
<style>
:root{{color-scheme:light dark;--g:light-dark(#f4f1ea,#20262d);--f:light-dark(#fffdf8,#2a323b);--t:light-dark(#20262d,#f2eee5);--l:light-dark(#5d656e,#aab3bb);--k:light-dark(#1d6b59,#62cdb3)}}
body{{margin:0;background:var(--g);color:var(--t);font:17px/1.45 system-ui,sans-serif}}main{{max-width:620px;margin:auto;padding:32px 20px 60px}}
header{{display:flex;gap:16px;align-items:center;margin-bottom:28px}}header img{{width:64px;border-radius:15px}}h1{{font-size:30px;margin:0;line-height:1.1}}h2{{font-size:21px;margin:0 0 6px}}p{{margin:0 0 14px;color:var(--l)}}
section{{background:var(--f);border-radius:20px;padding:20px;margin-bottom:18px}}.k{{display:inline-block;background:var(--k);color:var(--f);padding:12px 18px;border-radius:12px;font-weight:600;text-decoration:none;margin:0 8px 8px 0}}
ul{{list-style:none;margin:12px 0 0;padding:0}}li{{display:flex;justify-content:space-between;gap:12px;align-items:center;border-top:1px solid color-mix(in srgb,var(--l) 25%,transparent)}}li a{{flex:1;padding:11px 0;color:inherit;text-decoration:none}}li span{{display:block;color:var(--l);font-size:15px}}i{{font-style:normal;color:var(--l);font-variant-numeric:tabular-nums}}
code{{font-size:13px;overflow-wrap:anywhere;color:var(--l)}}a{{color:var(--k)}}
</style>
<main><header><img src="icon.png" alt=""><h1>{e(E['name'])}</h1></header>
<section><h2>Android</h2><p>Einmal <a href="https://f-droid.org/packages/org.fdroid.basic/">F-Droid Basic</a> installieren, dann diese Sammlung hinzufügen. Neue Apps und Updates erscheinen dort von selbst.</p>
<a class="k" href="{e(fd.replace('https://', 'fdroidrepos://', 1))}">Zu F-Droid hinzufügen</a><br><code>{e(fd)}</code><ul>{listen['android']}</ul></section>
<section><h2>iPhone und iPad</h2><p>Einmal als Quelle hinzufügen. Neue Apps und Updates erscheinen dort von selbst.</p>
<a class="k" href="sidestore://source?url={q}">Zu SideStore</a><a class="k" href="altstore://source?url={q}">Zu AltStore</a><br><code>{e(js)}</code><ul>{listen['ios']}</ul></section>
</main></html>
""")
print(f"{len(android)} Android-Apps, {len(ios)} iOS-Apps")
