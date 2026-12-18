"""Services: the parts that talk to the outside world.

- :mod:`.settings`   reads and writes ``settings.json``
- :mod:`.sounds`     plays the alert tones
- :mod:`.web_server` serves the LAN web view

Services may use the engine, never the views.
"""
