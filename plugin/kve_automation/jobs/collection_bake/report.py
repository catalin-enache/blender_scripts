"""The report of a bake, and the problem that stops one."""

from ...shared.report import Report
from .settings import KVE_PG_collection_bake


class BakeError(Exception):
    """A problem the user can fix. Shown without a traceback."""


# The report of the last bake, which the window manager keeps for the panel as `kve_collection_bake_report`
report = Report(KVE_PG_collection_bake.job_name, "kve_collection_bake_report")
