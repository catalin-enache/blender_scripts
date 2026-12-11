"""The names and tags that a bake gives what it adds to the file. A tag tells the bake's own data from the user's, and
what it made for a while only, which it deletes at the end."""

from collections.abc import Iterator
from typing import Protocol

import bpy
from bpy.types import ID

TAG_TEMP = "collection_bake_temp"  # working data, deleted at the end
TAG_RESULT = "collection_bake_result"  # marks a finished result, with the name of its collection
# An OpenGL normal map's DirectX copy, which no material uses. The OpenGL map holds it, which keeps it in the .blend:
# Blender saves no data that nothing uses, and counts this as a use (measured 2026-12-08 in Blender 5.3.0)
DIRECTX = "collection_bake_directx"
# While working there are two UV maps: the textures are read from SOURCE_UV and baked into BAKED_UV.
# At the end SOURCE_UV is deleted and BAKED_UV is renamed to settings.uv_name.
SOURCE_UV = "cb_uv_source"
BAKED_UV = "cb_uv_baked"
ATTR_GENERATED = "cb_generated"
ATTR_OBJECT = "cb_object"
ATTR_NORMAL = "cb_normal"
ATTR_BOOST = "cb_boost"
OWN_ATTRIBUTES = (ATTR_GENERATED, ATTR_OBJECT, ATTR_NORMAL, ATTR_BOOST)


class DataList[T: ID](Protocol):
    """A list of `bpy.data` that deletes its data-blocks, such as `bpy.data.objects`."""

    def __iter__(self) -> Iterator[T]: ...

    def remove(self, item: T, /) -> None: ...


def temp[T: ID](id_block: T) -> T:
    id_block[TAG_TEMP] = True
    return id_block


def delete_temporary() -> None:
    """Deletes the objects, meshes, materials, node groups and images tagged as temporary."""
    delete_tagged(bpy.data.objects)
    delete_tagged(bpy.data.meshes)
    delete_tagged(bpy.data.materials)
    delete_tagged(bpy.data.node_groups)
    delete_tagged(bpy.data.images)


def delete_tagged[T: ID](data: DataList[T]) -> None:
    """Deletes the data-blocks of the list that are tagged as temporary, and not linked from a library."""
    for item in [i for i in data if i.library is None and i.get(TAG_TEMP)]:
        data.remove(item)
