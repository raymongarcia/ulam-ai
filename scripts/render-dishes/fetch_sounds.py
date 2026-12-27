"""Fetch the recordings sound.py mixes. All are CC0: no credit needed, commercial use allowed. args: sounds_dir"""
import json, os, sys, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
root = sys.argv[1]
UA = {"User-Agent": "Mozilla/5.0"}
VCSL = "https://raw.githubusercontent.com/sgossner/VCSL/master/"
# BigSoundBank numbers: https://bigsoundbank.com/licenses.html
COOKING = {"0144": "steak frying in a pan", "2857": "fireplace", "2507": "churros frying in oil", "1432": "potato chips crunched", "0596": "celery snapped",
           "1155": "hot water poured into a mug", "0492": "pot of broth simmering", "0149": "water boiling"}


def get(url, tries=6):
    for _ in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=25) as r: return r.read()
        except Exception as e: err = e
    raise err


def save(job):
    path, url = job; path = os.path.join(root, path)
    if os.path.exists(path) and os.path.getsize(path) > 1000: return True
    os.makedirs(os.path.dirname(path), exist_ok=True); d = get(url)
    if d[:1] == b"<": return False  # a web page instead of a sound
    open(path, "wb").write(d); return True


tree = [t["path"] for t in json.loads(get("https://api.github.com/repos/sgossner/VCSL/git/trees/master?recursive=1"))["tree"]]
play = lambda p: ("Strumstick" in p and ("_vl2" in p or "_vl3" in p)) or "Struck Idiophones/Cajon/" in p or ("Shaker, Small" in p and "Roll" not in p)
jobs = [(f"rec/{n}.mp3", f"https://bigsoundbank.com/UPLOAD/mp3/{n}.mp3") for n in COOKING] + [("vcsl/" + os.path.basename(p), VCSL + urllib.parse.quote(p)) for p in tree if p.endswith(".wav") and play(p)]
with ThreadPoolExecutor(6) as ex: ok = list(ex.map(save, jobs))
print(sum(ok), "of", len(jobs), "recordings; missing:", [j[0] for j, k in zip(jobs, ok) if not k])
