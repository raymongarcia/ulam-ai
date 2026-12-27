"""Download the 3D scans named in sources.json from the open Objaverse collection. args: scan_dir
Each goes into its own folder, scan_dir/glb/KEY/model.glb, ready for level.py."""
import json, os, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
root = sys.argv[1]; S = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sources.json"), encoding="utf-8"))


def get(k):
    f = f"{root}/glb/{k}/model.glb"; os.makedirs(os.path.dirname(f), exist_ok=True)
    if os.path.exists(f) and os.path.getsize(f) == S[k]["size"]: return k, True
    for _ in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request("https://huggingface.co/datasets/allenai/objaverse/resolve/main/" + S[k]["path"], headers={"User-Agent": "Mozilla/5.0"}), timeout=60) as r, open(f, "wb") as o:
                while b := r.read(1 << 20): o.write(b)
            if os.path.getsize(f) == S[k]["size"]: return k, True
        except Exception: pass
    return k, False


with ThreadPoolExecutor(6) as ex: bad = [k for k, ok in ex.map(get, S) if not ok]
print(len(S) - len(bad), "of", len(S), "scans; missing:", bad)
