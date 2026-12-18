"""Drive the StageTimer engine with no window at all.

Shows that the engine is a plain Python API: create a Timer, subscribe to its
events, call tick() in a loop. Run from the project folder:

    python examples/headless_timer.py          # a 15 second countdown
    python examples/headless_timer.py 90       # any number of seconds
"""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from stagetimer.engine import Timer, TimerConfig  # noqa: E402


def main():
    seconds = int(sys.argv[1]) if len(sys.argv) > 1 else 15
    config = TimerConfig(warn_seconds=10, danger_seconds=5, allow_overtime=False)
    timer = Timer(config, duration=seconds)

    last = {"text": None}

    def show(state):
        # state_changed fires about ten times a second; print only when the text changes.
        if state["timer_text"] != last["text"]:
            last["text"] = state["timer_text"]
            print(f"{state['timer_text']:>9}  {state['level']}")

    timer.on("state_changed", show)
    timer.on("threshold_crossed", lambda name: print(f"   >>> {name} point reached"))
    timer.on("running_changed", lambda running: print("started" if running else "stopped"))

    timer.start()
    while timer.running:
        timer.tick()
        time.sleep(0.1)


if __name__ == "__main__":
    main()
