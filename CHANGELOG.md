# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and versions follow
[Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.1.0] - 2026-12-15

### Added

- **Pixel Art Lospec Palette**, moved out of [Pixel Art Nodes](https://github.com/thalismind/comfyui-pixel-art-nodes) (0.3.0 and earlier) into its own pack, so that pack makes no network requests for palettes. The node keeps its name (`PixelArtLospecPalette`), input (`palette`) and outputs (`hex`, `swatch`, `credit`), so workflows saved with it load unchanged, and it reuses palettes already cached in `ComfyUI/user/pixel_art/lospec/`. Fetches each palette from lospec.com only when the node runs with it, then caches it and refreshes it at most every 30 days.
- Example workflow **Lospec palette** (`lospec`): a treasure chest in the Sweetie 16 palette through Pixel Art Palette's palette lock (needs Pixel Art Nodes).
