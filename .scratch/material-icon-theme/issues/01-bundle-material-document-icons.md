# 01. Bundle Material document icons for Finder

Parent: [Material Icon Theme for Finder](../spec.md)

Status: ready-for-agent

Blocked by: None

Deliver a buildable app with the selected Material artwork and the file associations in the parent spec.

- [x] Build using the bundled SVGs, with upstream version and license included. Remove the obsolete artwork dependency and update setup and customization instructions.
- [x] Verify each of the 20 extensions and both existing UTI associations in the built app. Check that each plist icon reference resolves and inspect the rendered representations.
- [x] Keep cache reuse, invalidation and path validation covered by the build tests.

Demo: run the build without installation and inspect its Resources directory and document type declarations.
