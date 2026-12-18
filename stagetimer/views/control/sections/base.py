"""Base class and shared context for control window sections.

A *section* is one self-contained block of the operator window, such as the
Play / Pause button or the Presets grid. Layouts place sections on a snap
grid, and the layout editor lets the operator move, resize, remove and add
them. To add a new section:

1. Create a new module in ``stagetimer/views/control/sections/`` (names
   starting with "_" are ignored).
2. Subclass :class:`Section`, give it a unique ``id`` and a ``title``, and
   decorate it with ``@register``.
3. Implement :meth:`Section.build` to return the section's widget. Override
   any of the optional hooks to react to the timer.

The module is discovered automatically: it appears in the layout editor's
palette the next time the app starts. Example::

    from PySide6.QtWidgets import QPushButton

    from . import register
    from .base import Section


    @register
    class PlusThirty(Section):
        id = "plus_thirty"
        title = "+30 s"
        description = "Add thirty seconds to the countdown"
        default_size = (3, 2)

        def build(self):
            b = QPushButton("+30 s")
            b.clicked.connect(lambda: self.ctx.engine.jog(30))
            return b

To match the other sections, put the content in a glass card::

    from ...widgets.glass import Card

    def build(self):
        card = Card("+30 s")          # uppercase title; Card() for none
        card.body.addWidget(button)   # body is a QVBoxLayout
        return card

Rules:

- Never change a section's ``id`` once released: saved layouts refer to it.
- Talk to the timer only through ``self.ctx`` (see :class:`SectionContext`).
  Do not reach into other sections: any section may be missing from a layout.
- Do not connect to engine signals yourself. The window calls the ``on_*``
  hooks for every section that is on screen, and stops when it is removed.
"""

from PySide6.QtWidgets import QWidget


class SectionContext:
    """Everything a section is allowed to use.

    Attributes:
        engine: the :class:`~stagetimer.engine.Timer` (commands such as
            ``toggle()``, ``reset()``, ``jog(s)``, ``set_duration(s)``,
            ``set_mode(m)``, and the ``duration``, ``running``, ``mode``,
            ``message`` and ``config`` attributes).
        presets: the :class:`~stagetimer.engine.Presets` (``values``,
            ``load(i)``, ``store(i)``, ``set_all(values)``).
        schedule: the :class:`~stagetimer.engine.Schedule` (``segments``,
            ``index``, ``start(i)``, ``next()``, ``previous()``,
            ``set_segments(list, index)``).
        sounds: the :class:`~stagetimer.services.sounds.SoundPlayer`.
        output: the fullscreen :class:`~stagetimer.views.output.window.OutputWindow`.
        settings: the persistent :class:`~stagetimer.services.settings.Settings`.
        draft_message: text typed in the Message section (may be empty).
        shell: the operator window's own commands, for sections that host
            them (the Sidebar): ``show_options(button)`` opens the Options
            menu under a button, ``show_about()`` the About box, and
            ``add_status_label(label)`` makes a QLabel show the web view
            address and short status notes. None outside the window.
    """

    def __init__(self, engine, sounds, output, settings, status=None, shell=None,
                 presets=None, schedule=None):
        self.engine = engine
        self.presets = presets
        self.schedule = schedule
        self.sounds = sounds
        self.output = output
        self.settings = settings
        self.draft_message = ""
        self.shell = shell
        self._status = status

    def status(self, text: str, ms: int = 2000):
        """Show a short note in the window's status bar."""
        if self._status:
            self._status(text, ms)

    def toggle_message(self):
        """Send the draft message to the output, or clear the one showing."""
        if self.engine.message:
            self.engine.clear_message()
            return
        text = self.draft_message.strip()
        if text:
            self.engine.send_message(text)


class Section:
    """One placeable block of the operator window. Subclass and ``@register`` it."""

    #: Stable unique key stored in saved layouts. Never change it once released.
    id: str = ""
    #: Name shown on the section's tile and in the editor palette.
    title: str = ""
    #: One-line tooltip shown in the editor palette.
    description: str = ""
    #: Size in grid cells (width, height) when dropped from the palette.
    default_size: tuple = (4, 4)
    #: Smallest size in grid cells (width, height) the editor allows.
    min_size: tuple = (2, 2)
    #: True if the section shows the Options and About buttons itself, so the
    #: window can hide its own header row while the section is on screen.
    hosts_menu: bool = False

    def __init__(self, ctx: SectionContext):
        self.ctx = ctx

    def build(self) -> QWidget:
        """Create and return the section's widget. Called once per instance."""
        raise NotImplementedError

    # ----- optional hooks ------------------------------------------------

    def on_state(self, state: dict):
        """Called about ten times a second with the engine's state dict.

        Keys: mode, timer_text, level ("normal", "warn" or "danger"),
        timer_visible, remaining, running, overtime, clock_text, message.
        See :class:`~stagetimer.engine.TimerState`. For the colour of a level
        use :func:`stagetimer.views.theme.timer_color`.
        """

    def on_running(self, running: bool):
        """Called when the countdown starts or stops."""

    def on_duration(self, seconds: int):
        """Called when the set duration changes (for example from a preset)."""

    def teardown(self):
        """Called before the section's widget is destroyed (layout switch, quit)."""
