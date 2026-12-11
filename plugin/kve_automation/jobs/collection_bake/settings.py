"""The settings of a bake: the job's properties on the Scene, which the .blend saves, and what a bake reads of them.

A bake reads the properties once, as it starts, into `settings` (`load`): it then works in a scene of its own.
"""

import functools
import math
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Literal, Protocol, TypedDict, TypeIs, cast

import bpy
from bpy.props import (
    BoolProperty,
    CollectionProperty,
    EnumProperty,
    FloatProperty,
    IntProperty,
    PointerProperty,
    StringProperty,
)
from bpy.types import Context, Depsgraph, Object, PropertyGroup, Scene, bpy_prop_collection_idprop

from ...shared.resets import SettingsGroup, Value

type IfResultExists = Literal["STOP", "REPLACE"]
type TextureSize = Literal["512", "1024", "2048", "4096"]
type PaddingType = Literal["EXTEND", "ADJACENT_FACES"]
type FileFormat = Literal["PNG", "JPEG"]
type BitDepth = Literal["8", "16"]  # as the dropdown holds it
type MapKind = Literal["color", "data", "normal"]
type UvMethod = Literal["REPACK", "SMART"]
type PackShape = Literal["CONCAVE", "CONVEX", "AABB"]
type EnumItem = tuple[str, str, str, int]  # a value of a dropdown: its identifier, name, description and number

BIT_DEPTHS = [
    ("8", "8", "8 bits per channel"),
    ("16", "16", "Smoother gradients, bigger files"),
]
PNG = ("PNG", "PNG", "Lossless, at 8 or 16 bit")


class TableTexts(TypedDict):
    """The label and the description of a table."""

    name: str
    description: str


# The label and the description of each table, which its property and the tooltip of its Add's menu show (`add_menu`
# in panel.py). Python makes the menus' classes before Blender registers the properties, whose labels and descriptions
# Blender gives only once registered (measured 2026-12-08 in Blender 5.3.0)
TABLE_TEXTS: dict["TableName", TableTexts] = {
    "texture_names": {
        "name": "Texture Names",
        "description": "The end of each texture's file name, by map. A map not listed ends with its name without "
        "spaces. Each map needs an ending of its own, capitals aside. A normal map's two files end with _GL and _DX "
        "after it",
    },
    "bit_depth_per_map": {
        "name": "Bit Depth per Map",
        "description": "Exceptions to the bit depth of the data maps, for some of them only. Colour and normal maps "
        "each have the Bit Depth of their kind",
    },
    "detail_boost": {
        "name": "Detail Boost",
        "description": "Meshes of the collection that deserve more or less detail than the rest, such as Head 2 or "
        "Sole 0.5",
    },
}
# A translation context that holds no translations, for the dropdowns of maps: Blender then shows the maps' names as
# they are, as the bake writes them. In the default context, a French Blender showed Base Color as Couleur de base
# (measured 2026-12-08 in Blender 5.3.0)
UNTRANSLATED = "kve_automation_names"


class KVE_PG_map_name(PropertyGroup):
    """A row of a list of maps: its `name` is the map's, as an input of the Principled BSDF is called, or Emission."""


def row_maps(row: "MapRow", _context: Context | None) -> list[EnumItem]:
    """The values of a row's dropdown of maps: its own map, and those its table can take that no other row has."""
    table: MapTable = "texture_names" if isinstance(row, KVE_PG_texture_name) else "bit_depth_per_map"
    free = lacked(properties(cast(Scene, row.id_data)), table)
    return map_items(tuple(name for name in MAPS if name == row.name or name in free))


def get_row_map(row: "MapRow") -> int:
    """The number of a row's map in its dropdown: its place in `MAPS`, or -1 for a name that is no map's."""
    return MAPS.index(row.name) if row.name in MAPS else -1


