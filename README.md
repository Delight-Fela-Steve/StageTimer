# Stage Countdown

A local countdown timer for events. An operator window runs on your main screen, and a fullscreen timer shows on an external monitor (projector, confidence monitor, TV). Any phone, tablet or browser on the same network can also show the timer through the built-in web view.

[![Latest release](https://img.shields.io/github/v/release/Delight-Fela-Steve/StageTimer?label=latest&sort=semver)](https://github.com/Delight-Fela-Steve/StageTimer/releases/latest)

### Download the latest version

Pick the installer for your computer. The download starts right away.

[![Download for Windows](https://img.shields.io/badge/Download-Windows%2010%20%2F%2011%20%2864--bit%29-0078D6?style=for-the-badge&labelColor=2EA44F&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSJ3aGl0ZSIgc3Ryb2tlLXdpZHRoPSIyLjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCI%2BPHBhdGggZD0iTTEyIDN2MTIiLz48cGF0aCBkPSJNNiAxMGw2IDYgNi02Ii8%2BPHBhdGggZD0iTTQgMjBoMTYiLz48L3N2Zz4%3D)](https://github.com/Delight-Fela-Steve/StageTimer/releases/latest/download/StageCountdown-windows-x64-setup.exe)

[![Download for macOS (Apple Silicon)](https://img.shields.io/badge/Download-macOS%20%E2%80%A2%20Apple%20Silicon%20%28M1%20and%20newer%29-3D444D?style=for-the-badge&labelColor=2EA44F&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSJ3aGl0ZSIgc3Ryb2tlLXdpZHRoPSIyLjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCI%2BPHBhdGggZD0iTTEyIDN2MTIiLz48cGF0aCBkPSJNNiAxMGw2IDYgNi02Ii8%2BPHBhdGggZD0iTTQgMjBoMTYiLz48L3N2Zz4%3D)](https://github.com/Delight-Fela-Steve/StageTimer/releases/latest/download/StageCountdown-macos-arm64.dmg)

[![Download for macOS (Intel)](https://img.shields.io/badge/Download-macOS%20%E2%80%A2%20Intel-6E7681?style=for-the-badge&labelColor=2EA44F&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSJ3aGl0ZSIgc3Ryb2tlLXdpZHRoPSIyLjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCI%2BPHBhdGggZD0iTTEyIDN2MTIiLz48cGF0aCBkPSJNNiAxMGw2IDYgNi02Ii8%2BPHBhdGggZD0iTTQgMjBoMTYiLz48L3N2Zz4%3D)](https://github.com/Delight-Fela-Steve/StageTimer/releases/latest/download/StageCountdown-macos-x86_64.dmg)

Looking for an older version? Every release and its installers are on the [releases page](https://github.com/Delight-Fela-Steve/StageTimer/releases). See [Download and install](#download-and-install) for first-launch steps (Windows SmartScreen, macOS security prompt).

## Download and install

Use the download buttons at the top of this page for the latest version, or pick any version from the [releases page](https://github.com/Delight-Fela-Steve/StageTimer/releases). No Python or other software is needed.

### Windows (10 and 11, 64-bit)

1. Download the Windows installer (`StageCountdown-windows-x64-setup.exe` from the button above, or `StageCountdown-<version>-windows-x64-setup.exe` from the releases page) and run it. It installs for your user account without admin rights (choose "all users" in the first dialog if you prefer).
2. Windows SmartScreen may say "Windows protected your PC" because the installer is not code-signed. Click **More info**, then **Run anyway**.
3. Start **Stage Countdown** from the Start menu.
4. The first time it starts, Windows Firewall asks whether to allow it on the network. Allow it on **private networks** so phones and tablets can open the web view.

To update, run the newer installer: it replaces the old version and keeps your settings. Uninstall from **Settings > Apps**.

### macOS (12 Monterey or later)

1. Download the DMG for your Mac. For Apple Silicon (M1 and newer), take the `macos-arm64` DMG. For Intel Macs, take the `macos-x86_64` DMG. (The buttons above give `StageCountdown-macos-arm64.dmg` and `StageCountdown-macos-x86_64.dmg`; the releases page also lists them with the version in the name.) Not sure? Apple menu > **About This Mac**: "Chip: Apple M..." means Apple Silicon.
2. Open the DMG and drag **Stage Countdown** onto the **Applications** folder.
3. The app is not notarized by Apple yet, so the first launch is blocked. Open it once from Applications, click **Done** (or **OK**) on the warning, then go to **System Settings > Privacy & Security**, scroll down and click **Open Anyway** next to the Stage Countdown message. Confirm with your password. After that it opens normally.

   Alternative (Terminal): `xattr -dr com.apple.quarantine "/Applications/Stage Countdown.app"`
4. When macOS asks whether Stage Countdown may accept incoming network connections or find devices on your local network, click **Allow** so other devices can open the web view.

To update, drag the newer version into Applications and replace the old one. Your settings are kept.

## Using an external screen

Plug in the external monitor and extend the desktop to it:

- **Windows:** press Win+P and choose **Extend**.
- **macOS:** System Settings > Displays, and make sure the second display is not set to mirror.

The output window goes fullscreen on the first non-primary screen automatically. With only one screen it opens as a normal window instead. Pick a specific screen under **Options > Output screen** (the Options button at the top right of the operator window).

On macOS, shortcuts written with Ctrl below use **Cmd** instead (for example Cmd+Enter, Cmd+, and Cmd-click).

## Controls

| Control | What it does |
|---|---|
| Sidebar | The app name, Output and Sound controls, **Options**, **About** and the web view address in one column (used by the Preset layout) |
| Timer Stage | Time remaining with its status pill, Reset, Play / Pause and Jog in one card (used by the Preset layout) |
| Set Duration | Click Hours / Minutes / Seconds and type a value (Enter or Tab to apply, Esc to undo), or use the arrows, Up/Down keys or mouse wheel |
| Presets | Click to load. Press **Edit** on the card to change the nine preset times (click hours, minutes or seconds and use the arrows or mouse wheel), then **Save** (or **Cancel**). Ctrl-click a preset to store the current duration in it |
| Play / Pause | Start or pause the countdown (key: Space) |
| Reset | Back to the set duration (key: R) |
| Jog | Add or remove 5 or 1 minutes, even while running |
| Sounds | Enable alert tones (amber point, red point, zero) with Off / On. Test plays one, Stop stops playback |
| Output | Timer, Clock (time of day), Black (blank screen), Test (alignment pattern with screen name and resolution) |
| Message | Type text and press **Send message** (or Ctrl+Enter) to show it on the output. Press **Clear message** to remove it. Messages are shown large so they can be read from the back of the room: the message starts with about 40% of the screen and grows to up to 70% for long text, while the timer shrinks to make room. The web view does the same |
| Schedule | A list of named segments (for example "Opening Prayer 00:10:00"). Double-click a segment to load its time and start the countdown, or step through with **Next** and **Previous**; the current segment is highlighted. Press **Edit** to change the list: click a name to rename it, click the hours, minutes or seconds of a time and use the arrows to change that part, drag the grip on the left to reorder, and add or remove segments. Press **Save** when done. Part of the Schedule layout; not in the Preset layout |

## Control layouts

You can rearrange the operator window. Two layouts come built in: **Schedule** (the schedule list beside the timer and its controls) and **Preset** (the sidebar, timer stage, presets and message). You can also keep up to 5 custom layouts. One layout is the default, marked **(Default)** in the lists: the app opens with it. Out of the box that's **Schedule (Default)**.

Open **Options > Settings...** (Ctrl+,). Under **Control layout**, pick a layout from the list and press OK to switch to it. Press **Customize layouts…** to open the editor:

- Select a layout on the left. **New** copies the selected layout (the built-in layouts can't be edited, so start by copying one). **Rename** and **Delete** manage custom layouts. Deleting the default layout makes Schedule the default again.
- **Set as default** makes the selected layout the one the app opens with.
- Drag a section to move it. It snaps to the grid. A green outline means it fits, and red means it would overlap another section, so it goes back where it was.
- Drag any edge or corner of a section to resize it. Handles show on the section under the mouse and on the selected one.
- Click the **×** on a section, or select it and press Delete, to remove it.
- Drag a section from the list on the right onto the grid to add it. You can also double-click it to place it in the first free space.
- **Save & use** saves your layouts and switches the window to the selected one.

The keyboard shortcuts (Space, R, Ctrl+Enter, Ctrl+,) work even when their sections are not in the layout. When a layout has no Sidebar, a header row at the top of the window shows the app name, the web view address, **Options** and **About** instead.

## Colours and overtime

- White normally, amber at 2:00 or less, red at 0:30 or less (change under **Options > Settings... > Timer**). The operator window shows the state in a pill under the time, for example *Ready*, *Under 2:00 · warning* or *Overtime · time is up*.
- At zero the timer flashes for 10 seconds and then keeps going into negative time in red (for example `-00:15` means 15 seconds over). Turn either behaviour off in **Options > Settings... > Timer**.

## Web view

The address is shown at the top of the operator window, for example `http://192.168.0.10:8181`. Open it in any browser on the same network to get a fullscreen copy of the output. Change the port under **Options > Settings... > Web view** (takes effect after restarting).

## Settings

Presets, thresholds, the schedule, the chosen screen, control layouts and other options are saved to `settings.json` in:

- Windows: `%APPDATA%\CountdownTimer\`
- macOS: `~/Library/Application Support/CountdownTimer/`
- Linux: `~/.config/CountdownTimer/` (or `$XDG_CONFIG_HOME/CountdownTimer/`)

## Font

The interface uses [Space Grotesk](https://github.com/floriankarsten/space-grotesk), bundled in `stagetimer/views/theme/fonts/` under the SIL Open Font License (`stagetimer/views/theme/fonts/OFL.txt`). The web view loads the same files from the app.

## For developers

### Run from source

On Windows, double-click **run_timer.bat**. It creates the virtual environment and installs the requirements the first time (this needs Python 3 installed and takes a few minutes). After that, it skips straight to starting the app. If `requirements.txt` changes, it reinstalls automatically.

Or set it up by hand. Create a virtual environment:

```
python -m venv .venv
```

Install the dependency (on macOS use `.venv/bin/python` in place of `.\.venv\Scripts\python.exe` in this and the next commands):

```
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Start the app:

```
.\.venv\Scripts\python.exe main.py
```

### Releases

Releases are automatic: merging `feat:` or `fix:` commits into `main` publishes a new version with installers. See [docs/RELEASING.md](docs/RELEASING.md) for the commit message rules and how to build installers locally.

### Code layout

The code is split into three layers:

```
stagetimer/
├─ app.py      builds everything and wires it together
├─ engine/     the timer API: pure Python, no UI, no I/O
├─ services/   settings file, alert sounds, LAN web server
└─ views/      operator window, sections, output window, web page, widgets, theme
```

The engine works without any window, so you can drive it from a script:

```python
from stagetimer.engine import Timer

timer = Timer(duration=300)
timer.on("state_changed", lambda state: print(state["timer_text"]))
timer.start()
timer.tick()  # call about every 100 ms
```

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md): what each folder does and how data flows through the app.
- [docs/EXTENDING.md](docs/EXTENDING.md): change the look, add a control section, add a view, add a timer feature or a setting.
- `examples/`: a headless countdown script and a custom section to copy.

Run the tests (the first command installs pytest):

```
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

```
.\.venv\Scripts\python.exe -m pytest
```
