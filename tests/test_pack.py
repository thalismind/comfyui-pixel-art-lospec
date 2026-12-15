"""The pack as ComfyUI loads it: node registration, no network at import, the cache folder, and the example workflow."""

import importlib.util
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "example_workflows"


def load_pack():
    """Import the pack the way ComfyUI's custom node loader does (a package named after its folder)."""
    name = "comfyui_pixel_art_lospec_test"
    spec = importlib.util.spec_from_file_location(name, ROOT / "__init__.py", submodule_search_locations=[str(ROOT)])
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def no_network(*args, **kwargs):
    raise AssertionError("network use outside the node's run")


class PackTests(unittest.TestCase):
    def test_registration_without_network(self):
        with patch("urllib.request.urlopen", no_network), patch("socket.socket.connect", no_network):
            pack = load_pack()
            node = pack.NODE_CLASS_MAPPINGS["PixelArtLospecPalette"]
            node.INPUT_TYPES()
            self.assertIs(node.VALIDATE_INPUTS("sweetie-16"), True)
            self.assertEqual(node.IS_CHANGED("sweetie-16"), "sweetie-16")
        self.assertEqual(list(pack.NODE_CLASS_MAPPINGS), ["PixelArtLospecPalette"])
        self.assertEqual(pack.NODE_DISPLAY_NAME_MAPPINGS["PixelArtLospecPalette"], "Pixel Art Lospec Palette")
        # The interface saved workflows rely on (Pixel Art Nodes 0.3.0): one STRING input, these outputs in order.
        self.assertEqual(node.RETURN_TYPES, ("STRING", "IMAGE", "STRING"))
        self.assertEqual(node.RETURN_NAMES, ("hex", "swatch", "credit"))
        self.assertEqual(list(node.INPUT_TYPES()["required"]), ["palette"])
        self.assertEqual(node.CATEGORY, "Pixel Art")

    def test_cache_folder_is_unchanged(self):
        """Palettes cached by Pixel Art Nodes 0.3.0 and earlier sit in user/pixel_art/lospec and are reused."""
        from lospec_palette import lospec

        fake = type("folder_paths", (), {"get_user_directory": staticmethod(lambda: "/comfy/user")})
        with patch.dict(sys.modules, {"folder_paths": fake}):
            self.assertEqual(lospec.cache_dir(), Path("/comfy/user/pixel_art/lospec"))

    def test_helpers_match_the_palette_format(self):
        from lospec_palette.nodes import rgb, swatch, to_hex

        colors = rgb(["000000", "1d2b53", "000000"])
        self.assertEqual(colors, ((0, 0, 0), (29, 43, 83)))
        self.assertEqual(to_hex(colors), "#000000, #1d2b53")
        image = swatch(colors)
        self.assertEqual(tuple(image.shape), (1, 28, 54, 3))
        self.assertAlmostEqual(float(image[0, 2, 28 + 2, 2]), 83 / 255, places=5)

    def test_example_api_graph(self):
        graph = json.loads((EXAMPLES / "api" / "lospec.api.json").read_text())
        lospec_ids = [k for k, n in graph.items() if n["class_type"] == "PixelArtLospecPalette"]
        self.assertEqual(len(lospec_ids), 1)
        (lid,) = lospec_ids
        self.assertEqual(graph[lid]["inputs"], {"palette": "sweetie-16"})
        uses = {(n["class_type"], name, src[1]) for n in graph.values() for name, src in n["inputs"].items()
                if isinstance(src, list) and src[0] == lid}
        self.assertEqual(uses, {("PixelArtPalette", "custom_hex", 0), ("PreviewImage", "images", 1)})
        palette = next(n for n in graph.values() if n["class_type"] == "PixelArtPalette")
        self.assertEqual(palette["inputs"]["source"], "custom")

    def test_example_canvas_and_image(self):
        canvas = json.loads((EXAMPLES / "lospec.json").read_text())
        node = next(n for n in canvas["nodes"] if n["type"] == "PixelArtLospecPalette")
        self.assertEqual(node["widgets_values"][0], "sweetie-16")
        self.assertEqual([o["type"] for o in node["outputs"]], ["STRING", "IMAGE", "STRING"])
        links = {link[0]: link for link in canvas["links"]}
        for out in node["outputs"]:
            for link_id in out.get("links") or []:
                self.assertEqual(links[link_id][1], node["id"])
                self.assertEqual(links[link_id][5], out["type"])
        with Image.open(EXAMPLES / "lospec.png") as image:
            info = image.info
        self.assertIn("PixelArtLospecPalette", info["workflow"])
        self.assertEqual(json.loads(info["prompt"]), json.loads((EXAMPLES / "api" / "lospec.api.json").read_text()))


if __name__ == "__main__":
    unittest.main()
