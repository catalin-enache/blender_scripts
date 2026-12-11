"""A job's run button, and the operator it runs, which every job can use. From a click until Blender's turn after the
job's end, the button shows "Busy…" and is disabled, and the mouse shows Blender's wait cursor. A job's run is one call
that blocks Blender, and Blender draws nothing while it runs: a change of the button made in that same call would never
show. So a click first shows the button busy and lets Blender draw the panel, and the job runs at Blender's next turn of
its loop. The run ends at Blender's turn after the job's, so that the operator takes the clicks made during the job
(`RunOperator`)."""

from typing import TYPE_CHECKING

from bpy.types import Context, Event, Operator, Timer, UILayout, Window

from .data import must
from .layout import labels

if TYPE_CHECKING:
    from bpy.stub_internal.rna_enums import IconItems, OperatorReturnItems

# Whether a job runs, from the click on its run button until Blender's turn after the job's end: its run button shows
# busy meanwhile. Only one job runs at a time, as a job blocks Blender
busy = False


def redraw(window: Window) -> None:
    """Tags every area of the window for redraw, so that the panel shows the run button as it is now."""
    for area in must(window.screen).areas:
        area.tag_redraw()


class RunOperator(Operator):
    """The operator of a job's run button. The job's own operator derives from it, and gives the job's `execute`.
    Blender registers an operator derived from one that isn't registered, as it does a group of properties
    (`SettingsGroup`). A click in a window runs the `invoke` and `modal` of this one. Without a window, Blender runs
    `execute` at once, and `invoke` never (all measured 2026-12-08 in Blender 5.3.0)."""

    if TYPE_CHECKING:
        timer: Timer
        # what the job gave: its result, or the error it raised. None until it ran
        outcome: "set[OperatorReturnItems] | BaseException | None"

    def invoke(self, context: Context | None, event: Event | None) -> "set[OperatorReturnItems]":
        """Shows the run button busy and the wait cursor, and waits for the event of a timer of no time. Blender sends
        that event at its next turn of its loop, after it drew the window, the busy button included. A timer of
        `bpy.app.timers` would run the job in the click's own turn, before Blender drew the window, and the button
        never showed busy (both measured 2026-12-08 in Blender 5.3.0, in a window)."""
        global busy
        window, window_manager = must(must(context).window), must(must(context).window_manager)
        window_manager.modal_handler_add(self)
        self.timer = window_manager.event_timer_add(0.0, window=window)
        self.outcome = None
        window.cursor_modal_set("WAIT")
        redraw(window)
        busy = True
        return {"RUNNING_MODAL"}

    def modal(self, context: Context | None, event: Event | None) -> "set[OperatorReturnItems]":
        """Runs the job at the timer's event, and ends the run at the event of a new timer of no time, at Blender's
        next turn (`cancel`). A job that finishes, stops or fails ends the same way, and the error a job raised is
        raised then. Until the end, `modal` takes every other event, so that nothing else runs meanwhile:

        - a click before the job, such as one that picks another collection;
        - the clicks made while the job runs, which Blender gets only at its next turn, before the new timer's event.
          A run that ended in the job's own turn had Blender draw the button enabled before them, and a click on it
          after a small move ran the job again (both measured 2026-12-11 in Blender 5.3.0, in a window, by posting
          clicks into Blender's own Cocoa queue during the job)."""
        if must(event).type != "TIMER":
            return {"RUNNING_MODAL"}
        if self.outcome is None:
            window, window_manager = must(must(context).window), must(must(context).window_manager)
            window_manager.event_timer_remove(self.timer)
            try:
                self.outcome = self.execute(context)
            except BaseException as error:
                self.outcome = error
            self.timer = window_manager.event_timer_add(0.0, window=window)
            return {"RUNNING_MODAL"}
        self.cancel(context)
        if isinstance(self.outcome, BaseException):
            raise self.outcome
        return self.outcome

    def cancel(self, context: Context | None) -> None:
        """Ends the run: removes the timer, and shows the run button and the cursor as they were. `modal` calls it at
        the timer's event after the job. Blender calls it when it removes the operator's modal handler before then, as
        it does when a file loads (measured 2026-12-11 in Blender 5.3.0)."""
        global busy
        busy = False
        window = must(must(context).window)
        must(must(context).window_manager).event_timer_remove(self.timer)
        window.cursor_modal_restore()
        redraw(window)


def run_button(layout: UILayout, operator: str, text: str, icon: "IconItems", reason: str) -> None:
    """The big button that runs a job, whose operator derives from `RunOperator`. While the job runs, the button shows
    "Busy…" and is disabled. Its operator's `poll` disables it too, and then `reason` shows under it: why it is disabled
    (`labels`). The button's text shows as it is, untranslated, as it may hold names. "Busy…" shows translated."""
    column = layout.column()
    column.scale_y = 1.5
    column.enabled = not busy
    column.operator(operator, text="Busy…" if busy else text, icon=icon, translate=busy)
    if reason:
        labels(layout, reason, "INFO")
