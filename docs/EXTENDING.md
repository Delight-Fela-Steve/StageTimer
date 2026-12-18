# Extending Stage Countdown

Common ways to customise the app, from smallest to largest. Read [ARCHITECTURE.md](ARCHITECTURE.md) first for the big picture.

## Change the look

All colours, fonts and the stylesheet are in `stagetimer/views/theme/theme.py`.

- Palette: `BASE`, `TEXT`, `ACCENT` and friends near the top.
- Countdown colours: `COLOR_NORMAL`, `COLOR_WARN`, `COLOR_DANGER`. If you change them, change `LEVEL_COLORS` in `stagetimer/views/web/index.html` to match.
- Font: replace the files in `stagetimer/views/theme/fonts/` and update `FONT_FILES` and `FONT_FAMILY`.

## Add a control section

Each block of the operator window is a *section*: a small class in its own file under `stagetimer/views/control/sections/`. Any file in that folder is loaded automatically, except names that start with `_`. A new section shows up in the layout editor's list the next time the app starts, and nothing else needs to change.

A working example is in `examples/plus_thirty_section.py`. Copy it into the sections folder to try it:

```python
from PySide6.QtWidgets import QPushButton

from ...widgets.glass import Card
from . import register
from .base import Section


@register
class PlusThirtySection(Section):
    id = "plus_thirty"            # stable key saved in layouts; never change it
    title = "+30 s"               # name in the editor
    description = "Add thirty seconds"
    default_size = (4, 3)         # grid cells (width, height) when dropped
    min_size = (3, 2)             # smallest size the editor allows

    def build(self):
        button = QPushButton("+30 s")
        button.clicked.connect(lambda: self.ctx.engine.jog(30))
        card = Card(self.title)       # glass panel like the other sections
        card.body.addWidget(button)
        return card
```

What a section can use, through `self.ctx`:

| Member | Use |
|---|---|
| `engine` | the `Timer`: commands (`toggle`, `reset`, `jog`, `set_duration`, `set_mode`, ...) and state (`duration`, `running`, `mode`, `message`, `config`) |
| `presets` | the `Presets`: `values`, `load(i)`, `store(i)`, `set_all(values)` |
| `schedule` | the `Schedule`: `segments`, `index`, `start(i)`, `next()`, `previous()`, `set_segments(list, index)` |
| `sounds` | alert sound player |
| `output` | the fullscreen output window |
| `settings` | saved settings (`settings["key"]`, assignment saves to disk) |
| `draft_message`, `toggle_message()` | the text typed in the Message section, and send or clear it |
| `status(text)` | show a short note where the web view address is shown |
| `shell` | the window's own commands (`show_options(button)`, `show_about()`, `add_status_label(label)`), for sections like the Sidebar. Set `hosts_menu = True` on such a section so the window hides its header row |

Optional hooks that the window calls while the section is on screen:

| Hook | Called when |
|---|---|
| `on_state(state)` | about ten times a second, with the state dict (see ARCHITECTURE.md) |
| `on_running(running)` | the countdown starts or stops |
| `on_duration(seconds)` | the set duration changes |
| `teardown()` | just before the section is removed (layout switch or quit) |

Rules:

- Don't subscribe to engine events yourself. Use the hooks.
- Don't import other sections, because any section may be missing from a layout. Put shared widgets in `stagetimer/views/widgets/` (see `timer_controls.py`).
- Put timer *rules* in the engine, not in the section. A section only shows things and calls engine commands.

Reusable building blocks: `Card`, `GlassDialog` and `TimeField` in `widgets/glass.py`, `IconButton` in `widgets/icons.py`, `FitLabel` and `FitWidthLabel` in `widgets/labels.py`, and the play, reset, jog, remaining-time, output-mode and sound controls in `widgets/timer_controls.py`.

The full reference is in the docstrings of `stagetimer/views/control/sections/base.py`. The layout grid is 24 columns by 16 rows (`stagetimer/views/control/layouts/model.py`). Layouts are saved in the settings file as lists of `{section, x, y, w, h}` cells. If a section file is removed, layouts that used it skip that section.

## Add a new view or output

Anything that shows the timer (a second web page, a Stream Deck plugin, an OSC sender, a command-line display) only needs the state dict and, if it controls the timer, the engine commands.

- **Inside the Qt app**: connect to the `EngineBridge` signals in `stagetimer/app.py`, the same way the output window is connected:

  ```python
  bridge.state_changed.connect(my_view.update_state)
  ```

- **Outside Qt**: subscribe to the engine directly with `timer.on("state_changed", callback)` and call `timer.tick()` regularly. `examples/headless_timer.py` shows the whole loop.

- **Over the network**: the web server already serves the state as JSON at `http://<address>:<port>/state`. A new browser page can poll it the way `stagetimer/views/web/index.html` does.

Threads: `timer.snapshot()` is safe to call from any thread (the web server does). Engine *commands* are not locked, so issue them from the GUI thread; from another thread, hand them over with a queued Qt signal or `QTimer.singleShot(0, ...)`. The bridge's signals already deliver engine updates to Qt widgets on the GUI thread.

## Add a timer feature

New behaviour (for example "pause automatically at zero" or "count up") belongs in `stagetimer/engine/`:

1. Add the rule to `Timer` (or a new module next to it). Keep it free of Qt and I/O.
2. If it needs a setting, add a field to `TimerConfig` (`config.py`) and a default to `DEFAULTS` in `stagetimer/services/settings.py`, then pass it through `TimerConfig.from_mapping`.
3. If views need to see it, add a field to `TimerState` (`state.py`). It appears in the state dict automatically, for every view and for the web view.
4. Write a test in `tests/` using the `make_timer` and `clock` fixtures from `tests/conftest.py`.
5. Add or update a section so the operator can use it.

## Add a setting

1. Add the key and default to `DEFAULTS` in `stagetimer/services/settings.py`. Old settings files keep working: missing keys get the default.
2. Read it with `settings["key"]` where it is needed. Assigning `settings["key"] = value` saves the file.
3. To let the operator change it, add a field to `stagetimer/views/control/settings_dialog.py` and save it in `_apply`.
