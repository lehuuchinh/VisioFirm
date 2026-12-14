"""COCO's own `area` against the extent and against the enclosed area."""
import json, pathlib, statistics, sys
from visiofirm.domain import Polygon
coco = json.loads((pathlib.Path(sys.argv[1]) / "instances_val2017.json").read_text())
size = lambda a: "small" if a < 32**2 else "medium" if a < 96**2 else "large"
ext, enc, wrong_ext, wrong_enc, n = [], [], 0, 0, 0
for a in coco["annotations"]:
    if a["iscrowd"] or len(a["segmentation"]) != 1 or not a["area"]:
        continue
    p = Polygon.from_flat(a["segmentation"][0])
    xs, ys = p.points[0::2], p.points[1::2]
    e = (max(xs) - min(xs)) * (max(ys) - min(ys))
    n += 1
    ext.append(e / a["area"]); enc.append(p.area / a["area"])
    wrong_ext += size(e) != size(a["area"]); wrong_enc += size(p.area) != size(a["area"])
print(n, "objects of one polygon in val2017")
print("extent / COCO's area: median", round(statistics.median(ext), 3), "other size:", wrong_ext, f"{wrong_ext/n:.1%}")
print("enclosed / COCO's area: median", round(statistics.median(enc), 3), "other size:", wrong_enc, f"{wrong_enc/n:.1%}")
