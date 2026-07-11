from __future__ import annotations

import sys
import unittest
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parents[1] / "scripts" / "ctf-website"
sys.path.insert(0, str(SCRIPT_DIR))

from temu_page_card_lib import canonical_mall_url, default_output_paths, parse_mall_id


class TemuMallSnapshotPipelineTests(unittest.TestCase):
    def test_parse_mall_id_from_full_store_url(self) -> None:
        url = (
            "https://www.temu.com/mall.html?mall_id=3678530852421"
            "&goods_id=601099736258897&sticky_type=3"
        )
        self.assertEqual(parse_mall_id(url), "3678530852421")

    def test_canonical_mall_url_strips_tracking_params(self) -> None:
        url = "https://www.temu.com/mall.html?mall_id=999&goods_id=1"
        self.assertEqual(canonical_mall_url(url), "https://www.temu.com/jp/mall.html?mall_id=999")

    def test_default_output_paths_use_mall_id(self) -> None:
        paths = default_output_paths("12345", Path("/tmp/repo"))
        self.assertEqual(paths["raw_products"], Path("/tmp/repo/exports/ctf-website/temu-mall-12345/raw_products.json"))
        self.assertEqual(paths["report"], Path("/tmp/repo/reports/misc/temu-mall-12345/report.md"))


if __name__ == "__main__":
    unittest.main()
