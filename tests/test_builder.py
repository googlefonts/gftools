import tempfile
import glyphsLib
import pytest
from fontTools.ttLib import TTFont
import shutil
import os
import subprocess
import sys
from pathlib import Path

from gftools.builder import GFBuilder
from gftools.builder.fontc import FontcArgs


CWD = os.path.dirname(__file__)
TEST_DIR = os.path.join(CWD, "..", "data", "test", "builder")


@pytest.mark.parametrize(
    "fp,font_paths",
    [
        # Tests our basic Glyphs setup. By default, otf, ttf, variable and
        # webfonts are generated.
        (
            os.path.join(TEST_DIR, "basic_family_glyphs_0"),
            [
                os.path.join("variable", "TestFamily[wght].ttf"),
                os.path.join("ttf", "TestFamily-Black.ttf"),
                os.path.join("ttf", "TestFamily-Regular.ttf"),
                os.path.join("ttf", "TestFamily-Thin.ttf"),
                os.path.join("otf", "TestFamily-Black.otf"),
                os.path.join("otf", "TestFamily-Regular.otf"),
                os.path.join("otf", "TestFamily-Thin.otf"),
                os.path.join("webfonts", "TestFamily[wght].woff2"),
                os.path.join("webfonts", "TestFamily-Black.woff2"),
                os.path.join("webfonts", "TestFamily-Regular.woff2"),
                os.path.join("webfonts", "TestFamily-Thin.woff2"),
            ],
        ),
        # Family consists of ufos which are not MM compatible. Tests
        # https://github.com/googlefonts/gftools/pull/669
        (
            os.path.join(TEST_DIR, "check_compatibility_ufo_1"),
            [
                os.path.join("ttf", "TestFamily-Black.ttf"),
                os.path.join("ttf", "TestFamily-Thin.ttf"),
                os.path.join("otf", "TestFamily-Black.otf"),
                os.path.join("otf", "TestFamily-Thin.otf"),
                os.path.join("webfonts", "TestFamily-Black.woff2"),
                os.path.join("webfonts", "TestFamily-Thin.woff2"),
            ],
        ),
        # Testing a custom recipe provider
        (
            os.path.join(TEST_DIR, "recipeprovider_noto"),
            [
                os.path.join("TestFamily", "unhinted", "ttf", "TestFamily-Regular.ttf"),
                os.path.join(
                    "TestFamily", "googlefonts", "ttf", "TestFamily-Black.ttf"
                ),
            ],
        ),
        # Testing VF split
        (
            os.path.join(TEST_DIR, "split_italic"),
            [
                os.path.join("variable", "TestFamily[wght].ttf"),
                os.path.join("variable", "TestFamily-Italic[wght].ttf"),
            ],
        ),
        # Statics declared with the 'instances' key are cut from the
        # variable font instead of being built from the sources. The
        # 'out' key places the static relative to the repo root.
        (
            os.path.join(TEST_DIR, "gen_static_instances"),
            [
                os.path.join("variable", "TestFamily[wght].ttf"),
                os.path.join("custom", "TestFamily-Regular.ttf"),
                os.path.join("ttf", "TestFamily-Black.ttf"),
                os.path.join("webfonts", "TestFamily-Regular.woff2"),
                os.path.join("webfonts", "TestFamily-Black.woff2"),
            ],
        ),
        (
            # Test source switching and glyphs2ds being able to deal with
            # sources to be generated. The source file contains a single style,
            # which would usually prompt fontmake to special case the output
            # Designspace file name. This tests that gftools retains control
            # over the output file name by testing that the pipeline finishes.
            os.path.join(TEST_DIR, "switch_sources"),
            [
                "test_family.ttf",
            ],
        ),
    ],
)
def test_builder(fp, font_paths):
    with tempfile.TemporaryDirectory() as tmp_dir:
        src_dir = os.path.join(tmp_dir, "sources")
        font_dir = os.path.join(tmp_dir, "fonts")
        shutil.copytree(fp, src_dir)
        build_path = os.path.join(src_dir, "config.yaml")
        subprocess.run(["gftools", "builder", build_path])
        for font_path in font_paths:
            font_path = os.path.join(font_dir, font_path)
            assert os.path.exists(font_path), f"{font_path} is missing"


