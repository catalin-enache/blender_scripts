"""The plugin's jobs, in the order of its dropdown. A job is a module that brings its name, its body in the panel, and
the settings and buttons it registers."""

from typing import Protocol

from bpy.types import Context, UILayout

from . import collection_bake


class Job(Protocol):
    """What the plugin uses of a job's module."""

    NAME: str  # its row in the dropdown, which the button shows once it is chosen

    def register(self) -> None:
        """Registers the job's settings and buttons."""

    def unregister(self) -> None:
        """Unregisters all that `register` registered."""

    def draw(self, layout: UILayout, context: Context) -> None:
        """Draws the job's body in the panel, under the dropdown."""


# Each job, and the group whose submenu lists it, or None for a row of its own. A new job adds its folder beside this
# file, its module to the import above, and a line here
JOBS: list[tuple[Job, str | None]] = [
    (collection_bake, None),
]
