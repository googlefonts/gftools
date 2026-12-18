import os
import shutil

import pytest
import yaml
from fontTools.ttLib import TTFont

from gftools.scripts.gen_fvar_instances import gen_fvar_instances, main

TEST_FONT = os.path.join("data", "test", "Inconsolata[wdth,wght].ttf")

INSTANCES = [
    {"name": "Hairline", "coordinates": {"wght": 200, "wdth": 100}},
    {"name": "Regular", "coordinates": {"wght": 400, "wdth": 100}},
    {"name": "Extra Black", "coordinates": {"wght": 900, "wdth": 100}},
]


@pytest.fixture
def var_font():
    """A variable font with two axes, wdth and wght"""
    return TTFont(TEST_FONT)


def _names(ttFont):
    """Return the subfamily name and the PostScript name of each instance."""
    name = ttFont["name"]
    return [
        (
            name.getDebugName(instance.subfamilyNameID),
            name.getDebugName(instance.postscriptNameID),
        )
        for instance in ttFont["fvar"].instances
    ]


def test_instances_have_postscript_names(var_font):
    # gftools-fix-font gives each instance a PostScript name. The instances
    # from this script must have one too.
    gen_fvar_instances(var_font, INSTANCES)
    assert _names(var_font) == [
        ("Hairline", "Inconsolata-Hairline"),
        ("Regular", "Inconsolata-Regular"),
        ("Extra Black", "Inconsolata-ExtraBlack"),
    ]
    # The name ID of a PostScript name is in the range of the font, because
    # name ID 6 is correct only for an instance at the default location.
    for instance in var_font["fvar"].instances:
        assert instance.postscriptNameID >= 256


def test_names_are_used_again(var_font):
    # A second run must not add a second copy of each name.
    gen_fvar_instances(var_font, INSTANCES)
    first = [
        (instance.subfamilyNameID, instance.postscriptNameID)
        for instance in var_font["fvar"].instances
    ]
    count = len(var_font["name"].names)
    gen_fvar_instances(var_font, INSTANCES)
    second = [
        (instance.subfamilyNameID, instance.postscriptNameID)
        for instance in var_font["fvar"].instances
    ]
    assert second == first
    assert len(var_font["name"].names) == count


def test_postscript_name_has_valid_characters_only(var_font):
    # A PostScript name cannot have a space or one of [](){}<>/%.
    instances = [{"name": "Bold (Caption) 50%", "coordinates": {"wght": 700}}]
    gen_fvar_instances(var_font, instances)
    assert _names(var_font) == [("Bold (Caption) 50%", "Inconsolata-BoldCaption50")]


def test_warning_for_missing_axis(var_font, capsys):
    # An instance that does not give a value for an axis gets the default
    # value, with a warning.
    gen_fvar_instances(var_font, [{"name": "Bold", "coordinates": {"wght": 700}}])
    assert "missing axis 'wdth'" in capsys.readouterr().out
    assert var_font["fvar"].instances[0].coordinates == {"wght": 700, "wdth": 100}


def test_no_warning_for_missing_hidden_axis(var_font, capsys):
    # A hidden axis is not for the user to set, so its default value needs no
    # warning. A font can have tens of hidden axes.
    wdth = next(axis for axis in var_font["fvar"].axes if axis.axisTag == "wdth")
    wdth.flags |= 0x0001
    gen_fvar_instances(var_font, [{"name": "Bold", "coordinates": {"wght": 700}}])
    assert capsys.readouterr().out == ""
    assert var_font["fvar"].instances[0].coordinates == {"wght": 700, "wdth": 100}


def test_out_does_not_change_the_input(tmp_path):
    font_path = tmp_path / os.path.basename(TEST_FONT)
    shutil.copyfile(TEST_FONT, font_path)
    before = font_path.read_bytes()
    config_path = tmp_path / "instances.yaml"
    config_path.write_text(yaml.dump({font_path.name: INSTANCES}))
    out_dir = tmp_path / "out"

    main([str(font_path), str(config_path), "--out", str(out_dir)])

    assert font_path.read_bytes() == before
    result = TTFont(out_dir / font_path.name)
    assert [names[0] for names in _names(result)] == [
        "Hairline",
        "Regular",
        "Extra Black",
    ]


def test_inplace_changes_the_input(tmp_path):
    font_path = tmp_path / os.path.basename(TEST_FONT)
    shutil.copyfile(TEST_FONT, font_path)
    config_path = tmp_path / "instances.yaml"
    config_path.write_text(yaml.dump({font_path.name: INSTANCES}))

    main([str(font_path), str(config_path), "--inplace"])

    assert len(TTFont(font_path)["fvar"].instances) == 3