def set_row_map(row: "MapRow", number: int) -> None:
    """Gives a row the map picked in its dropdown. A row of Texture Names that ends with its map's name without spaces
    takes the new map's: an ending typed stays. A map that the dropdown doesn't offer leaves the row as it is."""
    # Blender's Reset to Default Value gives the dropdown's default, 0, unchecked (read in Blender 5.3.1's source)
    if not any(identifier == MAPS[number] for identifier, *_ in row_maps(row, None)):
        return
    if isinstance(row, KVE_PG_texture_name) and row.ending == default_ending(row.name):
        row.ending = default_ending(MAPS[number])
    row.name = MAPS[number]


class KVE_PG_texture_name(PropertyGroup):
    """A row of the texture names: its `name` is the map's, which its dropdown `map` shows, and its ending the end of
    its texture's file name."""

    if TYPE_CHECKING:
        map: str
        ending: str
    else:
        map: EnumProperty(
            name="Map",
            description="The map that this row names",
            items=row_maps,
            get=get_row_map,
            set=set_row_map,
            translation_context=UNTRANSLATED,
        )
        ending: StringProperty(
            name="Ending",
            description="The end of the file name of the map's texture. A normal map's two files end with _GL and _DX "
            "after it",
        )


class KVE_PG_map_bit_depth(PropertyGroup):
    """A row of the bit depth per map: its `name` is the map's, which its dropdown `map` shows, with the bit depth of
    its texture."""

    if TYPE_CHECKING:
        map: str
        bit_depth: BitDepth
    else:
        map: EnumProperty(
            name="Map",
            description="The map that this row gives a bit depth",
            items=row_maps,
            get=get_row_map,
            set=set_row_map,
            translation_context=UNTRANSLATED,
        )
        bit_depth: EnumProperty(
            name="Bit Depth", description="The bit depth of the map's texture", items=BIT_DEPTHS, default="16"
        )


# A row of a table of maps, whose map is a dropdown
type MapRow = KVE_PG_texture_name | KVE_PG_map_bit_depth


@dataclass
class Listed:
    """The meshes that the field of a row of Detail Boost can take, by their `session_uid`, which no other object of the
    session has, and the row they were found for, by its `as_pointer()`. None has them found again at the next ask
    (`forget_listed`)."""

    uids: set[int] = field(default_factory=set)
    row: int | None = None


LISTED = Listed()


def poll_row_mesh(row: "KVE_PG_mesh_boost", ob: Object) -> bool:
    """Whether the field of a row of Detail Boost takes an object: a mesh that the bake takes from the collection the
    Bake button names, and that no other row has.

    - The field's list asks it for each object of the file in turn, from the first, as the list opens and at each letter
      typed. A redraw doesn't ask it (measured 2026-12-08 in Blender 5.3.0, in a window).
    - Blender's eyedropper asks it about the one object it picks, and empties the row on a refusal (measured 2026-12-08
      in Blender 5.3.0, in a window).

    Finding the meshes walks the collection: about 2.5 ms at 2000 meshes, where a list's 1999 other asks take about
    1 ms together (measured 2026-12-08 in Blender 5.3.0). So the meshes are found again for each list, at its first
    object, and for an object asked alone when they are for another row, or something changed since
    (`forget_listed`)."""
    if ob == bpy.data.objects[0] or LISTED.row != row.as_pointer():
        from .source import boost_meshes  # here, as source.py imports this module: a cycle at the top

        group = properties(cast(Scene, row.id_data))
        LISTED.uids = {mesh.session_uid for mesh in boost_meshes(bpy.context, group, row)}
        LISTED.row = row.as_pointer()
    return ob.session_uid in LISTED.uids


class Persistent(Protocol):
    """`bpy.app.handlers.persistent`, which the stubs leave untyped: it marks a handler to keep as a file loads, and
    returns it."""

    def __call__[T](self, handler: T, /) -> T: ...