@pytest.mark.parametrize(
    "fp,font_paths",
    [
        (
            # Tests our basic Glyphs setup. By default, otf, ttf, variable and
            # webfonts are generated.
            os.path.join(TEST_DIR, "basic_family_glyphs_glyphData"),
            [
                os.path.join("variable", "TestFamily[wght].ttf"),
                os.path.join("ttf", "TestFamily-Black.ttf"),
                os.path.join("ttf", "TestFamily-Regular.ttf"),
                os.path.join("ttf", "TestFamily-Thin.ttf"),
                os.path.join("otf", "TestFamily-Black.otf"),
                os.path.join("otf", "TestFamily-Regular.otf"),
                os.path.join("otf", "TestFamily-Thin.otf"),
            ],
        ),
        # Testing a custom recipe provider
        (
            os.path.join(TEST_DIR, "recipeprovider_noto_glyphData"),
            [
                os.path.join(
                    "TestFamily", "unhinted", "variable-ttf", "TestFamily[wght].ttf"
                ),
                os.path.join("TestFamily", "unhinted", "ttf", "TestFamily-Black.ttf"),
                os.path.join("TestFamily", "unhinted", "ttf", "TestFamily-Regular.ttf"),
                os.path.join("TestFamily", "unhinted", "ttf", "TestFamily-Thin.ttf"),
                os.path.join("TestFamily", "unhinted", "otf", "TestFamily-Black.otf"),
                os.path.join("TestFamily", "unhinted", "otf", "TestFamily-Regular.otf"),
                os.path.join("TestFamily", "unhinted", "otf", "TestFamily-Thin.otf"),
                os.path.join("TestFamily", "hinted", "ttf", "TestFamily-Black.ttf"),
                os.path.join("TestFamily", "hinted", "ttf", "TestFamily-Regular.ttf"),
                os.path.join("TestFamily", "hinted", "ttf", "TestFamily-Thin.ttf"),
                os.path.join(
                    "TestFamily", "googlefonts", "variable-ttf", "TestFamily[wght].ttf"
                ),
            ],
        ),
    ],
)
def test_builder_glyphData(fp, font_paths):
    from fontTools.ttLib import TTFont

    with tempfile.TemporaryDirectory() as tmp_dir:
        src_dir = os.path.join(tmp_dir, "sources")
        font_dir = os.path.join(tmp_dir, "fonts")
        shutil.copytree(fp, src_dir)
        build_path = os.path.join(src_dir, "config.yaml")
        subprocess.run(["gftools", "builder", build_path])
        for font_path in font_paths:
            font_path = os.path.join(font_dir, font_path)
            assert os.path.exists(font_path), f"{font_path} is missing"
            ttFont = TTFont(font_path)
            assert "GDEF" in ttFont
            GDEF = ttFont["GDEF"].table
            assert GDEF.GlyphClassDef
            assert "foo" in GDEF.GlyphClassDef.classDefs
            assert GDEF.GlyphClassDef.classDefs["foo"] == 3


def test_source_dir_with_space(tmp_path):
    # Instance UFOs are written next to the source, so a space in the source's
    # directory must survive fontmake's --instance-dir argument.
    src_dir = tmp_path / "Source Files"
    src_dir.mkdir()
    shutil.copyfile(
        os.path.join(TEST_DIR, "basic_family_glyphs_0", "TestFamily.glyphs"),
        src_dir / "TestFamily.glyphs",
    )
    config = tmp_path / "config.yaml"
    config.write_text(
        "sources:\n"
        "  - Source Files/TestFamily.glyphs\n"
        "outputDir: fonts\n"
        "buildVariable: false\n"
        "buildOTF: false\n"
        "buildWebfont: false\n"
        "autohintTTF: false\n"
    )
    subprocess.run(["gftools", "builder", str(config)], check=True)
    for style in ["Black", "Regular", "Thin"]:
        font_path = tmp_path / "fonts" / "ttf" / f"TestFamily-{style}.ttf"
        assert font_path.exists(), f"{font_path} is missing"


