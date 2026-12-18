# Episode 5 - all the logic lives in episode.py (shots come from ..\ep5\blocks_ep5.json).
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import episode

episode.run("ep5")
