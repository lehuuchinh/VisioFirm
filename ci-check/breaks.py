import pathlib, subprocess, sys
T = ["tests/test_export_fidelity.py"]
X = "visiofirm/utils/export_utils.py"
B = [
    ("folder not escaped", X, "{escape(project_name)}", "{project_name}"),
    ("file name not escaped", X, "{escape(basename)}", "{basename}"),
    ("class not escaped", X, "{escape(label)}", "{label}"),
    ("class row not quoted", X, "[_csv_row(r.image_id, os.path.basename(r.path), context.label(r)) for", '[f"{r.image_id},{os.path.basename(r.path)},{context.label(r)}" for'),
    ("geometry row not quoted", X, "lines.append(_csv_row(record.image_id, name, annotation.label, *geometry))", 'lines.append(",".join(map(str, (record.image_id, name, annotation.label, *geometry))))'),
    ("corner for a centre", X, "geometry = (cx, cy, box.width", "geometry = (box.x, box.y, box.width"),
    ("rotation lost", X, "box.height, annotation.rotation or 0)", "box.height, 0)"),
    ("line end in each row", X, 'lineterminator=""', 'lineterminator="\\n"'),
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
