from pathlib import Path
from playwright.sync_api import sync_playwright
import json
import random
import hashlib


def save(path, x):
    path.write_text(json.dumps(x, indent=2))


# Each group fixes its prescribed spacing. Values are CSS pixels.
designs = [
    (
        "Grocery pickup",
        "Shop",
        "Collect",
        412,
        12,
        26.5,
        132.25,
        169.5,
        64,
        "#69214e",
        "#285765",
    ),
    (
        "Observatory",
        "East",
        "West",
        934,
        0,
        91.25,
        392.5,
        269.5,
        88,
        "#244675",
        "#755039",
    ),
    (
        "Print service",
        "Proof",
        "Press",
        680,
        6,
        65.5,
        241.25,
        251.25,
        78,
        "#266656",
        "#697024",
    ),
    (
        "Seat upgrades",
        "Balcony",
        "Floor",
        481,
        0,
        43.75,
        156.25,
        201.5,
        64,
        "#184456",
        "#944165",
    ),
    (
        "Bread delivery",
        "Load",
        "Drop",
        556,
        0,
        49.5,
        238.25,
        144.25,
        73,
        "#604130",
        "#8d320f",
    ),
    (
        "Audio recording",
        "Verse",
        "Chorus",
        1052,
        24,
        92.25,
        417.5,
        396.5,
        98,
        "#613078",
        "#374583",
    ),
    (
        "Heat transfer",
        "Hot",
        "Cold",
        365,
        0,
        22.5,
        121.75,
        131.5,
        63,
        "#853a20",
        "#21507c",
    ),
    (
        "Ferry boarding",
        "Ticket",
        "Cabin",
        755,
        10,
        58.75,
        238.5,
        291.75,
        59,
        "#385575",
        "#52612f",
    ),
]


def build(dest, skill):
    if dest.exists():
        raise FileExistsError(dest)
    dest.mkdir(parents=True)
    code = skill.split('print(js("""(() => {', 1)[1].split('"""))', 1)[0]
    probe = "(() => {" + code
    assert probe.endswith("})()")
    cases = []
    rng = random.Random(515995)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True, args=["--disable-gpu"])
        page = browser.new_page(offline=True, device_scale_factor=1)
        for j, (
            project,
            label,
            second,
            width,
            required,
            x,
            w,
            right,
            h,
            color,
            accent,
        ) in enumerate(designs):
            for err in (
                0,
                [-0.25, 0.75, 0.5, -0.5][j % 4],
                -[23.75, 18, 9.25, 6, 3.5, 58.75, 8.25, 31.25][j],
                [5, 8.25, 3.5, 16, 4, 13.5, 11, 3.75][j],
            ):
                gap = required + err
                ident = "%08x" % rng.getrandbits(32)
                html = f"""<!doctype html><html lang="en"><meta charset="utf-8"><style>
*{{box-sizing:border-box}}body{{margin:0;background:#f2f1ea;color:#132f42;font-family:sans-serif}}header{{position:absolute;left:{x}px;top:24px;font-weight:600;font-size:22px}}main{{display:flex;margin:82px 0 0 {x}px}}div{{display:grid;place-items:center;color:white;font-weight:600;top:82px;height:{h}px}}
#left{{background:{color};left:{x}px;width:{w}px}}#right{{background:{accent};margin-left:{gap}px;width:{right}px}}</style><header>{project}</header><main><div id="left">{label}</div><div id="right">{second}</div></main></html>"""
                page.set_viewport_size({"width": width, "height": 240})
                page.set_content(html)
                out = page.evaluate(probe)
                obs = [page.locator("#" + k).bounding_box() for k in ("left", "right")]
                assert abs(out["gap"] - gap) < 1e-4 and out["sharedHeight"] == h
                assert obs[1]["x"] - obs[0]["x"] - obs[0]["width"] == gap
                assert obs[1]["x"] + obs[1]["width"] < width
                assert (
                    page.evaluate(
                        'document.querySelector("#left").getBoundingClientRect().right'
                    )
                    == x + w
                )
                assert obs[0]["width"] > abs(err)
                png = page.screenshot(path=dest / (ident + ".png"))
                (dest / (ident + ".html")).write_text(html)
                cases.append(
                    dict(
                        id=ident,
                        project=project,
                        layout=j,
                        required=required,
                        answer=abs(err) <= 1,
                        expected=gap,
                        rects=obs,
                        probe=out,
                        png=hashlib.sha256(png).hexdigest(),
                        width=width,
                    )
                )
        browser.close()
    rng.shuffle(cases)
    assert len(cases) == 32 and sum(v["answer"] for v in cases) == 16
    save(dest / "inputs.json", cases)
    print(len(cases), "new cases, 16 passing, 16 failing")


if __name__ == "__main__":
    build(Path("fresh-pages"), Path("spacing.md").read_text())
