import hashlib
import re
import shutil
import subprocess
from importlib.metadata import version
from io import BytesIO
from pathlib import Path

from PIL import Image, __version__ as pillow_version
from PIL.Image import Resampling
from resvg_py import svg_to_bytes


MATERIAL_ICON_DIR = (
    Path(__file__).resolve().parents[1] / "vendor" / "material-icon-theme"
)

ICON_SIZES = {
    16: ("icon_16x16.png",),
    32: ("icon_16x16@2x.png", "icon_32x32.png"),
    64: ("icon_32x32@2x.png",),
    128: ("icon_128x128.png",),
    256: ("icon_128x128@2x.png", "icon_256x256.png"),
    512: ("icon_256x256@2x.png", "icon_512x512.png"),
    1024: ("icon_512x512@2x.png",),
}
CACHE_VERSION = 2


def pick_svg_icon(name: str) -> Path:
    if not isinstance(name, str) or not re.fullmatch(r"[a-zA-Z0-9_-]+", name):
        raise ValueError(f"Expected an SVG name without its extension, got {name!r}")

    icon_root = MATERIAL_ICON_DIR.resolve()
    svg = (icon_root / f"{name}.svg").resolve()
    if not svg.is_relative_to(icon_root):
        raise ValueError(f"SVG is outside the icon directory: {name}")
    if not svg.is_file():
        raise FileNotFoundError(f"Missing document icon: {svg}")
    return svg


def create_icns(svg_bytes: bytes, iconset: Path, output: Path):
    iconset.mkdir()
    largest = max(ICON_SIZES)
    png_bytes = svg_to_bytes(svg_bytes.decode("utf-8"), width=largest, height=largest)
    with Image.open(BytesIO(png_bytes)) as base_image:
        for size, (filename, *aliases) in ICON_SIZES.items():
            png = iconset / filename
            with base_image.resize((size, size), Resampling.LANCZOS) as resized:
                resized.save(png)
            for alias in aliases:
                shutil.copyfile(png, iconset / alias)

    subprocess.run(
        ["/usr/bin/iconutil", "-c", "icns", str(iconset), "-o", str(output)],
        check=True,
    )


def build_icons_all(mapping_ext, mapping_uti, work_dir: Path, cache_dir: Path, resources: Path):
    names = [*mapping_ext.values(), *mapping_uti.values()]
    if not names:
        raise ValueError("Configure at least one document icon.")
    if any(not isinstance(name, str) for name in names):
        raise ValueError("Document icons must be SVG names.")

    if cache_dir.is_symlink():
        raise ValueError(f"Expected a local icon cache directory at {cache_dir}")
    cache_dir.mkdir(exist_ok=True)
    cache_prefix = f"{CACHE_VERSION}:{pillow_version}:{version('resvg-py')}:".encode()
    for name in dict.fromkeys(names):
        svg_bytes = pick_svg_icon(name).read_bytes()
        key = hashlib.sha256(cache_prefix + svg_bytes).hexdigest()
        cached_icon = cache_dir / f"{key}.icns"
        if cached_icon.is_symlink() or not cached_icon.is_file():
            print(f"Building icon for {name}")
            icns = work_dir / f"{name}.icns"
            create_icns(svg_bytes, work_dir / f"{name}.iconset", icns)
            icns.replace(cached_icon)
        shutil.copyfile(cached_icon, resources / f"{name}.icns")