@cast(Persistent, bpy.app.handlers.persistent)
def forget_listed(
    _scene_or_owner: "Scene | KVE_PG_mesh_boost | None" = None,
    _depsgraph_or_context: Depsgraph | Context | None = None,
) -> None:
    """Has the meshes that a row's field can take found again at the next ask. It runs:

    - as a handler of `depsgraph_update_post`, after the scene changed. A change of an object's hiding, of its
      collections, of a collection's tick in the Outliner, of a collection's hiding or of the collection picked calls
      it, from Python too. Each of the eye, the monitor and the camera of an object or of a collection does. A change of
      the job's settings doesn't (all measured 2026-12-08 in Blender 5.3.0). `persistent` keeps the handler as a file
      loads;
    - as the update of a row's field, whose mesh another row's field can then take or no longer take;
    - after a change of a table's rows.

    Blender takes a handler or an update only with two arguments: `*args` refused an update as taking none (measured
    2026-12-08 in Blender 5.3.0)."""
    LISTED.row = None


class KVE_PG_mesh_boost(PropertyGroup):
    """A row of the detail boost: its mesh, which it holds itself, so that a rename changes nothing in it, and its
    boost."""

    if TYPE_CHECKING:
        mesh: Object | None
        boost: float
    else:
        # A field of objects: a click lists those that `poll_row_mesh` passes, and typing narrows the list. Enter on a
        # text that the list lacks leaves the row as it was. The field's X empties the row, and so does Backspace over
        # the field: each runs the field's update. A mesh deleted with the 3D viewport's X or Delete key, or with the
        # Outliner's Delete Hierarchy, stays in the file, in no collection, as the row still holds it. Delete Globally,
        # and the Outliner's Delete, X or Delete key, remove the mesh from the file, which empties the row (all measured
        # 2026-12-08 in Blender 5.3.0, in a window)
        mesh: PointerProperty(
            type=Object,
            name="Mesh",
            description="The mesh that this row boosts, picked from the meshes that the bake takes and that no other "
            "row has. A row of any other mesh stops the bake. Typing narrows the list",
            poll=poll_row_mesh,
            update=forget_listed,
        )
        boost: FloatProperty(
            name="Boost",
            description="2 is twice as sharp, which costs 4 times the UV space, so the rest gets less. 1 is normal",
            default=1.0,
            min=0.05,
            max=20.0,
        )


# The sizes that Texture Size offers, each with the UV Padding it suggests: a border of 16 px up to 2048, and of 24 px
# at 4096, for the small mipmaps of far views
TEXTURE_SIZES = {512: 0.032, 1024: 0.016, 2048: 0.008, 4096: 0.006}


def set_texture_size(group: "KVE_PG_collection_bake", number: int, stored: int, _is_set: bool) -> int:
    """Texture Size as it is set: the number of its item, which is its size. When the size changes, UV Padding takes the
    size's suggestion, as `set_color_file_format` resets the colour maps' options."""
    if number != stored:
        group.uv_padding = TEXTURE_SIZES[number]
    return number


def set_color_file_format(group: "KVE_PG_collection_bake", number: int, stored: int, _is_set: bool) -> int:
    """Colour Maps' format as it is set, the number of its item. When it changes, the colour maps' options take their
    defaults, which are those of either format: a bit depth of 8, as a colour PNG starts at 8 and a JPEG has no other,
    and JPEG's quality of 90.

    Blender calls it on every set, the same value included, with the number stored, the default's while unset. An update
    would not know the format it replaces (both measured 2026-12-08 in Blender 5.3.0)."""
    if number != stored:
        for name in ("color_bit_depth", "color_quality"):
            group.property_unset(name)
    return number


