"""Import COCO's own label file for the images that hold a box without a size."""
import json, pathlib, shutil, sys, tempfile, traceback, uuid
sys.path.insert(0, "tests")
import conftest  # noqa: F401
from conftest import ensure_organisation
from visiofirm.db.repository import ProjectRepository
from visiofirm.domain import SetupType
from visiofirm.services.importing import import_annotations

src = pathlib.Path(sys.argv[1])
for split in ("train2017", "val2017"):
    coco = json.loads((src / f"instances_{split}.json").read_text())
    images = {i["id"]: i for i in coco["images"]}
    bad = [a for a in coco["annotations"] if a["bbox"][2] <= 0 or a["bbox"][3] <= 0]
    print(split, len(coco["images"]), "images,", len(coco["annotations"]), "annotations, boxes without a size:", len(bad))
    for a in bad:
        print("  annotation", a["id"], "image", images[a["image_id"]]["file_name"], "bbox", a["bbox"], "crowd", a["iscrowd"])
    odd = [a["id"] for a in coco["annotations"] if isinstance(a["segmentation"], list) and a["segmentation"] and len(a["segmentation"][0]) % 2]
    print("  odd polygons", odd[:5])
    for setup in (SetupType.BOUNDING_BOX, SetupType.SEGMENTATION):
        root = pathlib.Path(tempfile.mkdtemp())
        repo = ProjectRepository.create(root / f"R-{uuid.uuid4().hex[:8]}", name="R", setup_type=setup, org_id=ensure_organisation())
        repo.add_classes([c["name"] for c in coco["categories"]])
        chosen = {a["image_id"] for a in bad} | {i["id"] for i in coco["images"][:3]}
        repo.images_dir.mkdir(parents=True, exist_ok=True)
        repo.add_images([(str(repo.images_dir / images[i]["file_name"]), images[i]["width"], images[i]["height"]) for i in chosen])
        for kind, files in (("instances", ["instances"]), ("instances+captions", ["instances", "captions"])):
            inbox = root / kind; inbox.mkdir()
            for f in files:
                shutil.copy(src / f"{f}_{split}.json", inbox)
            try:
                n = import_annotations(repo, inbox)
                total = sum(len(repo.annotations(i.image_id)) for i in repo.images())
                print(f"  {setup.value}, {kind}: {n} of {len(chosen)} images, {total} of {sum(a['image_id'] in chosen for a in coco['annotations'])} objects")
            except Exception as exc:
                print(f"  {setup.value}, {kind}: STOPPED by {type(exc).__name__}: {exc}")
