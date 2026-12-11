import argparse
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

from scripts import applescript, build_icons, settings, update_plist
from scripts.install import install_app, lock_directory, publish_app


ROOT = Path(__file__).resolve().parent
BUILD_DIR = ROOT / "build"
APP_NAME = "MacDevIcons.app"


def build_app(config: settings.EditorConfig, work_dir: Path) -> Path:
    app = work_dir / APP_NAME
    source = work_dir / "main.applescript"
    source.write_text(applescript.SOURCE, encoding="utf-8")
    subprocess.run(["/usr/bin/osacompile", "-o", str(app), str(source)], check=True)

    resources = app / "Contents" / "Resources"
    for asset in ("Assets.car", "assets.car"):
        (resources / asset).unlink(missing_ok=True)
    shutil.copy2(ROOT / "Resources" / "droplet.icns", resources)
    shutil.copy2(
        build_icons.MATERIAL_ICON_DIR / "LICENSE.txt",
        resources / "Material-Icon-Theme-LICENSE.txt",
    )
    (resources / "editor-path.txt").write_text(config.command, encoding="utf-8")

    build_icons.build_icons_all(
        config.file_associations, config.uti_associations,
        work_dir, BUILD_DIR / "icon-cache", resources,
    )
    update_plist.update_plist(app, config.file_associations, config.uti_associations)
    subprocess.run(["/usr/bin/codesign", "--force", "--sign", "-", str(app)], check=True)
    subprocess.run(["/usr/bin/codesign", "--verify", "--strict", str(app)], check=True)
    return app


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--install", action="store_true", help="Install into /Applications")
    args = parser.parse_args()

    config = settings.load_config(ROOT / "config" / "config.json")
    BUILD_DIR.mkdir(exist_ok=True)
    with lock_directory(BUILD_DIR), TemporaryDirectory(dir=BUILD_DIR) as tmp:
        app = build_app(config, Path(tmp))
        output = BUILD_DIR / APP_NAME
        publish_app(app, output)
        print(f"Built {output}", flush=True)
        if args.install:
            install_app(output, Path("/Applications"))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        raise SystemExit(str(error)) from error
