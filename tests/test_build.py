import json
from pathlib import Path
import plistlib
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from PIL import Image

from scripts import build_icons, install, settings, update_plist


class BuildTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_editor_is_an_executable_path(self):
        config = self.root / "config.json"
        editor = self.root / "My Editor"
        editor.touch(mode=0o700)
        config.write_text(json.dumps({"command": str(editor)}))
        self.assertEqual(settings.load_config(config).command, str(editor))

        config.write_text(json.dumps({"command": "/usr/bin/true --flag"}))
        with self.assertRaises(ValueError):
            settings.load_config(config)

    @unittest.skipUnless(Path("/usr/bin/iconutil").is_file(), "requires macOS iconutil")
    def test_small_svg_has_sharp_edges_in_largest_document_icon(self):
        svg = b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16"><path d="M8 0h8v16H8z"/></svg>'
        output = self.root / "document.icns"
        build_icons.create_icns(svg, self.root / "document.iconset", output)

        with Image.open(output) as icon:
            self.assertEqual(icon.size, (1024, 1024))
            self.assertEqual(icon.getpixel((500, 512))[3], 0)
            self.assertEqual(icon.getpixel((524, 512))[3], 255)

    def test_config_rejects_associations_that_are_not_objects(self):
        config = self.root / "config.json"
        for key in ("file_associations", "uti_associations"):
            with self.subTest(key=key):
                config.write_text(json.dumps({"command": "/usr/bin/true", key: []}))
                with self.assertRaisesRegex(ValueError, key):
                    settings.load_config(config)

    def test_reuse_icons_across_associations_and_builds(self):
        icon_root = self.root / "icons"
        icon_root.mkdir()
        svg = icon_root / "yaml.svg"
        svg.write_text("first SVG")
        resources = self.root / "Resources"
        resources.mkdir()
        cache = self.root / "cache"

        def render(svg_bytes, _iconset, output):
            output.write_bytes(svg_bytes)

        with (
            patch.object(build_icons, "MATERIAL_ICON_DIR", icon_root),
            patch.object(build_icons, "create_icns", side_effect=render) as create_icns,
        ):
            args = ({"yaml": "yaml", "yml": "yaml"}, {"public.yaml": "yaml"})
            for _ in range(2):
                build_icons.build_icons_all(*args, self.root, cache, resources)
            self.assertEqual(create_icns.call_count, 1)

            svg.write_text("updated SVG")
            build_icons.build_icons_all(*args, self.root, cache, resources)
            self.assertEqual(create_icns.call_count, 2)
            self.assertEqual((resources / "yaml.icns").read_bytes(), b"updated SVG")

    def test_rejects_icon_paths_outside_material_icon_directory(self):
        icon_root = self.root / "icons"
        icon_root.mkdir()
        external_svg = self.root / "external.svg"
        external_svg.touch()
        (icon_root / "markdown.svg").symlink_to(external_svg)

        with patch.object(build_icons, "MATERIAL_ICON_DIR", icon_root):
            for name in ("../markdown", str(icon_root / "markdown"), "markdown"):
                with self.subTest(name=name), self.assertRaises(ValueError):
                    build_icons.pick_svg_icon(name)

    def test_generated_plist_identifies_app_for_launch_services(self):
        app = self.root / "MacDevIcons.app"
        info = app / "Contents" / "Info.plist"
        info.parent.mkdir(parents=True)
        info.write_bytes(plistlib.dumps({}))

        update_plist.update_plist(app, {"js": "javascript"}, {})

        plist = plistlib.loads(info.read_bytes())
        self.assertEqual(plist["CFBundleIdentifier"], "io.github.solidcode79.macdevicons")

    def test_failed_registration_restores_installed_bundle(self):
        directory = self.root / "Applications"
        directory.mkdir()
        app = self.root / "MacDevIcons.app"
        app.mkdir()
        (app / "new").touch()
        target = directory / app.name
        target.mkdir()
        (target / "old").touch()

        error = subprocess.CalledProcessError(1, install.LSREGISTER)
        with patch.object(install.subprocess, "run", side_effect=[None, error]):
            with self.assertRaises(subprocess.CalledProcessError):
                install.install_app(app, directory)

        self.assertEqual([path.name for path in target.iterdir()], ["old"])
        self.assertEqual(list(directory.iterdir()), [target])
