"""Write an offline figure to stdout. Run from the task directory."""
from pathlib import Path
import base64
import json

root = Path(__file__).resolve().parent
data = json.loads((root / "placements.json").read_text())
print("""<!doctype html><meta charset=utf-8><title>Panel A | competing poses</title>
<style>body{font:16px/1.5 system-ui;max-width:1060px;margin:auto;padding:24px;color:#183933}
figure{display:inline-block;width:48%;margin:1%}svg{width:100%;background:#233532}
text{fill:white;paint-order:stroke;stroke:#152e26;stroke-width:4px;font-weight:bold}</style>
<h1>Panel A | competing poses</h1>
<p>Each row compares exterior poses or the same placements with mirrored interior photographs.
Exterior IDs appear on both views. Center distances are fitted for display and carry no reward.</p>""")
for group in ("1", "2"):
    if group == "1":
        print("<h2>E06 → E07</h2><p>Only the angles for join 4 change. The neighboring angles are fixed to isolate this choice.</p>")
        box = "-360 -285 840 900"
    else:
        print("<h2>Joins 6, 7, 8 and 11</h2><p>Compare the interior across E10 and E09. Both layouts have small rotational closure errors.</p>")
        box = "-680 -540 1300 1230"
    for side in ("front", "back"):
        back = side == "back"
        for g, run, coords in data["views"]:
            if g != group:
                continue
            label = {"GT": "Source angles", "x": "xhigh join 4", "h2": "High 2"}[run]
            face = "interior" if back else "exterior"
            print(f'<figure><figcaption>{label} · {face}</figcaption><svg viewBox="{box}">')
            labels = []
            for key, (angle, x, y) in coords.items():
                center = data["centers"][key]
                cx, cy = center[side]
                i = int(key)
                name = f"I{data['backs'][i-1]:02}.png" if back else f"E{i:02}.png"
                raw = (root.parent / "environment" / "assets" / name).read_bytes()
                image = base64.b64encode(raw).decode()
                flip = f"rotate({center['rotation']}) scale(1 -1)" if back else ""
                transform = f"translate({x} {y}) rotate({angle}) {flip} translate({-cx-.5} {-cy-.5})"
                print(f'<image width="1024" height="1024" transform="{transform}" href="data:image/png;base64,{image}"/>')
                labels.append(f'<text x="{x}" y="{y}" text-anchor="middle" font-size="{24 if group=="1" else 32}">E{i:02}</text>')
            print("".join(labels), "</svg></figure>")
print('<p>Photographs adapted from <a href="https://zenodo.org/records/21553799">Daxinzhuang-18K</a>, Ji et al., CC BY 4.0. See NOTICE for attribution and transformations.</p>')
