import pytest
from fontTools.designspaceLib import DesignSpaceDocument

from gftools.scripts.ufo_fix_instances import build_instances


@pytest.mark.parametrize(
    "tag, axis_map, expected",
    [
        ("ital", [(0, 0), (1, 100)], 100),
        ("slnt", [(-12, -120), (0, 0)], -120),
    ],
)
def test_italic_instances_use_mapped_axis_extreme(tag, axis_map, expected):
    ds = DesignSpaceDocument()
    ds.addAxisDescriptor(name="wght", tag="wght", minimum=400, default=400, maximum=500)
    ds.addAxisDescriptor(
        name=tag,
        tag=tag,
        minimum=axis_map[0][0],
        default=0,
        maximum=axis_map[-1][0],
        map=axis_map,
    )

    instances = build_instances(ds)

    assert [(i.styleName, i.location[tag]) for i in instances] == [
        ("Regular", 0),
        ("Medium", 0),
        ("Italic", expected),
        ("Medium Italic", expected),
    ]
