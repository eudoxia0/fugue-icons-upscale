#!/usr/bin/env python
import os
import shutil
from dataclasses import dataclass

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

@dataclass(frozen=True)
class Row:
    title: str
    files: list[str]

def system(cmd: str) -> None:
    assert os.system(cmd) == 0

def imagemagick() -> list[Row]:
    rows: list[Row] = []
    os.mkdir("out/imagemagick_normal")
    for scale in [200, 400, 600]:
        title: str = f"ImageMagick, {scale}%"
        files: list[str] = []
        for i in ICONS:
            input: str = f"in/{i}.png"
            output: str = f"out/imagemagick_normal/{i}-{scale}.png"
            cmd: str = f"magick {input} -filter point -resize {scale}% {output}"
            files.append(output)
            system(cmd)
        rows.append(Row(title=title, files=files))
    return rows

def imagemagick_downscaled():
    rows: list[Row] = []
    os.mkdir("out/imagemagick_scaled")
    for scale in [200, 400, 600]:
        title: str = f"ImageMagick, {scale}%, scale down"
        files: list[str] = []
        for i in ICONS:
            input: str = f"in/{i}.png"
            tmp: str = f"out/imagemagick_scaled/{i}-{scale}_tmp.png"
            system(f"magick {input} -filter point -resize {scale}% {tmp}")
            output: str = f"out/imagemagick_scaled/{i}-{scale}.png"
            system(f"magick {tmp} -filter Lanczos -resize 50% {output}")
            os.remove(tmp)
            files.append(output)
        rows.append(Row(title=title, files=files))
    return rows

def generate_html(rows: list[Row]):
    css: str = """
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

        for row in rows:
            f.write("<tr>")
            f.write(f"<td>{row.title}</td>")
            for file in row.files:
                f.write(f"<td><img src='./{file}' width='32px' height='32px' /></td>")
            f.write("</tr>")

        f.write(f"</tbody></table></body><style>{css}</style></html>")

def main():
    if os.path.exists("out"):
        shutil.rmtree("out")
    os.mkdir("out")
    rows: list[Row] = []
    rows.extend(imagemagick())
    rows.extend(imagemagick_downscaled())
    generate_html(rows)

if __name__ == "__main__":
    main()
