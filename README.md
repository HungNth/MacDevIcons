# MacDevIcons
Developer file icons for macOS Finder, using selected artwork from Material Icon Theme.

# Motivation
On a fresh macOS install, developer file icons don’t just look bad — they don’t exist. Unless you install a heavyweight IDE, macOS happily assigns the same mystery-generic-blank-document icon to everything: JavaScript, TypeScript, JSON, Python, Go, Rust, C++, Markdown et al.

For developers who prefer lightweight editors like Zed, Neovim, Emacs, or anything that isn’t a 2-GB IDE, the result is a Finder window where every file looks identical — a digital version of guessing which identical twin is which. MacDevIcons fixes this.

It gives you clean, dev-friendly icons for your file types without requiring a giant IDE. Just run the app, open files through it, and Finder immediately becomes visually meaningful again.

## How It Works
MacDevIcons compiles a minimal AppleScript app with `osacompile` and declares selected file types and their document icons in `Info.plist`. Finder uses those icons when MacDevIcons is the default app for a file type. The app forwards opened files to the editor configured in `config/config.json`.

A Python build script regenerates icons, updates plist claims, and bundles everything so the app behaves like a lightweight, system-level file-type decorator plus launcher.

## Usage
- Set `command` in `config/config.json` to the absolute path of your editor's executable. Use a CLI that accepts multiple file paths to open Finder selections together.
- Run `./build.sh` to build and install the app.
- Make 'MacDevIcons' default app to open the file types with

## Supported File Types
The default configuration covers `.css`, `.docker`, `.go`, `.html`, `.js`, `.json`, `.jsx`, `.md`, `.py`, `.rs`, `.sh`, `.sql`, `.swift`, `.toml`, `.ts`, `.tsx`, `.txt`, `.xml`, `.yaml`, and `.yml`.

Edit `file_associations` in [config/config.json](config/config.json) to map an extension without the dot to an SVG filename without `.svg`. Use `uti_associations` for UTI identifiers. If you customized an older config, rename its two mapping keys and choose names from the [bundled SVGs](vendor/material-icon-theme/).

The `.docker` association applies to files with that extension. A file named `Dockerfile` or `Makefile` gets its icon only if macOS exposes a matching UTI.

## Acknowledgements

The bundled SVGs are from Material Icon Theme 5.41.0. [Upstream project](https://github.com/material-extensions/vscode-material-icon-theme) · [MIT license](vendor/material-icon-theme/LICENSE.txt)
