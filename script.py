#!/usr/bin/env python
import os
import shutil

ICONS: list[str] = [
    "arrow-branch-270",
    "battery-charge",
    "block",
    "blue-document-pdf",
    "calendar",
    "color",
    "pill--plus",
    "pill",
]

if os.path.exists("out"):
    shutil.rmtree("out")
os.mkdir("out")

os.mkdir("out/imagemagick")
for i in ICONS:
    for scale in [200, 400, 600]:
        input: str = f"in/{i}.png"
        output: str = f"out/imagemagick/{i}-{scale}.png"
        cmd: str = f"magick {input} -filter point -resize {scale}% {output}"
        os.system(cmd)

CSS: str = """
body {
    width: 100%;
}

table {
    border-collapse: collapse;
    margin: 0 auto;
}

table, th, td {
    border: 1px solid black;
}

th, td {
    padding: 16px;
    text-align: center;
}
"""

with open("index.html", "w") as f:
    f.write("<html><body><table><thead><th>Method</th>")
    for i in ICONS:
        f.write(f"<th>{i}.png</th>")
    f.write("</thead>")
    f.write("<tbody>")

    # Original
    f.write("<tr>")
    f.write("<td>Original</td>")
    for i in ICONS:
        f.write(f"<td><img src='./in/{i}.png' width='32px' height='32px' /></td>")
    f.write("</tr>")

    # ImageMagick
    for scale in [200, 400, 600]:
        f.write("<tr>")
        f.write(f"<td>ImageMagick, {scale}%</td>")
        for i in ICONS:
            f.write(f"<td><img src='./out/imagemagick/{i}-{scale}.png' width='32px' height='32px' /></td>")
        f.write("</tr>")

    f.write(f"</tbody></table></body><style>{CSS}</style></html>")