class KVE_PG_collection_bake(SettingsGroup):
    """The job's properties on the Scene: the settings of a bake. What the plugin's resets don't know is the job's own
    (`SettingsGroup`): Always Bake's default row, `DEFAULT_ALWAYS_BAKE`, and UV Padding's default, which depends on
    Texture Size."""

    job_name = "Collection Bake"

    if TYPE_CHECKING:
        suffix: str
        suffix_in_file_names: bool
        if_result_exists: IfResultExists
        hide_originals: bool
        texture_size: TextureSize
        bake_padding_auto: bool
        bake_padding_px: int
        bake_padding_type: PaddingType
        samples: int
        color_file_format: FileFormat
        color_bit_depth: BitDepth
        color_quality: int
        data_file_format: Literal["PNG"]
        data_bit_depth: BitDepth
        normal_file_format: Literal["PNG"]
        normal_bit_depth: BitDepth
        bit_depth_per_map: bpy_prop_collection_idprop[KVE_PG_map_bit_depth]
        output_folder: str
        pack_into_blend: bool
        always_bake: bpy_prop_collection_idprop[KVE_PG_map_name]
        never_bake: bpy_prop_collection_idprop[KVE_PG_map_name]
        texture_names: bpy_prop_collection_idprop[KVE_PG_texture_name]
        uv_padding: float
        min_uv_fill: float
        uv_name: str
        uv_method: UvMethod
        even_detail: bool
        detail_boost: bpy_prop_collection_idprop[KVE_PG_mesh_boost]
        rotate_islands: bool
        pack_shape: PackShape
        smart_uv_angle: float  # in radians, as Blender keeps an angle
        fix_overlaps: bool
        apply_modifiers: bool
        keep_shape_keys: bool
        keep_armature: bool
    else:
        # Result
        suffix: StringProperty(
            name="Suffix", description="Added to the collection's name, to name the result", default="_baked"
        )
        suffix_in_file_names: BoolProperty(
            name="Suffix in File Names",
            description="Name the texture files after the result, such as Hero_baked_BaseColor.png. Off names them "
            "after the collection, such as Hero_BaseColor.png, as exported textures often are. A file of that name in "
            "the Output Folder is then overwritten with If Result Exists at Replace, and stops the bake at Stop. The "
            "textures in Blender keep the suffix either way",
            default=True,
        )
        if_result_exists: EnumProperty(
            name="If Result Exists",
            description="What to do when the result or its texture files are already there",
            items=[
                ("STOP", "Stop", "Do nothing"),
                (
                    "REPLACE",
                    "Replace",
                    "Delete the previous result, overwrite its files and bake again. A file it saved in another format, "
                    "such as a PNG where a JPEG is now saved, stays: delete it by hand",
                ),
            ],
            default="REPLACE",
        )
        hide_originals: BoolProperty(
            name="Hide Originals",
            description="Hide the original collection, which sits in the same place as the result",
            default=True,
        )
        # Textures
        # Each size is numbered by its pixels, the number that `set_texture_size` takes
        texture_size: EnumProperty(
            name="Texture Size",
            description="The width and height of the textures, in pixels. Picking a size sets UV Padding to the one "
            "it suggests",
            items=[(str(size), str(size), "%d by %d pixels" % (size, size), size) for size in TEXTURE_SIZES],
            default="2048",
            set_transform=set_texture_size,
        )
        bake_padding_auto: BoolProperty(
            name="Auto Bake Padding",
            description="Bleed colour around each island as wide as the UV padding: 16 px at 2048",
            default=True,
        )
        bake_padding_px: IntProperty(
            name="Bake Padding",
            description="Colour bled around each island, in pixels, when Auto Bake Padding is off",
            default=16,
            min=0,  # the bake bakes a negative padding as 0 (measured 2026-12-08 in Blender 5.3.0)
        )
        bake_padding_type: EnumProperty(
            name="Bake Padding Type",
            description="The colour bled around each island. The normal map gets the island's own with both",
            items=[
                ("EXTEND", "Extend", "Bleed the island's own colours outwards"),
                (
                    "ADJACENT_FACES",
                    "Adjacent Faces",
                    "Across a UV seam, use the colours of the faces on the other side. Try it when you can see the "
                    "seams",
                ),
            ],
            default="EXTEND",
        )
        samples: IntProperty(
            name="Samples",
            description="More gives smoother edges between colours, and is slower",
            default=16,
            min=1,
        )
        # The file formats, by kind of map (`map_kind`), each with its options after it. Their labels don't repeat the
        # kind, or they would be cut in the sidebar at its usual width. Only colour maps have a choice of format: the
        # formats of the others show, disabled, as the panel shows any option with a single value
        color_file_format: EnumProperty(
            name="Colour Maps",
            description="The file format of the colour maps: Base Color, Emission and the other colour inputs",
            items=[PNG, ("JPEG", "JPEG", "Smaller files that lose a little detail. Always 8 bit")],
            default="PNG",
            set_transform=set_color_file_format,
        )
        color_bit_depth: EnumProperty(
            name="Bit Depth",
            description="The bit depth of the colour maps saved as PNG. JPEG is always 8 bit",
            items=BIT_DEPTHS,
            default="8",
        )
        color_quality: IntProperty(
            name="JPEG Quality",
            description="The quality of the colour maps saved as JPEG: more keeps more detail, in bigger files",
            default=90,
            min=10,  # Image.save writes a quality from 0 to 9 at 90 (measured 2026-12-08 in Blender 5.3.0)
            max=100,
            subtype="PERCENTAGE",
        )
        data_file_format: EnumProperty(
            name="Data Maps",
            description="The file format of the maps of numbers, such as Roughness, Metallic and Alpha: always PNG",
            items=[PNG],
            default="PNG",
        )
        data_bit_depth: EnumProperty(
            name="Bit Depth", description="The bit depth of the maps of numbers", items=BIT_DEPTHS, default="8"
        )
        normal_file_format: EnumProperty(
            name="Normal Maps",
            description="The file format of the normal maps, Normal and Coat Normal: always PNG. Each is saved twice: "
            "OpenGL's, which the result uses, ends with _GL, and DirectX's, for Unreal, ends with _DX",
            items=[PNG],
            default="PNG",
        )
        normal_bit_depth: EnumProperty(
            name="Bit Depth",
            description="The bit depth of the normal maps. 16 keeps smooth surfaces free of steps",
            items=BIT_DEPTHS,
            default="16",
        )
        bit_depth_per_map: CollectionProperty(type=KVE_PG_map_bit_depth, **TABLE_TEXTS["bit_depth_per_map"])
        output_folder: StringProperty(
            name="Output Folder",
            description="Where the textures go. // is the folder of the .blend",
            default="//baked_textures",
            # a folder that the panel shows with the plugin's folder button, which picks it (`shared/folder.py`)
            subtype="DIR_PATH",
            options={"PATH_SUPPORTS_BLEND_RELATIVE"},
        )
        pack_into_blend: BoolProperty(
            name="Pack into .blend", description="Also store the textures inside the .blend", default=False
        )
        # Which maps. A map is baked when at least one material has a texture on that input, or when the materials use
        # different flat values. If they all share one flat value, that value is typed into the new material
        always_bake: CollectionProperty(
            type=KVE_PG_map_name,
            name="Always Bake",
            description="Bake these maps even when all the materials share one flat value",
        )
        never_bake: CollectionProperty(
            type=KVE_PG_map_name,
            name="Never Bake",
            description="Never bake these maps: the value of the biggest material is used. For a game engine you may "
            "want IOR and Specular IOR Level",
        )
        texture_names: CollectionProperty(type=KVE_PG_texture_name, **TABLE_TEXTS["texture_names"])
        # UVs
        uv_padding: FloatProperty(
            name="UV Padding",
            description="Free border around each island, as a fraction of the texture: 0.008 is 0.8 %, 16 px at "
            "2048, so 32 px between two islands. Picking a Texture Size sets it to 16 px up to 2048, and to 24 px at "
            "4096",
            default=TEXTURE_SIZES[2048],
            min=0.0,
            max=0.2,
            precision=3,
        )
        min_uv_fill: FloatProperty(
            name="Min UV Fill",
            description="With very many small islands the padding eats the whole texture. If the islands fill less "
            "than this (0.35 is 35 %), the padding is halved until they fit better. 0 never changes the UV padding",
            default=0.35,
            min=0.0,
            max=1.0,
        )
        uv_name: StringProperty(
            name="UV Name", description="The result's only UV map: the repacked UVs", default="UVMap"
        )
        uv_method: EnumProperty(
            name="UV Method",
            description="What becomes of the islands",
            items=[("REPACK", "Repack", "Keep your islands"), ("SMART", "Smart", "Throw them away and unwrap again")],
            default="REPACK",
        )
        even_detail: BoolProperty(
            name="Even Detail",
            description="The same texel density everywhere: a big body gets a lot of UV space, small sandals get "
            "little. Off keeps the proportions of the old UVs",
            default=True,
        )
        detail_boost: CollectionProperty(type=KVE_PG_mesh_boost, **TABLE_TEXTS["detail_boost"])
        rotate_islands: BoolProperty(
            name="Rotate Islands",
            description="Turn islands when that packs them tighter. Off keeps their angle",
            default=True,
        )
        pack_shape: EnumProperty(
            name="Pack Shape",
            description="The shape the islands are packed by",
            items=[
                ("CONCAVE", "Concave", "Tightest"),
                ("CONVEX", "Convex", "Faster"),
                ("AABB", "Bounding Box", "Fastest"),
            ],
            default="CONCAVE",
        )
        smart_uv_angle: FloatProperty(
            name="Smart UV Angle",
            description="For Smart, and for parts that have no usable UVs",
            default=math.radians(66.0),
            # Smart UV Project takes an angle from 0 to 90 degrees, and unwraps with one outside them as with the
            # nearer limit (measured 2026-12-08 in Blender 5.3.0)
            min=0.0,
            max=math.radians(90.0),
            subtype="ANGLE",
        )
        fix_overlaps: BoolProperty(
            name="Fix Overlaps",
            description="Separate mirrored or stacked UVs, which cannot be baked",
            default=True,
        )
        # What the Meshes Keep
        apply_modifiers: BoolProperty(
            name="Apply Modifiers",
            description="Apply the modifiers as seen in the viewport. Off drops them",
            default=True,
        )
        keep_shape_keys: BoolProperty(
            name="Keep Shape Keys", description="Keep the shape keys. Off freezes the current shape in", default=True
        )
        keep_armature: BoolProperty(
            name="Keep Armature", description="Connect the result to the same armature", default=True
        )

    def default(self, name: str) -> Value:
        """The default of a setting that holds one value. UV Padding's is the one Texture Size suggests
        (`TEXTURE_SIZES`)."""
        if name == "uv_padding":
            return TEXTURE_SIZES[int(self.texture_size)]
        return super().default(name)

    def default_rows(self, name: str) -> list[str]:
        """The names of the rows that a list or a table has by default: Base Color in Always Bake, and none in the
        others."""
        return list(DEFAULT_ALWAYS_BAKE) if name == "always_bake" else []


