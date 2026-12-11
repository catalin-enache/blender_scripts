"""The result: the merged mesh made clean, attached as the originals were, and the previous result deleted."""

from typing import cast

import bpy
import numpy as np
from bpy.types import Collection, Image, Material, Mesh, NodeTree, Object

from ...shared.arrays import write
from ...shared.data import mesh_of
from ...shared.nodes import tree_of
from .clone_objects import Rig
from .names import BAKED_UV, DIRECTX, OWN_ATTRIBUTES, TAG_RESULT
from .report import report
from .settings import settings


def delete_result(collection: Collection, result_name: str, new_images: list[Image]) -> None:
    """Delete the previous result, but not copies of it that the user kept. A normal map's DirectX copy goes with its
    OpenGL map, unless a material uses it, and stays with an OpenGL map that a copy uses."""
    old = next((ob for ob in collection.objects if ob.name == result_name and ob.get(TAG_RESULT)), None)
    if old is None:
        return
    mesh = mesh_of(old)
    materials = {mat for mat in mesh.materials if mat and mat.get(TAG_RESULT)}  # once, if two slots hold one
    images = {
        node.image
        for mat in materials
        for node in tree_of(mat).nodes
        if isinstance(node, bpy.types.ShaderNodeTexImage) and node.image and node.image.get(TAG_RESULT)
    }
    bpy.data.objects.remove(old)
    if not mesh.users:
        bpy.data.meshes.remove(mesh)
    for mat in materials:
        if not mat.users:
            bpy.data.materials.remove(mat)
    stale = {image for image in images if not used(image)}  # a copy the user kept still needs the others
    stale |= {directx for image in stale if isinstance(directx := image.get(DIRECTX), Image) and not used(directx)}
    # decided before any is removed: user_map on a removed image crashed Blender (measured 2026-12-08 in Blender 5.3.0)
    for image in stale:
        new = next((n for n in new_images if image.name == f"{result_name}_{n['cb_ending']}"), None)
        if new:
            image.user_remap(new)  # an open Image Editor now shows the new texture
        bpy.data.images.remove(image)


def used(image: Image) -> bool:
    """Whether a material uses the image."""
    return any(isinstance(user, (Material, NodeTree)) for user in bpy.data.user_map(subset=[image])[image])


def clean_mesh(mesh: Mesh, material: Material) -> None:
    """Leave only the new material and the new UVs on the merged mesh."""
    mesh.materials.clear()
    mesh.materials.append(material)
    write(mesh.polygons, "material_index", np.zeros(len(mesh.polygons), dtype=np.int32))
    for name in [l.name for l in mesh.uv_layers if l.name != BAKED_UV]:
        mesh.uv_layers.remove(mesh.uv_layers[name])
    mesh.uv_layers[BAKED_UV].name = settings.uv_name
    mesh.uv_layers[settings.uv_name].active_render = True
    mesh.uv_layers.active = mesh.uv_layers[settings.uv_name]
    for name in OWN_ATTRIBUTES:
        mesh.attributes.remove(mesh.attributes[name])
    mesh.update()


def attach(result: Object, rig: Rig) -> None:
    """Connect the result to the armature, or to the parent that the originals had."""
    if settings.keep_armature and rig.armatures:
        if len(rig.armatures) > 1:
            report.warn(
                "The meshes use more than one armature: "
                + ", ".join(a.name for a in rig.armatures)
                + ". The result is connected to all."
            )
        for armature in rig.armatures:
            modifier = result.modifiers.new(armature.name, "ARMATURE")
            cast(bpy.types.ArmatureModifier, modifier).object = armature
    parent = rig.armatures[0] if settings.keep_armature and rig.armatures else rig.parent
    if parent:
        result.parent = parent
        result.matrix_parent_inverse = parent.matrix_world.inverted_safe()
