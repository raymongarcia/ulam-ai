"""Fetch CC0 assets from Poly Haven concurrently, md5-checked."""
import sys, os, json, hashlib, urllib.request
from concurrent.futures import ThreadPoolExecutor
root = sys.argv[1]
UA = {"User-Agent": "asset-fetch/1.0"}
def get(url, tries=8):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=12) as r: return r.read()
        except Exception as e: err = e
    raise err
hdris = {"warm_restaurant":"2k","warm_restaurant_night":"1k"}
tex = {"wood_table_worn":"2k","dark_wooden_planks":"2k","wood_table_001":"2k"}
models = {}
jobs = []
def add(rel, f): jobs.append((os.path.join(root, rel), f["url"], f.get("md5")))
def manifest(a): return a, json.loads(get("https://api.polyhaven.com/files/" + a))
with ThreadPoolExecutor(8) as ex: M = dict(ex.map(manifest, [*hdris, *tex, *models]))
for a, r in hdris.items(): add(f"hdri/{a}.hdr", M[a]["hdri"][r]["hdr"])
for a, r in tex.items():
    for m in ("Diffuse","Rough","nor_gl","Displacement"):
        if m in M[a]: add(f"tex/{a}_{m}.jpg", M[a][m][r]["jpg"])
for a, r in models.items():
    g = M[a]["gltf"][r]["gltf"]; add(f"models/{a}/{a}.gltf", g)
    for rel, f in g["include"].items(): add(f"models/{a}/{rel}", f)
def run(j):
    p, u, md5 = j
    if os.path.exists(p) and md5 and hashlib.md5(open(p,"rb").read()).hexdigest() == md5: return True, 0, p
    os.makedirs(os.path.dirname(p), exist_ok=True)
    d = get(u)
    ok = md5 is None or hashlib.md5(d).hexdigest() == md5
    if ok: open(p, "wb").write(d)
    return ok, len(d), os.path.relpath(p, root)
with ThreadPoolExecutor(8) as ex: res = list(ex.map(run, jobs))
print(sum(r[1] for r in res)//1024, "KB,", len(res), "files; bad:", [r[2] for r in res if not r[0]])