# The maps a setting can name: the inputs of the Principled BSDF, but for those that are no map, and Emission, which is
# Emission Color times Emission Strength. Some inputs are hidden by a dropdown of the node. A test checks the list against
# the inputs of Blender 5.3's node
MAPS = [
    "Base Color",
    "Metallic",
    "Roughness",
    "IOR",
    "Alpha",
    "Thin Wall",
    "Normal",
    "Diffuse Roughness",
    "Subsurface Weight",
    "Subsurface Radius",
    "Subsurface Scale",
    "Subsurface IOR",
    "Subsurface Anisotropy",
    "Specular IOR Level",
    "Specular Tint",
    "Anisotropic",
    "Anisotropic Rotation",
    "Transmission Weight",
    "Transmission Dispersion Scale",
    "Transmission Dispersion Abbe Number",
    "Coat Weight",
    "Coat Roughness",
    "Coat IOR",
    "Coat Tint",
    "Coat Normal",
    "Sheen Weight",
    "Sheen Roughness",
    "Sheen Tint",
    "Thin Film Thickness",
    "Thin Film IOR",
    "Emission",
]
# The maps of two kinds, by the input of the Principled BSDF they bake: a colour, or a normal. The maps of the third kind,
# data, are the others (`map_kind`). A test checks the lists against the inputs of Blender 5.3's node
COLOR_MAPS = ["Base Color", "Specular Tint", "Coat Tint", "Sheen Tint", "Emission"]
NORMAL_MAPS = ["Normal", "Coat Normal"]

