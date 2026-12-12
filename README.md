# MacDevIcons

Lightweight developer file icons for macOS Finder powered by Material Icon Theme artwork, opening files directly in your preferred editor.

> [!NOTE]
> This project is referenced and adapted from [`solidcode79/MacDevIcons`](https://github.com/solidcode79/MacDevIcons). All file icons have been replaced from the original **Devicon** set with **Material Icon Theme** icons for cleaner, sharper, and more recognizable visuals in Finder.

## Why MacDevIcons?

On a fresh macOS install, developer files share the same generic blank-document icon unless you install a heavyweight IDE. Every JavaScript, TypeScript, Python, Go, Rust, or YAML file looks identical in Finder.

For developers using lightweight editors such as Zed, Neovim, or Emacs, MacDevIcons assigns distinct, readable document icons to your code files and forwards opened files to your configured editor without requiring a multi-GB IDE.

## Prerequisites

- **macOS** (uses built-in `osacompile`, `iconutil`, `codesign`, and `lsregister`)
- **Python 3** with `venv` and `pip` (`build.sh` automatically installs `Pillow` and `resvg-py` from [`requirements.txt`](requirements.txt) into `.venv`)

## Quick Start

1. **Configure your editor** in [`config/config.json`](config/config.json) by setting `command` to the absolute path of your editor's executable (default: `/usr/local/bin/zed`).

   > [!TIP]
   > `command` must point directly to an executable binary without CLI flags or arguments. Using a CLI executable that accepts multiple file paths lets Finder open multi-file selections together.

2. **Build and install** the app into `/Applications`:

   ```bash
   ./build.sh
   ```

   This creates `.venv`, installs dependencies, builds `build/MacDevIcons.app`, installs it into `/Applications`, re-registers Launch Services, and restarts Finder. To build the bundle without installing:

   ```bash
   .venv/bin/python start.py
   ```

3. **Set MacDevIcons as the default app** in Finder: right-click a file of each desired type, choose **Get Info** → **Open with**, select **MacDevIcons**, and click **Change All...**.

## Configuration & Supported File Types

Mappings live in [`config/config.json`](config/config.json):

- `file_associations`: maps a file extension (without the leading dot) to a bundled SVG filename (without `.svg`) in [`vendor/material-icon-theme/`](vendor/material-icon-theme/).
- `uti_associations`: maps a macOS Uniform Type Identifier (UTI) to a bundled SVG filename.

| Extension / UTI                    | Icon Name    |
| ---------------------------------- | ------------ |
| `.css`                             | `css`        |
| `.docker`                          | `docker`     |
| `.go`                              | `go`         |
| `.html`                            | `html`       |
| `.js`                              | `javascript` |
| `.json`                            | `json`       |
| `.jsx`                             | `react`      |
| `.md`                              | `markdown`   |
| `.py`                              | `python`     |
| `.rs`                              | `rust`       |
| `.sh`                              | `console`    |
| `.sql`                             | `database`   |
| `.swift`                           | `swift`      |
| `.toml`                            | `toml`       |
| `.ts`                              | `typescript` |
| `.tsx`                             | `react_ts`   |
| `.txt`                             | `document`   |
| `.xml`                             | `xml`        |
| `.yaml`, `.yml`                    | `yaml`       |
| `com.macdevicons.dockerfile` (UTI) | `docker`     |
| `com.macdevicons.makefile` (UTI)   | `makefile`   |

> [!NOTE]
> The `.docker` mapping applies to files with that extension. Extensionless files such as `Dockerfile` or `Makefile` only display their icon if macOS exposes a matching UTI.
>
> If migrating an older configuration from upstream Devicon setups, rename the mapping keys to `file_associations` and `uti_associations` and choose icon names from [`vendor/material-icon-theme/`](vendor/material-icon-theme/).

## How It Works

[`start.py`](start.py) orchestrates the build and installation pipeline:

- Compiles a minimal AppleScript launcher ([`scripts/applescript.py`](scripts/applescript.py)) with `osacompile` that forwards opened file paths to the configured editor.
- Rasterizes bundled Material Icon Theme SVGs with `resvg-py` and `Pillow`, packs them via `iconutil` into `.icns` files, and caches results by content hash in `build/icon-cache/` ([`scripts/build_icons.py`](scripts/build_icons.py)).
- Declares `CFBundleDocumentTypes` in `Info.plist` ([`scripts/update_plist.py`](scripts/update_plist.py)), ad-hoc signs the bundle with `codesign`, and when `--install` is passed, atomically installs into `/Applications` with rollback on Launch Services registration failure ([`scripts/install.py`](scripts/install.py)).

## Development

Run the unit test suite:

```bash
.venv/bin/python -m unittest discover -s tests
```

## Acknowledgements

- **[`solidcode79/MacDevIcons`](https://github.com/solidcode79/MacDevIcons)** — original reference repository that this project is based on; this version replaces the original Devicon set with Material Icon Theme icons for improved visual clarity.
- **[Material Icon Theme](https://github.com/material-extensions/vscode-material-icon-theme) 5.41.0** ([MIT license](vendor/material-icon-theme/LICENSE.txt)) — source of the bundled SVG document icons.
