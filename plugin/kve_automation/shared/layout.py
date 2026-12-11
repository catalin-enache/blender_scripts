"""Laying out a job's body in the panel."""

import textwrap
from typing import TYPE_CHECKING, cast

from bpy.types import UILayout

if TYPE_CHECKING:
    from bpy.stub_internal.rna_enums import IconItems


def section(
    layout: UILayout, idname: str, title: str, *, closed: bool = False, translate: bool = True
) -> tuple[UILayout, UILayout | None]:
    """A section of the panel that a click on its title closes or opens, Blender's `layout.panel`: its header, which
    shows the title and takes more after it, and its body, or None while it is closed. Blender keeps whether it is open
    in the panel's region, by `idname`, which starts closed when `closed` is True. The body shows each property's label
    left of its field, as Blender's own panels do. The stubs leave out the None. A title that holds data, such as a
    name, takes `translate=False`: Blender would show it in the language of its interface."""
    header, body = cast(tuple[UILayout, UILayout | None], layout.panel(idname, default_closed=closed))
    header.label(text=title, translate=translate)
    if body:
        body.use_property_split, body.use_property_decorate = True, False
    return header, body


# Blender cuts a label that doesn't fit in the middle. In the sidebar at its usual width, 280 px, a label with an icon
# showed 41 characters of prose whole (measured 2026-12-07 in Blender 5.3.0). A line of `labels` holds fewer, to leave
# room for wider letters
LINE_WIDTH = 36


def labels(layout: UILayout, text: str, icon: "IconItems") -> None:
    """Shows a text over as many labels as it needs to show whole (`LINE_WIDTH`), as it is, untranslated, as it may hold
    names. The labels are in a column of their own, with no space between them, so that they read as one text. The
    first label has the icon. The next ones have a blank icon of its width, so that the lines align. A line of the text
    that starts with spaces has its next labels start with them too. An empty line of the text is an empty label."""
    column = layout.column(align=True)
    lines: list[str] = []
    for line in text.split("\n"):
        indent = line[: len(line) - len(line.lstrip())]
        lines += textwrap.wrap(line, LINE_WIDTH, subsequent_indent=indent) or [""]
    for index, line in enumerate(lines):
        column.label(text=line, icon="BLANK1" if index and icon != "NONE" else icon, translate=False)
