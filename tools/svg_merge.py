#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Merge same-canvas SVG artwork into native Inkscape layers (bottom first)."""
import argparse
import copy
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

SVG = "http://www.w3.org/2000/svg"
INK = "http://www.inkscape.org/namespaces/inkscape"
SOD = "http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd"
ET.register_namespace("", SVG)
ET.register_namespace("inkscape", INK)
ET.register_namespace("sodipodi", SOD)
ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")


def tag(ns, name):
    return "{%s}%s" % (ns, name)


def canvas(root):
    return tuple(root.get(k) for k in ("width", "height", "viewBox"))


def merge(entries, output):
    master = None
    for i, (name, path, hidden) in enumerate(entries):
        root = ET.parse(path).getroot()
        if root.tag != tag(SVG, "svg"):
            raise ValueError(f"{path}: not an SVG document")
        if master is None:
            attrs = dict(zip(("width", "height", "viewBox"), canvas(root)))
            master = ET.Element(tag(SVG, "svg"),
                                {k: v for k, v in attrs.items() if v is not None})
        elif canvas(root) != canvas(master):
            raise ValueError(f"{path}: canvas differs from first SVG "
                             "(width, height or viewBox)")
        prefix = f"layer{i+1}_"
        ids = {e.get("id"): prefix + e.get("id") for e in root.iter() if e.get("id")}
        for e in root.iter():
            for k, v in list(e.attrib.items()):
                if k == "id":
                    v = ids[v]
                elif k.rsplit("}", 1)[-1] == "href" and v.startswith("#"):
                    v = "#" + ids.get(v[1:], v[1:])
                else:
                    v = re.sub(r"url\(\s*(['\"]?)#([^\s)'\"]+)\1\s*\)",
                               lambda m: "url(#" + ids.get(m[2], m[2]) + ")", v)
                e.set(k, v)
            if e.tag == tag(SVG, "style"):
                raise ValueError(f"{path}: embedded CSS not supported; "
                                 "convert styles to inline attributes first")
        layer = ET.SubElement(master, tag(SVG, "g"),
                              {"id": f"layer{i+1}", tag(INK, "groupmode"): "layer",
                               tag(INK, "label"): name})
        attrs = {k: v for k, v in root.attrib.items() if k in
                 ("style", "fill", "stroke", "stroke-width", "opacity", "color",
                  "font-family", "font-size", "transform", "fill-opacity",
                  "stroke-opacity", "stroke-linecap", "stroke-linejoin", "fill-rule")}
        group = ET.SubElement(layer, tag(SVG, "g"), attrs) if attrs else layer
        if hidden:
            layer.set("style", "display:none")
        for child in root:
            if child.tag in (tag(SOD, "namedview"), tag(SVG, "metadata"),
                             tag(SVG, "title"), tag(SVG, "desc")):
                continue
            group.append(copy.deepcopy(child))
        print(f"{i+1}: {name} <- {path}" + (" (hidden)" if hidden else ""))
    if master is None:
        raise ValueError("No layers specified")
    ET.ElementTree(master).write(output, encoding="utf-8", xml_declaration=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("sources", nargs="+",
                   help="One multi-file JSON project or SVG filenames in bottom-to-top order")
    p.add_argument("-o", "--output", default="master.svg")
    p.add_argument("--show-all", action="store_true",
                   help="Do not hide layers initially invisible in JSON")
    p.add_argument("--force", action="store_true", help="Overwrite existing output")
    a = p.parse_args()
    output = Path(a.output)
    if output.exists() and not a.force:
        p.error(f"{output} exists; use --force to overwrite")
    try:
        if len(a.sources) == 1 and Path(a.sources[0]).suffix.lower() == ".json":
            project = Path(a.sources[0])
            data = json.loads(project.read_text())
            entries = []
            for layer in data["layers"]:
                if "svg" not in layer:
                    raise ValueError("Merge requires individual SVG paths, not an existing master.")
                path = project.parent / layer["svg"]
                keys = sorted(layer.get("keys", []), key=lambda k: k["frame"])
                hidden = not a.show_all and bool(keys) and keys[0].get("opacity", 1) == 0
                entries.append((layer.get("name", path.stem), path, hidden))
        else:
            entries = [(Path(s).stem, Path(s), False) for s in a.sources]
        if any(path.resolve() == output.resolve() for _, path, _ in entries):
            raise ValueError("Output must not be an input SVG")
        merge(entries, output)
        print(f"Written {output}")
    except (OSError, ValueError, KeyError, ET.ParseError) as exc:
        p.exit(1, f"Error: {exc}\n")


if __name__ == "__main__":
    main()
