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

def ensure_dir(path: str) -> None:
    os.makedirs(path, exist_ok=True)

def imagemagick() -> list[Row]:
    rows: list[Row] = []
    ensure_dir("out/imagemagick_normal")
    for scale in [200, 400, 600]:
        title: str = f"ImageMagick point, {scale}%"
        files: list[str] = []
        for i in ICONS:
            input: str = f"in/{i}.png"
            output: str = f"out/imagemagick_normal/{i}-{scale}.png"
            cmd: str = f"magick {input} -filter point -resize {scale}% {output}"
            files.append(output)
            system(cmd)
        rows.append(Row(title=title, files=files))
    return rows

def imagemagick_downscaled() -> list[Row]:
    rows: list[Row] = []
    ensure_dir("out/imagemagick_scaled")
    for scale in [400, 800]:  # Overshoot more aggressively
        downscale = 50 if scale == 400 else 25  # 400->200, 800->200
        title: str = f"ImageMagick {scale}% → {downscale}%"
        files: list[str] = []
        for i in ICONS:
            input: str = f"in/{i}.png"
            tmp: str = f"out/imagemagick_scaled/{i}-{scale}_tmp.png"
            system(f"magick {input} -filter point -resize {scale}% {tmp}")
            output: str = f"out/imagemagick_scaled/{i}-{scale}.png"
            system(f"magick {tmp} -filter Lanczos -resize {downscale}% {output}")
            os.remove(tmp)
            files.append(output)
        rows.append(Row(title=title, files=files))
    return rows

def imagemagick_xbr() -> list[Row]:
    """Use ImageMagick's -magnify which implements Scale2x algorithm"""
    rows: list[Row] = []
    ensure_dir("out/xbr")
    for passes in [1, 2]:  # 1 pass = 2x, 2 passes = 4x
        scale = 2 ** passes
        title: str = f"Scale2x ({scale}x)"
        files: list[str] = []
        for i in ICONS:
            input: str = f"in/{i}.png"
            output: str = f"out/xbr/{i}-{scale}x.png"
            magnify_cmd = " -magnify" * passes
            system(f"magick {input}{magnify_cmd} {output}")
            files.append(output)
        rows.append(Row(title=title, files=files))
    return rows

def waifu2x(noise_level: int = 0) -> list[Row]:
    """Try waifu2x if available"""
    rows: list[Row] = []
    # Check if waifu2x is available
    if os.system("which waifu2x-converter-cpp > /dev/null 2>&1") != 0:
        print("waifu2x-converter-cpp not found, skipping...")
        return rows

    ensure_dir("out/waifu2x")
    for scale in [2, 4]:
        title: str = f"waifu2x {scale}x (noise={noise_level})"
        files: list[str] = []
        for i in ICONS:
            input: str = f"in/{i}.png"
            output: str = f"out/waifu2x/{i}-{scale}x.png"
            cmd: str = f"waifu2x-converter-cpp -i {input} -o {output} --scale-ratio {scale} --noise-level {noise_level} -m noise-scale"
            files.append(output)
            system(cmd)
        rows.append(Row(title=title, files=files))
    return rows

def waifu2x_smoothed() -> list[Row]:
    """waifu2x with post-processing smoothing"""
    rows: list[Row] = []
    if os.system("which waifu2x-converter-cpp > /dev/null 2>&1") != 0:
        return rows

    ensure_dir("out/waifu2x_smooth")
    title: str = f"waifu2x 4x → smooth"
    files: list[str] = []
    for i in ICONS:
        input: str = f"in/{i}.png"
        tmp: str = f"out/waifu2x_smooth/{i}-tmp.png"
        output: str = f"out/waifu2x_smooth/{i}-smooth.png"
        # First upscale with waifu2x
        system(f"waifu2x-converter-cpp -i {input} -o {tmp} --scale-ratio 4 --noise-level 0 -m noise-scale")
        # Then slight downscale with Lanczos to smooth artifacts
        system(f"magick {tmp} -filter Lanczos -resize 90% {output}")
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
        padding: 8px;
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
    rows.extend(imagemagick_xbr())
    rows.extend(waifu2x())
    rows.extend(waifu2x_smoothed())
    generate_html(rows)

if __name__ == "__main__":
    main()
