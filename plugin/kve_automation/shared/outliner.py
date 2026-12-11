"""Collections in the Outliner: the one picked, and where one is."""

from bpy.types import Collection, Context, LayerCollection

# What to do when no collection is picked (`picked_collection`), for a job that works on one
NO_COLLECTION = "Click a collection in the Outliner first.\nIf that collection is hidden, click its eye icon first."


def layer_path(collection: Collection, root: LayerCollection) -> list[LayerCollection]:
    """From the top of the Outliner down to a collection. Empty when it is not there."""
    if root.collection == collection:
        return [root]
    for child in root.children:
        path = layer_path(collection, child)
        if path:
            return [root, *path]
    return []


def picked_collection(context: Context) -> Collection | None:
    """The collection picked in the Outliner, or None when none is: the scene's own collection is picked then."""
    layer = context.view_layer.active_layer_collection if context.view_layer else None
    picked = layer.collection if layer else None
    return None if picked is None or context.scene is None or picked == context.scene.collection else picked
