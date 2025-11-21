#!/usr/bin/env python
import os
import shutil
from dataclasses import dataclass
from PIL import Image
from scalenx.scalenx import scale2x, scale3x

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

def image_to_3d_list(img: Image.Image) -> list[list[list[int]]]:
    """Convert PIL Image to 3D nested list [row][col][channel]"""
    img = img.convert('RGB')  # Ensure RGB mode
    width, height = img.size
    pixels = list(img.getdata())
    # Reshape into [row][col][channel]
    image3d = []
    for y in range(height):
        row = []
        for x in range(width):
            pixel = pixels[y * width + x]
            row.append(list(pixel))
        image3d.append(row)
    return image3d

def list_3d_to_image(image3d: list[list[list[int]]]) -> Image.Image:
    """Convert 3D nested list [row][col][channel] to PIL Image"""
    height = len(image3d)
    width = len(image3d[0])
    # Flatten the 3D list to 1D list of tuples
    pixels = []
    for row in image3d:
        for pixel in row:
            pixels.append(tuple(pixel))
    img = Image.new('RGB', (width, height))
    img.putdata(pixels)
    return img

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
    for scale in [400, 800, 1600]:  # Overshoot more aggressively
        title: str = f"ImageMagick {scale}%, downscaled"
        files: list[str] = []
        for i in ICONS:
            input: str = f"in/{i}.png"
            tmp: str = f"out/imagemagick_scaled/{i}-{scale}_tmp.png"
            output: str = f"out/imagemagick_scaled/{i}-{scale}.png"
            system(f"magick {input} -filter point -resize {scale}% {tmp}")
            system(f"magick {tmp} -filter Lanczos -resize 32x32 {output}")
            os.remove(tmp)
            files.append(output)
        rows.append(Row(title=title, files=files))
    return rows

def imagemagick_filters() -> list[Row]:
    """Test various ImageMagick filters for pixel art upscaling"""
    rows: list[Row] = []
    ensure_dir("out/imagemagick_filters")
    for filter_name in ["Box", "Mitchell", "Hermite"]:
        for scale in [200, 400]:
            title: str = f"ImageMagick {filter_name}, {scale}%"
            files: list[str] = []
            for i in ICONS:
                input: str = f"in/{i}.png"
                output: str = f"out/imagemagick_filters/{i}-{filter_name}-{scale}.png"
                cmd: str = f"magick {input} -filter {filter_name} -resize {scale}% {output}"
                files.append(output)
                system(cmd)
            rows.append(Row(title=title, files=files))
    return rows

def scalenx() -> list[Row]:
    """Test ScaleNx (Scale2x/3x) algorithm for pixel art upscaling"""
    rows: list[Row] = []
    ensure_dir("out/scalenx")
    scale_functions = {2: scale2x, 3: scale3x}
    for scale, scale_func in scale_functions.items():
        title: str = f"Scale{scale}x"
        files: list[str] = []
        for i in ICONS:
            input_path: str = f"in/{i}.png"
            output_path: str = f"out/scalenx/{i}-{scale}x.png"
            img = Image.open(input_path)
            # Convert to 3D list format, scale, convert back
            image3d = image_to_3d_list(img)
            scaled3d = scale_func(image3d)
            scaled_img = list_3d_to_image(scaled3d)
            scaled_img.save(output_path)
            files.append(output_path)
        rows.append(Row(title=title, files=files))
    return rows

def hqx() -> list[Row]:
    """Test hqx algorithm for pixel art upscaling"""
    rows: list[Row] = []
    ensure_dir("out/hqx")
    for scale in [2, 3, 4]:
        title: str = f"hqx {scale}x"
        files: list[str] = []
        for i in ICONS:
            input: str = f"in/{i}.png"
            output: str = f"out/hqx/{i}-{scale}x.png"
            cmd: str = f"hqx -s {scale} {input} {output}"
            files.append(output)
            system(cmd)
        rows.append(Row(title=title, files=files))
    return rows

def xbrz() -> list[Row]:
    """Test xBRZ algorithm for pixel art upscaling"""
    rows: list[Row] = []
    ensure_dir("out/xbrz")
    for scale in [2, 3, 4, 5]:
        title: str = f"xBRZ {scale}x"
        files: list[str] = []
        for i in ICONS:
            input: str = f"in/{i}.png"
            output: str = f"out/xbrz/{i}-{scale}x.png"
            cmd: str = f"xbrzscale {scale} {input} {output}"
            files.append(output)
            system(cmd)
        rows.append(Row(title=title, files=files))
    return rows

def waifu2x(noise_level: int = 0) -> list[Row]:
    """Try waifu2x if available"""
    rows: list[Row] = []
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

def realesrgan() -> list[Row]:
    """Test Real-ESRGAN for AI-based upscaling"""
    rows: list[Row] = []
    ensure_dir("out/realesrgan")
    for scale in [2, 4]:
        title: str = f"Real-ESRGAN {scale}x"
        files: list[str] = []
        for i in ICONS:
            input: str = f"in/{i}.png"
            output: str = f"out/realesrgan/{i}-{scale}x.png"
            cmd: str = f"realesrgan-ncnn-vulkan -i {input} -o {output} -s {scale}"
            files.append(output)
            system(cmd)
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
            f.write(f"<td><img src='./in/{i}.png' width='16px' height='16px' /></td>")
        f.write("</tr>")

        for row in rows:
            f.write("<tr>")
            f.write(f"<td>{row.title}</td>")
            for file in row.files:
                f.write(f"<td><img src='./{file}' width='24px' height='24px' /></td>")
            f.write("</tr>")

        f.write(f"</tbody></table></body><style>{css}</style></html>")

def main():
    if os.path.exists("out"):
        shutil.rmtree("out")
    os.mkdir("out")
    rows: list[Row] = []
    rows.extend(imagemagick())
    rows.extend(imagemagick_downscaled())
    rows.extend(imagemagick_filters())
    rows.extend(scalenx())
    rows.extend(hqx())
    rows.extend(xbrz())
    rows.extend(waifu2x())
    rows.extend(waifu2x_smoothed())
    rows.extend(realesrgan())
    generate_html(rows)

if __name__ == "__main__":
    main()
