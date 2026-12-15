# Pixel Art Lospec Palettes

A one-node ComfyUI pack: **Pixel Art Lospec Palette** loads a palette from the [Lospec palette list](https://lospec.com/palette-list) by name (`sweetie-16`, `pico-8`) or by its address, and outputs it as a `#rrggbb` list, a swatch image and an author credit.

It is the palette companion to [Pixel Art Nodes](https://github.com/thalismind/comfyui-pixel-art-nodes): connect `hex` to **Pixel Art Palette**'s `custom_hex` (with `source` = `custom`) and the sampler draws in that palette (palette lock). The `hex` output is a plain STRING, so any node that takes a `#rrggbb` list can use it.

[![Pixel Art Lospec Palette: a treasure chest drawn in the Sweetie 16 palette, with embedded workflow](example_workflows/lospec.png)](example_workflows/lospec.png)

## Why a separate pack: network use

This node **fetches palettes from lospec.com over the internet**. That is the only reason it lives apart from Pixel Art Nodes: the main pack makes no requests of its own for palettes, and this pack holds the one network call. What it does:

- Nothing is fetched at import, at ComfyUI startup or when a workflow loads. A palette is fetched only when the node runs with a palette that is not cached.
- One HTTPS request per palette, to `https://lospec.com/palette-list/<slug>.json` only (Lospec's documented palette API), with a 10 s timeout, a 64 KiB size cap and a User-Agent naming this pack.
- The palette is cached in `ComfyUI/user/pixel_art/lospec/` and in memory. A cached palette is refreshed at most every 30 days, with a conditional request, and the cached copy is used if the refresh fails. A failed fetch is retried once, then not tried again for five minutes.
- Slugs are checked before any request (lowercase letters, digits and hyphens; addresses only under `https://lospec.com/palette-list/`).

Offline, or without this pack, paste the palette's `#rrggbb` list into Pixel Art Palette's `custom_hex` instead.

## Install

From ComfyUI Manager or the Comfy registry, search for **Pixel Art Lospec Palettes**. By hand: clone this repository into `ComfyUI/custom_nodes/`. It needs nothing beyond ComfyUI itself. The example workflow also needs [Pixel Art Nodes](https://github.com/thalismind/comfyui-pixel-art-nodes) and its model.

## Upgrading from Pixel Art Nodes 0.3.0 or earlier

This node used to ship inside Pixel Art Nodes. It keeps the same node name (`PixelArtLospecPalette`), input and outputs, so workflows saved with it load unchanged once this pack is installed. Palettes the old node cached in `ComfyUI/user/pixel_art/lospec/` are reused without a new fetch. If both this pack and an older Pixel Art Nodes are installed, ComfyUI uses one of the two copies; they behave the same.

## Node

**Pixel Art Lospec Palette** (category Pixel Art)

- Input `palette`: a Lospec slug (`sweetie-16`) or `https://lospec.com/palette-list/sweetie-16` (a `.json` or `.hex` suffix is accepted).
- Output `hex`: the colours as `#rrggbb, #rrggbb, ...`, in Lospec's order, duplicates removed.
- Output `swatch`: an IMAGE of the colours for Preview Image.
- Output `credit`: the palette's name and author as listed on Lospec, for example `PICO-8 by Lexaloffle (lospec.com)`.

## Example workflow

**Lospec palette** (`example_workflows/lospec.json`, in ComfyUI's Templates browser under this pack): a wooden treasure chest from the Solstice sprite model, seed 3, with the Sweetie 16 palette locked through Pixel Art Palette (`guide+snap`). The PNG above has the workflow embedded; `example_workflows/api/lospec.api.json` is the same graph in API format.

## Credits

Palettes on Lospec are made by their authors; the `credit` output carries the name and author Lospec lists, so please credit them when you publish work in their palettes. The example uses Sweetie 16 by GrafxKid. Thanks to [Lospec](https://lospec.com) for the palette list and its public palette API. This pack is not affiliated with Lospec and ships no palettes: each one is fetched from Lospec when you use it.

## License

Apache-2.0 (see [LICENSE](LICENSE)). Palettes fetched from Lospec are not covered by this license; their authors' terms apply.
