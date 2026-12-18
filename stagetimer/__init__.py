"""Stage countdown timer with external monitor output and LAN web view.

Package layout (see docs/ARCHITECTURE.md):

- ``engine/``   the timer API: pure Python, no UI, no I/O
- ``services/`` settings file, alert sounds, LAN web server
- ``views/``    everything drawn on screen (Qt windows, sections, widgets, theme)
- ``app.py``    builds the pieces above and connects them
"""

APP_NAME = "Stage Countdown"
__version__ = "1.0.0"
