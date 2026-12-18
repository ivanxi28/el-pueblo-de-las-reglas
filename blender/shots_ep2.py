# Episode 2 - all the logic lives in episode.py (shots come from ..\ep2\blocks_ep2.json).
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import episode

episode.run("ep2")
