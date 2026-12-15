"""Pixel Art Lospec Palette: a Lospec palette by name, as a hex list, a swatch and an author credit.

The node keeps the class name (PixelArtLospecPalette), inputs and outputs it had in Pixel Art Nodes 0.3.0, so saved
workflows load unchanged. Its outputs are ComfyUI's own STRING and IMAGE types: `hex` plugs into Pixel Art Palette's
custom_hex (source=custom), or any node that takes a "#rrggbb, ..." list. The two helpers below are copies of
Pixel Art Nodes' palette.to_hex and palette.swatch, so this pack does not import that pack.
"""

import torch

from . import lospec


def to_hex(colors):
    return ", ".join("#%02x%02x%02x" % c for c in colors)


def swatch(colors, block=24, per_row=16, gap=2):
    """A ComfyUI IMAGE [1, H, W, 3] (float 0-1) of square colour blocks in palette order, `per_row` to a row, on a
    dark grey ground with `gap` pixels between blocks: plugs into Preview Image or Save Image."""
    n = len(colors)
    cols = min(n, per_row)
    rows = (n + per_row - 1) // per_row
    img = torch.full((gap + rows * (block + gap), gap + cols * (block + gap), 3), 0.2)
    for i, c in enumerate(colors):
        y, x = gap + (i // per_row) * (block + gap), gap + (i % per_row) * (block + gap)
        img[y : y + block, x : x + block] = torch.tensor(c, dtype=torch.float32) / 255
    return img[None]


def rgb(hex_colors):
    """["1d2b53", ...] (validated six-digit hex) -> ((r, g, b), ...), first occurrence kept."""
    return tuple(dict.fromkeys(tuple(int(h[i : i + 2], 16) for i in (0, 2, 4)) for h in hex_colors))


class LospecPalette:
    CATEGORY = "Pixel Art"
    FUNCTION = "load"
    RETURN_TYPES = ("STRING", "IMAGE", "STRING")
    RETURN_NAMES = ("hex", "swatch", "credit")
    DESCRIPTION = (
        "A palette from the Lospec palette list (lospec.com/palette-list), by its author on Lospec. Give the slug "
        "(pico-8) or the palette's address; connect hex to Pixel Art Palette's custom_hex (source=custom). Fetched "
        "once when the node first runs with that palette, then cached on disk and refreshed at most every 30 days."
    )

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "palette": ("STRING", {"default": "pico-8",
                                       "tooltip": "Lospec slug or https://lospec.com/palette-list/<slug>"}),
            }
        }

    @classmethod
    def IS_CHANGED(cls, palette):
        return palette.strip()  # keyed on the palette, never on time: no refetch on every queue

    @classmethod
    def VALIDATE_INPUTS(cls, palette):
        try:
            lospec.parse_slug(palette)
        except ValueError as e:
            return str(e)
        return True

    def load(self, palette):
        data = lospec.get(palette)
        colors = rgb(data["colors"])
        credit = data["name"] or lospec.parse_slug(palette)
        credit += (f" by {data['author']}" if data["author"] else "") + " (lospec.com)"
        return to_hex(colors), swatch(colors), credit


NODE_CLASS_MAPPINGS = {"PixelArtLospecPalette": LospecPalette}
NODE_DISPLAY_NAME_MAPPINGS = {"PixelArtLospecPalette": "Pixel Art Lospec Palette"}
