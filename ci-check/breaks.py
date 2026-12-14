import pathlib, subprocess, sys
T = ["tests/test_export_fidelity.py"]
X, V = "visiofirm/utils/export_utils.py", "visiofirm/utils/video_export_utils.py"
B = [
    ("extent of the box, images", X, "Polygon.from_flat(outline).area", "(max_x - min_x) * (max_y - min_y)"),
    ("extent of the box, video", V, "annotation.polygon.area", "annotation.polygon.bbox.area"),
]
missed = 0
for name, path, old, new in B:
    p = pathlib.Path(path); s = p.read_text(encoding="utf-8")
    assert s.count(old) == 1, (name, s.count(old))
    p.write_text(s.replace(old, new), encoding="utf-8")
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "--no-header", "--tb=no", *T], capture_output=True, text=True)
    p.write_text(s, encoding="utf-8")
    found = r.returncode == 1
    missed += not found
    print("found " if found else "MISSED", name, "|", r.stdout.strip().splitlines()[-1], flush=True)
sys.exit(missed)
