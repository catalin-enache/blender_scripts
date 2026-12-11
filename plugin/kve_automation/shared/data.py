"""Reaching Blender's data where the stubs (fake-bpy-module) leave a value empty, or give a wrong type."""

import bpy
from bpy.types import Mesh, Object

type Items[T] = bpy.types.bpy_prop_collection[T]  # only as a `type`: Blender's own class takes no [T]


def must[T](value: T | None) -> T:
    """For things Blender could leave empty, but that are always there at this point."""
    assert value is not None
    return value


def mesh_of(ob: Object) -> Mesh:
    assert isinstance(ob.data, Mesh)
    return ob.data


def by_name[T](items: Items[T], name: str) -> T | None:
    """items.get(name), for which the stubs give the type of something that is never found."""
    return items.get(name)
