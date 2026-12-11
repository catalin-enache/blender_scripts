"""Collection Bake: joins the meshes of a collection into one object with one material and one set of baked textures.
Its settings are properties of the Scene (`settings.py`). Its body in the panel shows the Bake button, the report of
the last bake, then the settings (`panel.py`)."""

import bpy
from bpy.props import PointerProperty
from bpy.types import Context, Menu, Operator, PropertyGroup, Scene, UILayout

from .operators import KVE_OT_collection_bake, KVE_OT_collection_bake_table
from .panel import MENUS, draw_body
from .report import report as bake_report  # not `report`, the name of the module beside it
from .settings import GROUPS, PROPERTIES, KVE_PG_collection_bake, forget_listed

NAME = KVE_PG_collection_bake.job_name

CLASSES: list[type[PropertyGroup | Operator | Menu]] = [
    *GROUPS,
    KVE_OT_collection_bake,
    KVE_OT_collection_bake_table,
    *MENUS,
]


def register() -> None:
    """Registers the job's properties, on the Scene, its report, on the window manager, the operators of its buttons
    and its menus, and the handler that tells the fields of Detail Boost that the scene changed."""
    for cls in CLASSES:
        bpy.utils.register_class(cls)
    setattr(Scene, PROPERTIES, PointerProperty(type=KVE_PG_collection_bake))
    bake_report.register()
    bpy.app.handlers.depsgraph_update_post.append(forget_listed)


def unregister() -> None:
    """Unregisters all that `register` registered."""
    bpy.app.handlers.depsgraph_update_post.remove(forget_listed)
    bake_report.unregister()
    delattr(Scene, PROPERTIES)
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)


def draw(layout: UILayout, context: Context) -> None:
    """The job's body: the Bake button, the report of the last bake, then the settings."""
    draw_body(layout, context)
