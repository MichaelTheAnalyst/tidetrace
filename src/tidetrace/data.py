import datetime
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

import requests
from docx import Document
from docx.text.paragraph import Paragraph
from openpyxl import load_workbook

raw = Path("data/raw")
out = Path("outputs/audit")
api = "https://zenodo.org/api/records/20270506"
book = "Experimental_Data.xlsx"
names = {
    book: "490c7332472132307e874342038a4e22",
    "READ_ME.txt": "35beca1fd368601f92127f2bd6dbac03",
    "CS_SS_0p1_M_LVK_R.docx": "ccce2943cd7256d79c92a7b74800b4bf",
    "CS_SS_0p1_M_NPE_R.docx": "36af397ab6afa71b4982ec0f084583ce",
}
retry = "Run python -m tidetrace fetch or place the four files from https://zenodo.org/records/20270506 in data/raw and run python -m tidetrace audit"


def get(url):
    if not url.startswith("https://zenodo.org/"):
        raise ValueError(url)
    r = requests.get(url, timeout=45)
    r.raise_for_status()
    if "html" in r.headers.get("Content-Type", "") or r.content.lstrip().startswith(
        b"<"
    ):
        raise ValueError("HTML rejected")
    return r.content


def checked(name, data):
    if hashlib.md5(data).hexdigest() != names[name]:
        raise ValueError(f"Checksum mismatch {name}")
    return hashlib.sha256(data).hexdigest()


def fetch():
    raw.mkdir(exist_ok=True, parents=True)
    meta = raw / "metadata.json"
    links = {}
    try:
        content = meta.read_bytes() if meta.exists() else get(api)
        for f in json.loads(content)["files"]:
            if f["key"] in names and f["checksum"] == "md5:" + names[f["key"]]:
                links[f["key"]] = f["links"].get("content", f["links"]["self"])
        meta.write_bytes(content)
    except (OSError, ValueError, KeyError, TypeError) as e:
        print("Using published record links", e)
    for name in names:
        path = raw / name
        if path.exists():
            checked(name, path.read_bytes())
            continue
        for url in dict.fromkeys(
            [
                links.get(name, api + "/files/" + name + "/content"),
                "https://zenodo.org/records/20270506/files/" + name + "?download=1",
            ]
        ):
            try:
                data = get(url)
                checked(name, data)
                path.write_bytes(data)
                print(name, url)
                break
            except (OSError, ValueError, KeyError, TypeError) as e:
                print(e)
    audit()


def audit():
    out.mkdir(exist_ok=True, parents=True)
    m = {
        "creator": "Ryan Katona",
        "doi": "10.5281/zenodo.20270506",
        "paper": "10.1016/j.corsci.2026.113938",
        "version": "v1",
        "licence": "CC BY 4.0",
        "api": api,
        "transform": "Original bytes retained. Sheet grid and DOCX blocks exported as text, embedded media copied locally.",
        "files": {},
    }
    for name, md5 in names.items():
        path = raw / name
        item = m["files"][name] = {
            "md5": md5,
            "url": "https://zenodo.org/records/20270506/files/" + name,
        }
        if not path.exists():
            continue
        item.update(
            sha256=checked(name, path.read_bytes()),
            local_file_date_utc=datetime.datetime.fromtimestamp(
                path.stat().st_mtime, datetime.UTC
            ).isoformat(),
        )
        if name == book:
            wb = load_workbook(path)
            cached = load_workbook(path, data_only=True)
            lines = []
            for sheet in wb:
                lines.append(
                    f"{sheet.title} {sheet.max_row} x {sheet.max_column} merged {sheet.merged_cells}"
                )
                for row in sheet.rows:
                    lines.append(
                        " | ".join(
                            f"{c.coordinate}={c.value!r}"
                            + (
                                f" cached {cached[sheet.title][c.coordinate].value!r}"
                                if c.data_type == "f"
                                else ""
                            )
                            for c in row
                        )
                    )
            (out / "grid.txt").write_text("\n".join(lines), encoding="utf8")
        elif name.endswith("docx"):
            lines = []
            for block in Document(path).iter_inner_content():
                if isinstance(block, Paragraph):
                    lines.append(block.style.name + " " + block.text)
                else:
                    lines.extend(
                        " | ".join(c.text for c in row.cells) for row in block.rows
                    )
            (out / (name + ".txt")).write_text("\n".join(lines), encoding="utf8")
            with ZipFile(path) as z:
                for p in z.namelist():
                    if p.startswith("word/media/"):
                        (out / (name + Path(p).name)).write_bytes(z.read(p))
    Path("data/manifest.json").write_text(json.dumps(m, indent=2))
    if any("sha256" not in item for item in m["files"].values()):
        raise SystemExit(retry)
    print("Verified four files. See outputs/audit")