# The settings that hold rows: two lists to tick, whose rows are names only, and three tables, each with the property of
# its rows' values. Two tables are of maps, each row's in a dropdown
type TickList = Literal["always_bake", "never_bake"]
type MapTable = Literal["texture_names", "bit_depth_per_map"]
type TableName = MapTable | Literal["detail_boost"]
type Rows = TickList | TableName
# A row of one of them: of a list to tick, of Texture Names, of Bit Depth per Map or of Detail Boost
type SettingRow = KVE_PG_map_name | KVE_PG_texture_name | KVE_PG_map_bit_depth | KVE_PG_mesh_boost
TICK_LISTS: tuple[TickList, ...] = ("always_bake", "never_bake")
COLUMNS: dict[TableName, str] = {"texture_names": "ending", "bit_depth_per_map": "bit_depth", "detail_boost": "boost"}

# The default row of Always Bake, the only setting with a row by default, which it holds until it changes
DEFAULT_ALWAYS_BAKE = ["Base Color"]


def map_kind(map_name: str) -> MapKind:
    """The kind of a map, whose file format it is saved in: a colour, a normal, or data, every other map."""
    return "color" if map_name in COLOR_MAPS else "normal" if map_name in NORMAL_MAPS else "data"


class FileFormats(Protocol):
    """The file format of each kind of map, which the properties hold, and a bake's `settings` too."""

    @property
    def color_file_format(self) -> FileFormat: ...

    @property
    def data_file_format(self) -> Literal["PNG"]: ...

    @property
    def normal_file_format(self) -> Literal["PNG"]: ...


