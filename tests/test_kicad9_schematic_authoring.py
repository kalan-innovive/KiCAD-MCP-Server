"""Regression coverage for authoring schematics consumed by KiCad 9."""

import importlib.util
from pathlib import Path

_COMMANDS = Path(__file__).parent.parent / "python" / "commands"


def _load(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(name, _COMMANDS / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


_loader_mod = _load("dynamic_symbol_loader_v9_test", "dynamic_symbol_loader.py")
_creator_mod = _load("symbol_creator_v9_test", "symbol_creator.py")


def test_kicad9_component_instance_omits_kicad10_only_fields(tmp_path):
    schematic = tmp_path / "sample.kicad_sch"
    schematic.write_text(
        """(kicad_sch (version 20250114) (generator \"test\")
  (uuid 00000000-0000-0000-0000-000000000001)
  (lib_symbols
    (symbol \"Test:R\"
      (property \"Reference\" \"R\" (at 2.54 0 0) (effects (font (size 1.27 1.27))))
      (property \"Value\" \"R\" (at 0 -2.54 0) (effects (font (size 1.27 1.27))))
      (property \"Footprint\" \"\" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
      (property \"Datasheet\" \"~\" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
      (property \"Description\" \"test\" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
      (symbol \"R_1_1\"
        (pin passive line (at -2.54 0 0) (length 2.54)
          (name \"1\" (effects (font (size 1.27 1.27))))
          (number \"1\" (effects (font (size 1.27 1.27)))))
        (pin passive line (at 2.54 0 180) (length 2.54)
          (name \"2\" (effects (font (size 1.27 1.27))))
          (number \"2\" (effects (font (size 1.27 1.27)))))))
  )
  (sheet_instances (path \"/\" (page \"1\")))
)
""",
        encoding="utf-8",
    )

    loader = _loader_mod.DynamicSymbolLoader()
    assert loader.create_component_instance(
        schematic, "Test", "R", "R1", value="10k", x=50.8, y=50.8
    )

    text = schematic.read_text(encoding="utf-8")
    assert '(pin "1" (uuid ' in text
    assert '(project "sample"' in text
    assert "body_style" not in text
    assert "in_pos_files" not in text
    assert "show_name" not in text
    assert "do_not_autoplace" not in text
    assert "(effects (font (size 1.27 1.27)) (hide yes))" in text


def test_custom_symbol_visibility_uses_portable_effects_form():
    block = "\n".join(_creator_mod._property_block("Footprint", "", 0, 0, visible=False))
    assert "(effects\n" in block
    assert "        (hide yes)\n      )" in block
    assert "      )\n      (hide yes)" not in block
