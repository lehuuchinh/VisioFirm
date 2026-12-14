import pathlib, subprocess, sys
T = ["tests/test_import_fidelity.py", "tests/test_import_regressions.py"]
I, F, U = "visiofirm/services/importing.py", "visiofirm/utils/file_utils.py", "visiofirm/api/v1/uploads.py"
E = "except (TypeError, ValueError, ValidationFailed) as exc:\n                    # One bad annotation"
B = [
    ("a missing number is not caught", I, E, E.replace("TypeError, ", "")),
    ("a word for a number is not caught", I, E, E.replace("ValueError, ", "")),
    ("an empty box is not caught", I, E, E.replace(", ValidationFailed", "")),
    ("a bad one ends the file", I, "label, image.path, path.name, exc)\n                    continue", "label, image.path, path.name, exc)\n                    break"),
    ("box read in a polygon project", I, '    flat = segmentation[0] if isinstance', '    BBox.from_sequence(raw["bbox"]) if raw.get("bbox") else None\n    flat = segmentation[0] if isinstance'),
    ("polygon read in a box project", I, '        bbox = raw.get("bbox")\n', '        bbox = raw.get("bbox")\n        Polygon.from_flat(raw["segmentation"][0]) if raw.get("segmentation") else None\n'),
    ("a crowd mask taken for a list", I, "    if not isinstance(segmentation, list) or not segmentation:\n        return None\n", ""),
    ("import needs a category", F, 'anno.get("category_id")', 'anno["category_id"]'),
    ("preview needs a category", U, 'annotation.get("category_id")', 'annotation["category_id"]'),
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