def file_format(formats: FileFormats, map_name: str) -> FileFormat:
    """The file format of a map's texture: its kind's, in the properties or in a bake's `settings`."""
    return {
        "color": formats.color_file_format,
        "data": formats.data_file_format,
        "normal": formats.normal_file_format,
    }[map_kind(map_name)]


# The cache keeps the values of each dropdown of maps: Python must keep the values that a dropdown's function returns, or
# Blender can show garbage or crash (Blender's docs of EnumProperty)
@functools.cache
def map_items(names: tuple[str, ...]) -> list[EnumItem]:
    """The values of a dropdown of maps, each numbered by its place in `MAPS`."""
    return [(name, name, "", MAPS.index(name)) for name in names]


def table_maps(table: MapTable) -> list[str]:
    """The maps a table of maps can take: every map in Texture Names, and the data maps in Bit Depth per Map."""
    return [name for name in MAPS if map_kind(name) == "data"] if table == "bit_depth_per_map" else MAPS


def lacked(group: "KVE_PG_collection_bake", table: MapTable) -> list[str]:
    """The maps a table of maps can take and lacks: those its Add offers."""
    listed = {row.name for row in rows_of(group, table)}
    return [name for name in table_maps(table) if name not in listed]


def is_tick_list(name: str) -> TypeIs[TickList]:
    return name in TICK_LISTS


def is_table(name: str) -> TypeIs[TableName]:
    return name in COLUMNS


# The groups of properties, each after the groups of the rows of its tables, as Blender registers them
GROUPS = [KVE_PG_map_name, KVE_PG_texture_name, KVE_PG_map_bit_depth, KVE_PG_mesh_boost, KVE_PG_collection_bake]

# The Scene's property that holds the job's properties, `WithProperties.kve_collection_bake`
PROPERTIES = "kve_collection_bake"


class WithProperties(Protocol):
    """The Scene, with the job's properties, which the stubs don't know."""

    kve_collection_bake: KVE_PG_collection_bake


def properties(scene: Scene) -> KVE_PG_collection_bake:
    """The job's properties on a scene."""
    return cast(WithProperties, scene).kve_collection_bake


def label(name: str, value: str = "") -> str:
    """The label of one of the job's properties, as the panel shows it, or the label of one of its values."""
    prop = KVE_PG_collection_bake.bl_rna.properties[name]
    return cast(bpy.types.EnumProperty, prop).enum_items[value].name if value else prop.name


def description(name: str) -> str:
    """The description of one of the job's properties: what its tooltip says."""
    return KVE_PG_collection_bake.bl_rna.properties[name].description


