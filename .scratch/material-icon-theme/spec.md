# Material Icon Theme for Finder

Status: ready-for-agent

## Problem Statement

Plain text looks like Markdown and TSX looks like TypeScript in the default file associations. Building these document icons also requires fetching the Devicon collection separately.

## Solution

Bundle the selected SVGs from Material Icon Theme 5.41.0 with their source and license notice. Render the default document icons from that local collection.

## User Stories

1. As a Finder user, I want to distinguish plain text, Markdown, JavaScript, JSX, TypeScript and TSX at a glance.
2. As a developer, I want SQL and TOML files to have recognizable icons and both common YAML extensions to share the YAML icon.
3. As a builder, I want the checkout to include every SVG needed by the default associations.
4. As a maintainer, I want the upstream version and icon names so I can update an individual SVG.

## Implementation Decisions

Use these upstream icon names for the default file associations.

| Extension | Document icon | Extension | Document icon |
| --- | --- | --- | --- |
| js | javascript | jsx | react |
| ts | typescript | tsx | react_ts |
| txt | document | md | markdown |
| yaml | yaml | yml | yaml |
| toml | toml | sql | database |
| css | css | html | html |
| py | python | go | go |
| sh | console | docker | docker |
| swift | swift | xml | xml |
| rs | rust | json | json |

Retain the two configured UTI associations and select the upstream docker and makefile artwork for them. Replace the Devicon submodule and folder-based configuration with local SVG names. Document the new configuration and the artwork source. Render at a resolution suitable for the largest ICNS representation so small upstream SVG viewports retain sharp edges.

## Testing Decisions

Build a signed app locally with the default associations. Read its plist, check every referenced ICNS exists, verify the 20 extensions, check shared YAML artwork and distinct artwork for JS, JSX, TS and TSX. Exercise existing cache and path validation tests with the new layout.

## Out of Scope

Exact filename matching for Dockerfile or Makefile, folder icons, and changes to editor forwarding or Finder defaults.
