import os

import pytest
from fontTools.ttLib import TTFont

from gftools.fix import rename_font
from gftools.scripts.rename_font import main

TEST_FONT = os.path.join("data", "test", "Inconsolata[wdth,wght].ttf")


@pytest.fixture
def var_font():
    return TTFont(TEST_FONT)


def _set_family_and_instance_ps_names(font, family_name, ps_names):
    name = font["name"]
    ps_prefix = family_name.replace(" ", "")
    name.setName(family_name, 1, 3, 1, 0x409)
    name.setName(family_name, 16, 3, 1, 0x409)
    name.setName(f"{ps_prefix}-Regular", 6, 3, 1, 0x409)
    name.setName(ps_prefix, 25, 3, 1, 0x409)
    for instance, ps_name in zip(font["fvar"].instances, ps_names):
        instance.postscriptNameID = name.addMultilingualName(
            {"en": ps_name}, windows=True, mac=False, minNameID=256
        )


def _instance_ps_names(font):
    name = font["name"]
    return [
        name.getDebugName(instance.postscriptNameID)
        for instance in font["fvar"].instances
    ]


@pytest.mark.parametrize("aggressive", [False, True])
def test_rename_spaced_family_updates_instance_ps_names(var_font, aggressive):
    instances = var_font["fvar"].instances[:3]
    var_font["fvar"].instances = instances
    _set_family_and_instance_ps_names(
        var_font,
        "Playpen Sans",
        ["PlaypenSans-Thin", "PlaypenSans-Regular", "PlaypenSans-Bold"],
    )
    var_font["name"].setName("Copyright 2024 Playpen Sans Authors", 0, 3, 1, 0x409)

    rename_font(var_font, "Playpen Sans Deva", aggressive=aggressive)

    assert _instance_ps_names(var_font) == [
        "PlaypenSansDeva-Thin",
        "PlaypenSansDeva-Regular",
        "PlaypenSansDeva-Bold",
    ]
    assert var_font["name"].getDebugName(6) == "PlaypenSansDeva-Regular"
    if not aggressive:
        assert var_font["name"].getDebugName(0) == "Copyright 2024 Playpen Sans Authors"


@pytest.mark.parametrize("aggressive", [False, True])
def test_rename_unspaced_family_no_double_replacement(var_font, aggressive):
    instances = var_font["fvar"].instances[:2]
    var_font["fvar"].instances = instances
    _set_family_and_instance_ps_names(
        var_font,
        "Inconsolata",
        ["Inconsolata-Regular", "Inconsolata-Bold"],
    )

    rename_font(var_font, "Inconsolata Deva", aggressive=aggressive)

    assert _instance_ps_names(var_font) == [
        "InconsolataDeva-Regular",
        "InconsolataDeva-Bold",
    ]


def test_rename_handles_unset_and_name_id_6_instance_ps_ids(var_font):
    instances = var_font["fvar"].instances[:2]
    var_font["fvar"].instances = instances
    instances[0].postscriptNameID = 0xFFFF
    instances[1].postscriptNameID = 6

    rename_font(var_font, "Inconsolata Deva", aggressive=False)

    assert instances[0].postscriptNameID == 0xFFFF
    assert instances[1].postscriptNameID == 6
    assert var_font["name"].getDebugName(6).startswith("InconsolataDeva-")


def test_rename_falls_back_to_subfamily_for_abbreviated_prefix(var_font):
    name = var_font["name"]
    instances = var_font["fvar"].instances[:1]
    var_font["fvar"].instances = instances
    name.setName("Playpen Sans", 1, 3, 1, 0x409)
    name.setName("Playpen Sans", 16, 3, 1, 0x409)
    instances[0].subfamilyNameID = name.addMultilingualName(
        {"en": "Extra Light"}, windows=True, mac=False, minNameID=256
    )
    instances[0].postscriptNameID = name.addMultilingualName(
        {"en": "PPS-ExtraLight"}, windows=True, mac=False, minNameID=256
    )

    rename_font(var_font, "Playpen Sans Deva", aggressive=False)

    assert _instance_ps_names(var_font) == ["PlaypenSansDeva-ExtraLight"]


def test_cli_just_family_renames_instance_ps_names(var_font, tmp_path):
    instances = var_font["fvar"].instances[:2]
    var_font["fvar"].instances = instances
    _set_family_and_instance_ps_names(
        var_font,
        "Playpen Sans",
        ["PlaypenSans-Thin", "PlaypenSans-Bold"],
    )
    in_path = tmp_path / "PlaypenSans[wght].ttf"
    out_path = tmp_path / "PPS-Deva.ttf"
    var_font.save(in_path)

    main(["--just-family", "-o", str(out_path), str(in_path), "Playpen Sans Deva"])

    renamed = TTFont(out_path)
    assert _instance_ps_names(renamed) == [
        "PlaypenSansDeva-Thin",
        "PlaypenSansDeva-Bold",
    ]