class Settings:
    """What a bake reads of the properties: one value per setting, as the script that became this job read its
    settings. `load` sets them all."""

    suffix: str
    suffix_in_file_names: bool
    if_result_exists: IfResultExists
    hide_originals: bool
    texture_size: int
    bake_padding_px: int | Literal["AUTO"]
    bake_padding_type: PaddingType
    samples: int
    color_file_format: FileFormat
    color_bit_depth: Literal[8, 16]
    color_quality: int
    data_file_format: Literal["PNG"]
    data_bit_depth: Literal[8, 16]
    normal_file_format: Literal["PNG"]
    normal_bit_depth: Literal[8, 16]
    bit_depth_per_map: dict[str, Literal[8, 16]]
    output_folder: str
    pack_into_blend: bool
    always_bake: list[str]
    never_bake: list[str]
    texture_names: dict[str, str]
    uv_padding: float
    min_uv_fill: float
    uv_name: str
    uv_method: UvMethod
    even_detail: bool
    detail_boost: list[tuple[Object | None, float]]  # each row's mesh, or None for a row without one, and its boost
    rotate_islands: bool
    pack_shape: PackShape
    smart_uv_angle: float  # in degrees
    fix_overlaps: bool
    apply_modifiers: bool
    keep_shape_keys: bool
    keep_armature: bool


settings = Settings()  # those of the bake that runs, which `load` sets as it starts


# The return type is a string: Blender's `bpy_prop_collection_idprop` takes no subscript when Python reads a `def`, as
# the plugin loads (measured 2026-12-08 in Blender 5.3.0)
def rows_of(group: KVE_PG_collection_bake, name: Rows) -> "bpy_prop_collection_idprop[SettingRow]":
    """The rows of a list to tick or of a table, as the properties hold them: none for a list or a table that never
    changed."""
    rows: bpy_prop_collection_idprop[SettingRow] = getattr(group, name)
    return rows


def default_ending(map_name: str) -> str:
    """The end of the file name of a map's texture, when Texture Names doesn't list the map: its name without spaces."""
    return map_name.replace(" ", "")


def bits(depth: BitDepth) -> Literal[8, 16]:
    """The bit depth that a dropdown of bit depths holds, as a number."""
    return 16 if depth == "16" else 8


def load(group: KVE_PG_collection_bake) -> None:
    """Sets `settings` from the properties. Always Bake, while it never changed, gives its default row, read in code
    (`SettingsGroup.row_names`): nothing is written into the scene."""
    settings.suffix = group.suffix
    settings.suffix_in_file_names = group.suffix_in_file_names
    settings.if_result_exists = group.if_result_exists
    settings.hide_originals = group.hide_originals
    settings.texture_size = int(group.texture_size)
    settings.bake_padding_px = "AUTO" if group.bake_padding_auto else group.bake_padding_px
    settings.bake_padding_type = group.bake_padding_type
    settings.samples = group.samples
    settings.color_file_format = group.color_file_format
    settings.color_bit_depth = bits(group.color_bit_depth)
    settings.color_quality = group.color_quality
    settings.data_file_format = group.data_file_format
    settings.data_bit_depth = bits(group.data_bit_depth)
    settings.normal_file_format = group.normal_file_format
    settings.normal_bit_depth = bits(group.normal_bit_depth)
    settings.bit_depth_per_map = {row.name: bits(row.bit_depth) for row in group.bit_depth_per_map}
    settings.output_folder = group.output_folder
    settings.pack_into_blend = group.pack_into_blend
    settings.always_bake = group.row_names("always_bake")
    settings.never_bake = group.row_names("never_bake")
    settings.texture_names = {row.name: row.ending for row in group.texture_names}
    settings.uv_padding = group.uv_padding
    settings.min_uv_fill = group.min_uv_fill
    settings.uv_name = group.uv_name
    settings.uv_method = group.uv_method
    settings.even_detail = group.even_detail
    settings.detail_boost = [(row.mesh, row.boost) for row in group.detail_boost]
    settings.rotate_islands = group.rotate_islands
    settings.pack_shape = group.pack_shape
    settings.smart_uv_angle = math.degrees(group.smart_uv_angle)
    settings.fix_overlaps = group.fix_overlaps
    settings.apply_modifiers = group.apply_modifiers
    settings.keep_shape_keys = group.keep_shape_keys
    settings.keep_armature = group.keep_armature
