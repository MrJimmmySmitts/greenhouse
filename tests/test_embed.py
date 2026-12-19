"""Tests for what another app takes (Number Go Up): the rules, never the standalone app."""

from __future__ import annotations

import subprocess
import sys
import unittest

STANDALONE = ("greenhouse.save", "greenhouse.keeper", "greenhouse.desktop",
              "greenhouse.phone", "greenhouse.__main__", "PySide6", "flet")  # fmt: skip


class EmbedTests(unittest.TestCase):
    def test_the_embedded_greenhouse_brings_in_no_toolkit_and_none_of_the_standalone_app(
        self,
    ) -> None:
        script = "import sys; import greenhouse.embed; print(' '.join(sorted(sys.modules)))"
        run = subprocess.run(
            [sys.executable, "-c", script], capture_output=True, text=True, check=True
        )
        loaded = set(run.stdout.split())
        pulled = sorted(name for name in loaded if name.startswith(STANDALONE))
        self.assertEqual(pulled, [])
        self.assertIn("greenhouse.tracker", loaded)

    def test_it_names_what_it_holds(self) -> None:
        from greenhouse import embed

        for name in embed.__all__:
            self.assertTrue(hasattr(embed, name), name)
        self.assertEqual((embed.PLANT, embed.WATER, embed.HARVEST), ("plant", "water", "harvest"))
        self.assertTrue(embed.CONTROLS and embed.TAP_CONTROLS)


if __name__ == "__main__":
    unittest.main()
