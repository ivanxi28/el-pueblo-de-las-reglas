# Episode 4 - all the logic lives in episode.py (shots come from ..\ep4\blocks_ep4.json).
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import episode

episode.run("ep4")
