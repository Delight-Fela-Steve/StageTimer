# Architecture

Stage Countdown is split into three layers, plus one file that connects them.

```
StageTimer/
├─ main.py                  starts the app (calls stagetimer.app.run)
├─ stagetimer/
│  ├─ app.py                builds the layers below and wires them together
│  ├─ engine/               the timer API: pure Python, no UI, no I/O
│  ├─ services/             settings file, alert sounds, LAN web server
│  └─ views/                everything drawn on screen (Qt)
├─ tests/                   pytest tests for the engine
├─ examples/                small programs to copy from
└─ docs/                    this file and EXTENDING.md
```

## The rule: dependencies point inwards

```
views  ──►  services  ──►  engine
  └──────────────────────────►┘
              app.py uses all three
```

- **engine** imports nothing from the other layers, and never imports PySide6.
- **services** may use the engine, never the views.
- **views** may use the engine and services.
- **app.py** is the only place that knows about all three.

If you are not sure where new code goes, ask: does it need a screen? Then it is a view. Does it touch files, the network or audio? Then it is a service. Is it a rule about how the timer behaves? Then it belongs in the engine.

## engine/

The core of the app, written like a small library. You can use it from a script with no window at all (see `examples/headless_timer.py`).

| File | What it holds |
|---|---|
| `timer.py` | `Timer`: start, pause, toggle, reset, jog, set duration, output mode, message, `tick()` |
| `state.py` | `TimerState`, the snapshot every view renders, and `MODES` |
| `config.py` | `TimerConfig`: warning points, overtime and flash settings |
| `alerts.py` | warning levels (`normal`, `warn`, `danger`) and threshold crossings |
| `presets.py` | `Presets`: the nine preset durations |
| `schedule.py` | `Schedule`: named segments, next and previous |
| `events.py` | `EventEmitter`: tiny `on` / `off` / `emit` used by the classes above |
| `formatting.py` | `format_seconds` (`05:00`, `1:02:03`), `short_time`, `MINUS` |
| `clock.py` | `SystemClock`, and `FakeClock` for tests |

Import from the package, not from the files: `from stagetimer.engine import Timer, TimerConfig`.

**The engine does no I/O.** It does not save anything. When something worth keeping changes, it emits an event (`duration_changed`, `Presets` `changed`, `Schedule` `changed`) and `app.py` writes it to the settings file.

**The engine has no colours.** The state says which *level* applies (`"normal"`, `"warn"`, `"danger"`). Each view chooses its own colour for it: the desktop views use `TIMER_COLORS` in `views/theme/theme.py`, the web page has the same table in `views/web/index.html`.

### The state dict

Every tick the timer emits `state_changed` with this dict (from `TimerState.to_dict()`):

| Key | Example | Meaning |
|---|---|---|
| `mode` | `"timer"` | what the output shows: `timer`, `clock`, `black` or `test` |
| `timer_text` | `"04:59"` | countdown text, negative in overtime (`−00:15`) |
| `level` | `"warn"` | `normal`, `warn` or `danger` |
| `timer_visible` | `true` | `false` during the off half of the flash after zero |
| `remaining` | `299.4` | seconds left, negative in overtime |
| `running` | `true` | counting down |
| `overtime` | `false` | at or past zero |
| `clock_text` | `"19:42:07"` | time of day |
| `message` | `"Wrap up"` | note for the presenter, or empty |

The web view reads the same dict as JSON from `/state`.

### Events

| Emitter | Event | Argument |
|---|---|---|
| `Timer` | `state_changed` | the state dict |
| `Timer` | `threshold_crossed` | `"warn"`, `"danger"` or `"zero"` (once per crossing) |
| `Timer` | `running_changed` | `True` / `False` |
| `Timer` | `duration_changed` | seconds |
| `Presets` | `changed` | list of nine durations |
| `Schedule` | `changed` | segments list, current index |

## services/

| File | What it does |
|---|---|
| `settings.py` | loads and saves `%APPDATA%\CountdownTimer\settings.json`; `settings["key"] = value` saves at once |
| `sounds.py` | generates the alert tones once and plays them |
| `web_server.py` | serves the web page, its fonts and `/state` on the local network |

## views/

| Folder or file | What it holds |
|---|---|
| `bridge.py` | `EngineBridge`: ticks the engine every 100 ms and re-emits its events as Qt signals |
| `control/window.py` | the operator window: header, Options menu, shortcuts, and the grid of sections |
| `control/sections/` | one file per block of the operator window (Presets, Message, Schedule, ...). Loaded automatically |
| `control/layouts/` | `model.py` (grid rules, the built-in Schedule and Preset layouts), `editor.py` (drag-and-drop editor), `cell_layout.py` |
| `control/settings_dialog.py` | Options > Settings |
| `output/window.py` | the fullscreen window on the external monitor |
| `web/index.html` | the browser page served by the web server |
| `widgets/` | reusable pieces: `glass.py` (Card, dialogs, TimeField), `icons.py`, `labels.py`, `timer_controls.py` |
| `theme/` | colours, fonts, stylesheet (`theme.py`), plus `fonts/` and `assets/` |

Views never hold timer logic. They render the state dict and call engine commands such as `ctx.engine.toggle()`.

Sections never import other sections, because any section may be missing from a layout. Pieces used by more than one section live in `views/widgets/timer_controls.py`.

## How a click becomes pixels

1. The operator presses Play. The Play button calls `timer.toggle()`.
2. `Timer` records the start time and emits `running_changed(True)` and `state_changed(state)`.
3. `EngineBridge` turns those into Qt signals.
4. The control window passes them to each section's `on_running` / `on_state` hooks. `app.py` connected the output window's `update_state` and the sound player too.
5. Every 100 ms the bridge's QTimer calls `timer.tick()`, which emits a fresh state. Crossing the amber point also emits `threshold_crossed("warn")`, and the sound player plays the tone.
6. Meanwhile the web server thread answers `/state` from `timer.snapshot()`, which is thread safe.

## Running the tests

```
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

```
.\.venv\Scripts\python.exe -m pytest
```

The tests cover the engine only, and need no display. `FakeClock` lets them move time forward instantly.
