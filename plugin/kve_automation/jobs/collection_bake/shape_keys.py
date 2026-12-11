"""Shape keys through what a bake does to a mesh: applying its modifiers, and joining it with others."""

from dataclasses import dataclass
from typing import Self

import bpy
from bpy.types import Context, Mesh, Object

from ...shared.arrays import read, write
from ...shared.data import by_name, mesh_of, must
from .names import temp
from .report import report
from .settings import settings


def evaluated_mesh(context: Context, ob: Object) -> Mesh:
    must(context.view_layer).update()
    depsgraph = context.evaluated_depsgraph_get()
    return temp(
        bpy.data.meshes.new_from_object(ob.evaluated_get(depsgraph), preserve_all_data_layers=True, depsgraph=depsgraph)
    )


@dataclass
class KeySettings:
    """What is set on a shape key. The interpolation only matters for keys that play as a sequence."""

    value: float
    slider_min: float
    slider_max: float
    mute: bool
    lock_shape: bool
    vertex_group: str
    relative_to: str  # another shape key, "" = the first one, the basis

    def looks_like(self, other: Self) -> bool:
        """Whether both give the same shape, which a lock does not change."""
        numbers = (self.value, self.slider_min, self.slider_max), (other.value, other.slider_min, other.slider_max)
        return (
            all(abs(a - b) <= 0.0005 for a, b in zip(*numbers))  # Blender shows three decimals
            and self.mute == other.mute
            and self.vertex_group == other.vertex_group
            and self.relative_to == other.relative_to
        )


def get_key_settings(ob: Object) -> dict[str, KeySettings]:
    keys = mesh_of(ob).shape_keys
    if not keys:
        return {}
    return {
        key.name: KeySettings(
            key.value,
            key.slider_min,
            key.slider_max,
            key.mute,
            key.lock_shape,
            key.vertex_group,
            "" if key.relative_key == keys.reference_key else must(key.relative_key).name,
        )
        for key in keys.key_blocks
    }


def set_key_settings(ob: Object, key_settings: dict[str, KeySettings]) -> None:
    """Put the settings back on shape keys that a modifier or a join made anew."""
    keys = mesh_of(ob).shape_keys
    if not keys:
        return
    for key in keys.key_blocks:
        wanted = key_settings[key.name]
        # Blender cuts the value to the range, and each end of the range to the other one. A new key has
        # 0 to 1, so start from the widest range that Blender allows.
        key.slider_min, key.slider_max = -10, 10
        key.value, key.slider_min, key.slider_max = wanted.value, wanted.slider_min, wanted.slider_max
        key.mute, key.lock_shape, key.vertex_group = wanted.mute, wanted.lock_shape, wanted.vertex_group
        relative = by_name(keys.key_blocks, wanted.relative_to)
        if relative:  # otherwise it is on the basis already
            key.relative_key = relative


def apply_modifiers(context: Context, ob: Object, name: str, can_play: bool) -> None:
    """Apply modifiers (and keep shape keys when possible). can_play = shape keys that play as a sequence can stay."""
    keys = mesh_of(ob).shape_keys
    has_modifiers = any(m.show_viewport for m in ob.modifiers)
    keep_keys = settings.keep_shape_keys
    if keys and keep_keys and not keys.use_relative and (has_modifiers or not can_play):
        keep_keys = False
        report.warn(
            f'The shape keys of "{name}" play as a sequence, which gets lost when modifiers are applied or meshes '
            "are joined. The current shape was frozen in. Tick Relative first if you want to keep the keys."
        )
    if keys and keep_keys:
        if keys.animation_data:
            report.warn(
                f'The shape keys of "{name}" are animated or driven. The shapes are kept, '
                "but the animation and drivers may need to be added again."
            )
        if ob.show_only_shape_key and ob.active_shape_key:
            report.warn(
                f'"{name}" only shows its shape key "{ob.active_shape_key.name}". The result shows all of them, each at '
                "its value. Turn off Solo Active Shape Key first to see how that looks."
            )
        if not has_modifiers:
            ob.modifiers.clear()
            return
        # Look at one key at a time through the modifiers, then rebuild the keys on the result.
        key_settings = get_key_settings(ob)
        pinned, active = ob.show_only_shape_key, ob.active_shape_key_index
        ob.show_only_shape_key = True
        shapes: list[tuple[str, Mesh]] = []
        for index, key in enumerate(keys.key_blocks):
            ob.active_shape_key_index = index
            key.mute, key.vertex_group = False, ""  # the whole shape: the result mutes and weights it again
            shapes.append((key.name, evaluated_mesh(context, ob)))
        ob.show_only_shape_key, ob.active_shape_key_index = pinned, active
        coordinates = [read(mesh.vertices, "co", 3) for _, mesh in shapes]
        ob.modifiers.clear()
        ob.data = shapes[0][1]
        for (key_name, _), co in zip(shapes, coordinates):
            if len(co) != len(coordinates[0]):
                report.warn(
                    f'Shape key "{key_name}" of "{name}" was lost: a modifier gives it a different number of vertices.'
                )
                continue
            write(ob.shape_key_add(name=key_name, from_mix=False).data, "co", co)
        set_key_settings(ob, key_settings)
        for _, mesh in shapes[1:]:
            bpy.data.meshes.remove(mesh)
    elif keys or has_modifiers:
        mesh = evaluated_mesh(context, ob)
        ob.modifiers.clear()
        ob.data = mesh
    else:
        ob.modifiers.clear()


def joined_key_settings(objects: list[Object]) -> dict[str, KeySettings]:
    """Joining makes one shape key of all those with the same name. It is set as on the first mesh that has it."""
    first: dict[str, tuple[str, KeySettings]] = {}
    for ob in objects:
        for index, (name, key_settings) in enumerate(get_key_settings(ob).items()):
            mesh_name, used = first.setdefault(name, (ob["source_name"], key_settings))
            if index and not key_settings.looks_like(used):  # 0 = the basis, which always looks the same
                report.warn(
                    f'The shape key "{name}" is not set the same on every mesh that has it. The result has '
                    f'one key for all of them, set as on "{mesh_name}". Give them the same settings '
                    "first if you want another."
                )
    return {name: key_settings for name, (_, key_settings) in first.items()}
