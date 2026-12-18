"""Views: everything drawn on screen.

- :mod:`.control`  the operator window, its sections, layouts and settings dialog
- :mod:`.output`   the fullscreen output window for the external monitor
- :mod:`.web`      the browser page served by the LAN web view
- :mod:`.widgets`  reusable building blocks (cards, buttons, labels, timer controls)
- :mod:`.theme`    colours, fonts, stylesheet and assets
- :mod:`.bridge`   ticks the engine and turns its events into Qt signals

Views read the engine's state and call its commands. They hold no timer logic.
"""
