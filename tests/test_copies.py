"""Die kopierten Module sind wörtliche Kopien der Wurzeldemo (nur das Modul-Präfix geändert); das Original liegt in der CI nicht daneben."""

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT.parent / "verdeckte-information-demo"
MODULES = ("tree", "games", "cfr", "strategy", "seqform", "rng")


@pytest.mark.parametrize("name", MODULES)
def test_copy_is_verbatim_apart_from_the_prefix(name):
    mine = (ROOT / f"hbd_{name}.py").read_text(encoding="utf-8").splitlines()
    assert mine[0] == f"# Wörtliche Kopie von verdeckte-information-demo/vdi_{name}.py (nur das Modul-Präfix in den Importen geändert)"
    original = SOURCE / f"vdi_{name}.py"
    if not original.exists():
        pytest.skip("Original liegt nicht im Portfolio-Ordner")
    expected = original.read_text(encoding="utf-8").replace("vdi_", "hbd_").splitlines()
    assert mine[1:] == expected, "die Kopie weicht vom Original ab: Änderungen gehören ins Original, danach neu kopieren"
