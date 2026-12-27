"""Write the credits the About page shows: every scan that appears in a picture or the video.
args: picture-credits.json render-log...    (scans.py prints a USED line for each piece it loads)"""
import json, os, re, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pieces import PIECES
LICENSE = {"CC Attribution": {"name": "CC BY 4.0", "url": "https://creativecommons.org/licenses/by/4.0/"}, "CC0 Public Domain": {"name": "CC0", "url": "https://creativecommons.org/publicdomain/zero/1.0/"}}
S = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sources.json"), encoding="utf-8"))
used = {PIECES[n]["scan"] for f in sys.argv[2:] for n in re.findall(r"^USED (\S+)", open(f, encoding="utf-8", errors="ignore").read(), re.M)}
out = [{"scan": k, "title": S[k]["title"], "by": S[k]["by"], "url": S[k]["url"], "license": LICENSE[S[k]["license"]]} for k in sorted(used, key=lambda k: (S[k]["by"].lower(), S[k]["title"].lower()))]
json.dump(out, open(sys.argv[1], "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=2); print(len(out), "scans credited; in the library but unused:", sorted({p["scan"] for p in PIECES.values()} - used))
