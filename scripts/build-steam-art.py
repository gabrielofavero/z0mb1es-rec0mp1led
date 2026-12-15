"""Recompose cover.svg into Steam library SVGs and ready-to-upload PNGs.

Developer-only prerequisites: Pillow, NumPy, and local Edge or Chrome,
as used by build-installer-art.py. Does not change the original cover.
"""

from copy import deepcopy
import importlib.util
from pathlib import Path
from xml.etree import ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "assets" / "steam"
NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", NS)
ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")

# Original layer centers and bounds, in the cover's coordinate system.
BOUNDS = {
    "title": (227.26, 132.70, 179.52),
    "subtitle": (229.94, 175.60, 269.28),
    "red-creature": (227, 217, 42),
    "red-reflection": (227, 339, 70),
}

# Each placement is (layer, center x, top y, visible width). Reflection y
# specifies the ellipse center. Layers are scaled uniformly, never stretched.
LAYOUTS = {
    "boxart-grid": (600, 900, False, [
        ("title", 300, 115, 480),
        ("subtitle", 300, 225, 510),
        ("red-creature", 300, 400, 168),
        ("red-reflection", 300, 745, 210),
    ]),
    "banner": (920, 430, False, [
        ("title", 325, 135, 440),
        ("subtitle", 325, 245, 530),
        ("red-creature", 770, 130, 151.2),
        ("red-reflection", 770, 355, 150),
    ]),
    "icon": (1024, 1024, False, [
        ("red-creature", 512, 145, 604.8),
        ("red-reflection", 512, 900, 420),
    ]),
    "hero": (3840, 1240, False, [
        ("red-creature", 1920, 338, 504),
        ("red-reflection", 1920, 1000, 630),
    ]),
    "logo": (1280, 400, True, [
        ("title", 640, 65, 940),
        ("subtitle", 640, 235, 1120),
    ]),
}


def compose(source, width, height, transparent, placements):
    root = ET.Element(f"{{{NS}}}svg", {
        "width": str(width), "height": str(height),
        "viewBox": f"0 0 {width} {height}",
    })
    definitions = source.find(f"{{{NS}}}defs")
    if definitions is None:
        raise ValueError("Cover SVG is missing definitions")
    copied_definitions = deepcopy(definitions)
    root.append(copied_definitions)
    if not transparent:
        ET.SubElement(root, f"{{{NS}}}rect", {
            "id": "background", "width": str(width), "height": str(height),
            "fill": "#000000",
        })
    for layer, center_x, top_y, target_width in placements:
        original = source.find(f".//*[@id='{layer}']")
        if original is None:
            raise ValueError(f"Cover SVG is missing {layer}")
        old_x, old_y, old_width = BOUNDS[layer]
        scale = target_width / old_width
        wrapper = ET.SubElement(root, f"{{{NS}}}g", {
            "transform": f"translate({center_x - old_x * scale:g} "
                         f"{top_y - old_y * scale:g}) scale({scale:g})",
        })
        wrapper.append(deepcopy(original))
    # Drop unused paths and filters, including title paths in the text-free hero.
    while True:
        references = ET.tostring(root, encoding="unicode")
        unused = [node for node in copied_definitions
                  if f"#{node.get('id')}" not in references]
        if not unused:
            break
        for node in unused:
            copied_definitions.remove(node)
    return ET.tostring(root, encoding="unicode") + "\n"


def main():
    spec = importlib.util.spec_from_file_location(
        "installer_art", ROOT / "scripts" / "build-installer-art.py")
    renderer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(renderer)
    renderer.WORK_DIR.mkdir(exist_ok=True)
    DEST.mkdir(exist_ok=True)
    source = ET.parse(ROOT / "assets" / "cover" / "cover.svg").getroot()
    for name, (width, height, transparent, placements) in LAYOUTS.items():
        svg = compose(source, width, height, transparent, placements)
        (DEST / f"{name}.svg").write_text(svg, encoding="utf-8")
        rendered = renderer.screenshot(
            svg, width, height, f"steam-{name}", paired=False,
            transparent=transparent)
        if transparent and rendered.getpixel((0, 0))[3] != 0:
            raise RuntimeError("Logo background must be transparent")
        rendered.save(DEST / f"{name}.png")
        print(f"Rendered {name}: {width}x{height}")


if __name__ == "__main__":
    main()