def test_bad_configs(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    config = {"Sources": ["foo.glyphs"]}
    with pytest.raises(ValueError):
        GFBuilder(config)


def test_instances_vf_selection(tmp_path, monkeypatch):
    # Instances are cut from the roman VF by default, from the italic VF
    # if their style name contains Italic, and from the VF named by the
    # 'in' key if given.
    shutil.copyfile(
        os.path.join(TEST_DIR, "split_italic", "TestFamily.glyphs"),
        tmp_path / "TestFamily.glyphs",
    )
    monkeypatch.chdir(tmp_path)
    config = {
        "sources": ["TestFamily.glyphs"],
        "buildWebfont": False,
        "instances": [
            {"familyName": "Test Family", "styleName": "Regular"},
            {"familyName": "Test Family", "styleName": "Italic"},
            {
                "familyName": "Test Family",
                "styleName": "Bold Italic",
                "coordinates": {"wght": 700},
                "in": "TestFamily[wght].ttf",
            },
        ],
    }
    recipe = GFBuilder(config).recipe
    sources = {
        os.path.basename(target): os.path.basename(steps[0]["source"])
        for target, steps in recipe.items()
        if target.endswith(".ttf") and "variable" not in target
    }
    assert sources == {
        "TestFamily-Regular.ttf": "TestFamily[wght].ttf",
        "TestFamily-Italic.ttf": "TestFamily-Italic[wght].ttf",
        "TestFamily-BoldItalic.ttf": "TestFamily[wght].ttf",
    }

    config["instances"] = [
        {"familyName": "Test Family", "styleName": "Regular", "in": "Missing.ttf"}
    ]
    with pytest.raises(ValueError, match="no variable font target named"):
        GFBuilder(config)


def test_clean_removes_instance_ufos_next_to_source(tmp_path, monkeypatch):
    # Instance UFOs are written next to the source, not into the config's
    # directory, so cleanUp must remove them there; but not while another
    # builder's .ninja file says it may still be using them.
    src_dir = tmp_path / "Source"
    src_dir.mkdir()
    shutil.copyfile(
        os.path.join(TEST_DIR, "basic_family_glyphs_0", "TestFamily.glyphs"),
        src_dir / "TestFamily.glyphs",
    )
    monkeypatch.chdir(tmp_path)
    config = {
        "sources": ["Source/TestFamily.glyphs"],
        "buildVariable": False,
        "buildWebfont": False,
        "cleanUp": True,
    }
    builder = GFBuilder(config)
    builder.config_to_objects()
    builder.build_graph()
    builder.walk_graph()
    instance_dir = src_dir / "instance_ufos"
    instance_dir.mkdir()

    other_ninja = tmp_path / "build-other.ninja"
    other_ninja.touch()
    builder.clean()
    assert instance_dir.exists()

    other_ninja.unlink()
    builder.clean()
    assert not instance_dir.exists()


def test_ufoz_is_a_ufo_source(tmp_path):
    # A ".ufoz" (zipped UFO) must be recognised as a buildable UFO source; before
    # this it was not is_font_source and File.family_name crashed.
    import ufoLib2

    from gftools.builder.file import File

    ufoz = tmp_path / "MyFont.ufoz"
    font = ufoLib2.Font()
    font.info.familyName = "My Font"
    font.newGlyph("a")
    font.save(ufoz, structure="zip")

    f = File(str(ufoz))
    assert f.is_ufo
    assert f.is_font_source
    assert not f.is_variable  # a single zipped UFO is a static master
    assert f.family_name == "My Font"


def test_glyphs_without_custom_parameters_is_static(tmp_path):
    # A single-master .glyphs file need not have a font-level customParameters list;
    # is_variable must not require one.
    from gftools.builder.file import File

    glyphs = tmp_path / "MyFont.glyphs"
    glyphs.write_text(
        '{\n.formatVersion = 3;\nfamilyName = "My Font";\n'
        "fontMaster = (\n{\nid = m01;\nname = Regular;\n}\n);\n"
        "glyphs = (\n);\nunitsPerEm = 1000;\nversionMajor = 1;\nversionMinor = 0;\n}\n"
    )
    assert not File(str(glyphs)).is_variable


def test_glyphs2_without_axes_parameter(tmp_path, monkeypatch):
    # A Glyphs 2 file need not have an "Axes" custom parameter; glyphsLib then
    # gives it the default Weight and Width axes, and the VF is named after those.
    glyphs = tmp_path / "MyFont.glyphs"
    glyphs.write_text(
        '{\nfamilyName = "My Font";\n'
        "fontMaster = (\n{\nid = m01;\nweightValue = 100;\n},\n"
        "{\nid = m02;\nweightValue = 900;\n}\n);\n"
        "glyphs = (\n);\nunitsPerEm = 1000;\nversionMajor = 1;\nversionMinor = 0;\n}\n"
    )
    monkeypatch.chdir(tmp_path)
    config = {"sources": ["MyFont.glyphs"], "buildStatic": False, "buildWebfont": False}
    recipe = GFBuilder(config).recipe
    vfs = [os.path.basename(target) for target in recipe if "variable" in target]
    assert vfs == ["MyFont[wdth,wght].ttf"]


def _vf_names(recipe):
    return sorted(os.path.basename(target) for target in recipe if "variable" in target)


def test_glyphs3_hidden_axis_not_in_vf_filename(tmp_path, monkeypatch):
    # A hidden axis is left out of the axis tags in the VF file name.
    glyphs = tmp_path / "MyFont.glyphs"
    glyphs.write_text(
        '{\n.formatVersion = 3;\nfamilyName = "My Font";\n'
        "axes = (\n{\nname = Weight;\ntag = wght;\n},\n"
        "{\nhidden = 1;\nname = Grade;\ntag = GRAD;\n}\n);\n"
        "fontMaster = (\n{\naxesValues = (\n100,\n0\n);\nid = m01;\nname = Thin;\n},\n"
        "{\naxesValues = (\n900,\n0\n);\nid = m02;\nname = Black;\n}\n);\n"
        "glyphs = (\n);\nunitsPerEm = 1000;\nversionMajor = 1;\nversionMinor = 0;\n}\n"
    )
    monkeypatch.chdir(tmp_path)
    config = {"sources": ["MyFont.glyphs"], "buildStatic": False, "buildWebfont": False}
    assert _vf_names(GFBuilder(config).recipe) == ["MyFont[wght].ttf"]


def test_glyphs2_hidden_axis_not_in_vf_filename(tmp_path, monkeypatch):
    glyphs = tmp_path / "MyFont.glyphs"
    glyphs.write_text(
        "{\ncustomParameters = (\n{\nname = Axes;\nvalue = (\n"
        "{\nName = Weight;\nTag = wght;\n},\n"
        "{\nHidden = 1;\nName = Grade;\nTag = GRAD;\n}\n);\n}\n);\n"
        'familyName = "My Font";\n'
        "fontMaster = (\n{\nid = m01;\nweightValue = 100;\n},\n"
        "{\nid = m02;\nweightValue = 900;\n}\n);\n"
        "glyphs = (\n);\nunitsPerEm = 1000;\nversionMajor = 1;\nversionMinor = 0;\n}\n"
    )
    monkeypatch.chdir(tmp_path)
    config = {"sources": ["MyFont.glyphs"], "buildStatic": False, "buildWebfont": False}
    assert _vf_names(GFBuilder(config).recipe) == ["MyFont[wght].ttf"]


def test_designspace_hidden_axis_not_in_vf_filename(tmp_path, monkeypatch):
    import ufoLib2
    from fontTools.designspaceLib import DesignSpaceDocument, SourceDescriptor

    doc = DesignSpaceDocument()
    doc.addAxisDescriptor(
        name="Weight", tag="wght", minimum=100, default=400, maximum=900
    )
    doc.addAxisDescriptor(
        name="Grade", tag="GRAD", minimum=-200, default=0, maximum=150, hidden=True
    )
    for name, wght in (("Thin", 100), ("Regular", 400), ("Black", 900)):
        ufo = ufoLib2.Font()
        ufo.info.familyName = "My Font"
        ufo.info.styleName = name
        ufo.info.unitsPerEm = 1000
        ufo.save(tmp_path / f"MyFont-{name}.ufo")
        src = SourceDescriptor()
        src.filename = f"MyFont-{name}.ufo"
        src.familyName = "My Font"
        src.styleName = name
        src.location = {"Weight": wght, "Grade": 0}
        doc.addSource(src)
    doc.write(tmp_path / "MyFont.designspace")
    monkeypatch.chdir(tmp_path)
    config = {
        "sources": ["MyFont.designspace"],
        "buildStatic": False,
        "buildWebfont": False,
    }
    assert _vf_names(GFBuilder(config).recipe) == ["MyFont[wght].ttf"]


def test_production_names_key():
    # productionNames (default true) replaced the negative noProductionNames key
    import strictyaml

    from gftools.builder.schema import GOOGLEFONTS_SCHEMA

    strictyaml.load(
        "sources:\n  - A.glyphs\nproductionNames: false\n", GOOGLEFONTS_SCHEMA
    )
    with pytest.raises(strictyaml.YAMLValidationError):
        strictyaml.load(
            "sources:\n  - A.glyphs\nnoProductionNames: true\n", GOOGLEFONTS_SCHEMA
        )


def _static_recipe(
    tmp_path,
    monkeypatch,
    source,
    text,
    fontc=True,
    strict=False,
    single_instance=None,
    **config,
):
    monkeypatch.chdir(tmp_path)
    (tmp_path / source).write_text(text)
    config = {
        "sources": [source],
        "buildVariable": False,
        "buildOTF": False,
        "buildWebfont": False,
        "buildSmallCap": False,
        **config,
    }
    fontc_args = FontcArgs(None)
    fontc_args.strict = strict
    fontc_args.single_instance = single_instance
    if fontc:
        # as --experimental-fontc does, without registering the path globally
        fontc_args.fontc_bin_path = Path("fontc")
    recipe = GFBuilder(config, fontc_args=fontc_args).recipe
    return {
        os.path.basename(target): steps[1:]
        for target, steps in recipe.items()
        if target.endswith(".ttf")
    }


def _how_instances_are_built(recipe):
    """For each static target, how its instance is taken from the source:
    "--instance <name>" when fontc builds it, or "instantiateUfo" when fontmake
    cuts it first."""
    built = {}
    for target, steps in recipe.items():
        build = next(s for s in steps if s["operation"] == "buildTTF")
        cut = any(s["operation"] == "instantiateUfo" for s in steps)
        assert cut != ("instance" in build), steps
        built[target] = "instantiateUfo" if cut else f"--instance {build['instance']}"
    return built


def test_fontc_builds_static_instances_with_instance_flag(tmp_path, monkeypatch):
    text = open(
        os.path.join(TEST_DIR, "basic_family_glyphs_0", "TestFamily.glyphs")
    ).read()
    recipe = _static_recipe(
        tmp_path,
        monkeypatch,
        "TestFamily.glyphs",
        text,
        glyphData=["GlyphData.xml"],
    )
    # fontc doesn't interpolate, so fontmake cuts Regular, between the masters
    assert _how_instances_are_built(recipe) == {
        "TestFamily-Thin.ttf": "--instance Test Family Thin",
        "TestFamily-Regular.ttf": "instantiateUfo",
        "TestFamily-Black.ttf": "--instance Test Family Black",
    }
    assert "--glyph-data GlyphData.xml" in recipe["TestFamily-Thin.ttf"][0]["args"]
    # unless strict, so that fontc fails on it
    recipe = _static_recipe(
        tmp_path, monkeypatch, "TestFamily.glyphs", text, strict=True
    )
    assert _how_instances_are_built(recipe)["TestFamily-Regular.ttf"] == (
        "--instance Test Family Regular"
    )
    # without fontc, fontmake cuts the instances as before
    recipe = _static_recipe(
        tmp_path, monkeypatch, "TestFamily.glyphs", text, fontc=False
    )
    assert set(_how_instances_are_built(recipe).values()) == {"instantiateUfo"}


@pytest.mark.parametrize(
    "black_glyphs, black",
    [
        (["a", "b"], "--instance My Font Black"),
        # fontc doesn't interpolate the glyphs the instance's source lacks
        (["a"], "instantiateUfo"),
    ],
)
def test_fontc_builds_designspace_instances_on_a_source(
    tmp_path, monkeypatch, black_glyphs, black
):
    import ufoLib2

    for name, glyphs in [("Thin", ["a", "b"]), ("Black", black_glyphs)]:
        font = ufoLib2.Font()
        for glyph in glyphs:
            font.newGlyph(glyph)
        font.save(tmp_path / f"{name}.ufo", overwrite=True)
    sources = "".join(
        f'<source filename="{name}.ufo" familyname="My Font" stylename="{name}">'
        f'<location><dimension name="Weight" xvalue="{weight}"/></location></source>'
        for name, weight in [("Thin", 100), ("Black", 900)]
    )
    instances = "".join(
        f'<instance filename="instance_ufos/MyFont-{name}.ufo" familyname="My Font" '
        f'stylename="{name}"><location><dimension name="Weight" xvalue="{weight}"/>'
        "</location></instance>"
        for name, weight in [("Thin", 100), ("Regular", 400), ("Black", 900)]
    )
    text = f"""<?xml version='1.0' encoding='UTF-8'?>
<designspace format="5.0">
  <axes><axis tag="wght" name="Weight" minimum="100" maximum="900" default="100"/></axes>
  <sources>{sources}</sources>
  <instances>{instances}</instances>
</designspace>
"""
    recipe = _static_recipe(tmp_path, monkeypatch, "MyFont.designspace", text)
    assert _how_instances_are_built(recipe) == {
        "MyFont-Thin.ttf": "--instance My Font Thin",
        "MyFont-Regular.ttf": "instantiateUfo",
        "MyFont-Black.ttf": black,
    }


def test_fontc_instance_name_is_one_quoted_argument():
    from gftools.builder.operations.fontc.fontcBuildTTF import FontcBuildTTF
    from gftools.utils import shell_quote

    op = FontcBuildTTF(
        original={"args": "--no-production-names", "instance": "My Font's $Bold"}
    )
    variables = op.variables
    assert "instance" not in variables
    assert variables["args"] == "--no-production-names"
    # quoted as one argument for the platform's shell, with the $ doubled for
    # ninja, which undoes it before the shell sees the command
    assert variables["instance_args"] == "--instance " + shell_quote("My Font's $$Bold")


@pytest.mark.parametrize("fontc", [True, False])
def test_single_instance(tmp_path, monkeypatch, fontc):
    text = open(
        os.path.join(TEST_DIR, "basic_family_glyphs_0", "TestFamily.glyphs")
    ).read()
    recipe = _static_recipe(
        tmp_path,
        monkeypatch,
        "TestFamily.glyphs",
        text,
        fontc=fontc,
        single_instance="Test Family Black",
        # statics are built even if the config asks for a variable font
        buildVariable=True,
        buildStatic=False,
    )
    assert _how_instances_are_built(recipe) == {
        "TestFamily-Black.ttf": (
            "--instance Test Family Black" if fontc else "instantiateUfo"
        )
    }
    with pytest.raises(ValueError, match='No instance named "Test Family Bold"'):
        _static_recipe(
            tmp_path,
            monkeypatch,
            "TestFamily.glyphs",
            text,
            fontc=fontc,
            single_instance="Test Family Bold",
        )


@pytest.mark.parametrize(
    "instance, built",
    [
        # the master has no Serif value, which is 0, and the Virtual Master's
        # Serif makes that axis vary
        ("interpolationCustom = 100;", "instantiateUfo"),
        ("interpolationCustom = 0;", "--instance My Font Regular"),
        # the instance can leave it out too
        ("", "--instance My Font Regular"),
    ],
)
def test_fontc_glyphs_master_with_fewer_axis_values(
    tmp_path, monkeypatch, instance, built
):
    # A .glyphs file can leave out axis values, as DM Serif Display and Text
    # (googlefonts/dm-fonts) do
    text = (
        "{\n"
        "customParameters = (\n"
        "{ name = Axes; value = ({ Name = Weight; Tag = wght; },"
        " { Name = Contrast; Tag = CONT; }, { Name = Serif; Tag = SERF; }); },\n"
        '{ name = "Virtual Master"; value = ({ Axis = Weight; Location = 150; },'
        " { Axis = Contrast; Location = 100; }, { Axis = Serif; Location = 100; }); }\n"
        ");\n"
        'familyName = "My Font";\n'
        "fontMaster = ({ id = m01; weightValue = 723; widthValue = 200; });\n"
        "glyphs = ();\n"
        "instances = ({ name = Regular; interpolationWeight = 723;"
        f" interpolationWidth = 200; {instance} }});\n"
        "unitsPerEm = 1000;\n"
        "}\n"
    )
    recipe = _static_recipe(tmp_path, monkeypatch, "MyFont.glyphs", text)
    assert _how_instances_are_built(recipe) == {"MyFont-Regular.ttf": built}


def _write_ninja(tmp_path, monkeypatch, config):
    """Write the ninja file of a config in tmp_path, and return its name. The
    fonts are not built."""
    monkeypatch.chdir(tmp_path)
    builder = GFBuilder(config)
    builder.config_to_objects()
    builder.build_graph()
    builder.walk_graph()
    return builder.ninja_file_name


def _ninja(ninja_file, *arguments):
    """Run a ninja tool on a ninja file, and return what it prints."""
    result = subprocess.run(
        [sys.executable, "-m", "ninja", "-f", ninja_file, *arguments],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    return result.stdout


def _needed_for(ninja_file, *targets):
    """Return each file that ninja must have before it can make the targets.
    With no target, this is each file of the build."""
    output = _ninja(ninja_file, "-t", "inputs", *targets)
    # Some versions of ninja put quotes around a name with special characters.
    return {line.strip("'") for line in output.splitlines()}


def _stamps(files, operation):
    """Return the stamp files of the postprocess steps of one operation."""
    return {file for file in files if file.endswith(f".{operation}stamp")}


def _all_stamps(ninja_file, operation):
    """Return the stamp file of each postprocess step of one operation."""
    targets = _ninja(ninja_file, "-t", "targets", "all").splitlines()
    return _stamps({target.rsplit(": ", 1)[0] for target in targets}, operation)


def _family_recipe():
    # The recipe that the googlefonts recipe provider makes for a family of
    # two variable fonts: buildStat is in the recipe of the last font only,
    # and it changes the two fonts. Each font also has its own postprocess
    # step, and a webfont is made from each font.
    add_table = {"postprocess": "exec", "exe": "add-table", "args": "$in"}
    return {
        "Roman.ttf": [
            {"source": "Roman.designspace"},
            {"operation": "buildVariable"},
            dict(add_table),
        ],
        "Italic.ttf": [
            {"source": "Italic.designspace"},
            {"operation": "buildVariable"},
            {"postprocess": "buildStat", "needs": ["Roman.ttf"]},
            dict(add_table),
        ],
        "Roman.woff2": [{"source": "Roman.ttf"}, {"operation": "compress"}],
        "Italic.woff2": [{"source": "Italic.ttf"}, {"operation": "compress"}],
    }


@pytest.mark.parametrize("font", ["Roman", "Italic"])
def test_reader_waits_for_each_postprocess_of_its_font(tmp_path, monkeypatch, font):
    # A postprocess step changes a font in place. A step that reads the font
    # must wait for each postprocess step that changes it: each step in the
    # recipe of the font, and a step in the recipe of a different font
    # (buildStat here). If it does not wait, the webfont can get a font with
    # no STAT table.
    ninja_file = _write_ninja(tmp_path, monkeypatch, {"recipe": _family_recipe()})
    needed = _needed_for(ninja_file, f"{font}.woff2")
    assert len(_stamps(needed, "buildStat")) == 1
    assert len(_stamps(needed, "exec")) == 1


def test_postprocesses_of_one_font_do_not_run_together(tmp_path, monkeypatch):
    # buildStat is in the recipe of the Italic, but it also writes the Roman.
    # The postprocess step of the Roman must not run at the same time: each
    # step would write the font without the change of the other step. It runs
    # after buildStat, as the same step in the recipe of the Italic does.
    ninja_file = _write_ninja(tmp_path, monkeypatch, {"recipe": _family_recipe()})
    (roman_step,) = _stamps(_needed_for(ninja_file, "Roman.woff2"), "exec")
    assert len(_stamps(_needed_for(ninja_file, roman_step), "buildStat")) == 1


def test_googlefonts_webfonts_wait_for_stat(tmp_path, monkeypatch):
    # The googlefonts recipe provider adds buildStat to one variable font
    # only. The webfont of each variable font must wait for it.
    source = (
        '{\n.formatVersion = 3;\nfamilyName = "My Font";\n'
        "axes = (\n{\nname = Weight;\ntag = wght;\n}\n);\n"
        "fontMaster = (\n{\naxesValues = (\n100\n);\nid = m01;\nname = Thin;\n},\n"
        "{\naxesValues = (\n900\n);\nid = m02;\nname = Black;\n}\n);\n"
        "glyphs = (\n);\nunitsPerEm = 1000;\nversionMajor = 1;\nversionMinor = 0;\n}\n"
    )
    (tmp_path / "MyFont.glyphs").write_text(source)
    (tmp_path / "MyFont-Italic.glyphs").write_text(source)
    config = {
        "sources": ["MyFont.glyphs", "MyFont-Italic.glyphs"],
        "buildStatic": False,
        "buildWebfont": True,
    }
    ninja_file = _write_ninja(tmp_path, monkeypatch, config)
    for webfont in ["MyFont[wght].woff2", "MyFont-Italic[wght].woff2"]:
        needed = _needed_for(ninja_file, f"../fonts/webfonts/{webfont}")
        assert len(_stamps(needed, "buildStat")) == 1, webfont


def test_postprocess_after_its_reader_makes_no_cycle(tmp_path, monkeypatch):
    # The postprocess step of the child font names its parent font, so the
    # builder takes it that the step can change the parent. The step that
    # makes the child from the parent cannot wait for it: the postprocess
    # step needs the child. Ninja must not find a dependency cycle.
    recipe = {
        "Parent.ttf": [
            {"source": "Parent.designspace"},
            {"operation": "buildVariable"},
            {"postprocess": "exec", "exe": "add-table", "args": "$in"},
        ],
        "Child.ttf": [
            {"source": "Parent.ttf"},
            {"operation": "fix"},
            {"postprocess": "exec", "exe": "copy-table", "args": "Parent.ttf $in"},
        ],
    }
    (tmp_path / "Parent.designspace").touch()
    ninja_file = _write_ninja(tmp_path, monkeypatch, {"recipe": recipe})
    # A dry run fails if the build has a dependency cycle.
    _ninja(ninja_file, "-n")
    # The child is made from the finished parent.
    assert len(_stamps(_needed_for(ninja_file, "Child.ttf"), "exec")) == 1


def test_buildstat_after_a_postprocess_gets_fonts_only(tmp_path, monkeypatch):
    # buildStat must give gftools-gen-stat the fonts, and not the stamp file
    # of a postprocess step that it waits for.
    recipe = {
        "Roman.ttf": [
            {"source": "Roman.designspace"},
            {"operation": "buildVariable"},
            {"postprocess": "exec", "exe": "add-table", "args": "$in"},
            {"postprocess": "buildStat"},
        ],
    }
    ninja_file = _write_ninja(tmp_path, monkeypatch, {"recipe": recipe})
    commands = _ninja(ninja_file, "-t", "commands").splitlines()
    # On Windows the command starts with "cmd /c".
    (gen_stat,) = [c for c in commands if "gftools-gen-stat" in c]
    fonts = gen_stat.split(" -- ")[1].split(" && ")[0]
    assert fonts.strip() == "Roman.ttf"
    # It still waits for the postprocess step before it.
    (stamp,) = _all_stamps(ninja_file, "buildStat")
    assert len(_stamps(_needed_for(ninja_file, stamp), "exec")) == 1


def test_designspace_instances_without_filename(tmp_path):
    """A designspace instance does not need a filename"""
    glyphs = os.path.join(TEST_DIR, "basic_family_glyphs_0", "TestFamily.glyphs")
    font = glyphsLib.GSFont(glyphs)
    designspace = glyphsLib.to_designspace(font)
    for instance in designspace.instances:
        instance.filename = None
    sources = tmp_path / "sources"
    sources.mkdir()
    for master in designspace.sources:
        master.path = str(sources / master.filename)
        master.font.save(master.path)
    designspace.write(sources / "TestFamily.designspace")
    (sources / "config.yaml").write_text(
        "sources:\n  - TestFamily.designspace\nbuildVariable: false\nbuildOTF: false\n"
    )
    subprocess.run(["gftools", "builder", sources / "config.yaml"], check=True)

    for style in ("Thin", "Regular", "Black"):
        font = TTFont(tmp_path / "fonts" / "ttf" / f"TestFamily-{style}.ttf")
        assert font["name"].getBestSubFamilyName() == style
        assert (tmp_path / "fonts" / "webfonts" / f"TestFamily-{style}.woff2").exists()
