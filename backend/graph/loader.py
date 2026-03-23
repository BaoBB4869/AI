import json
import os

BASE = os.path.dirname(__file__)
DATA = os.path.join(os.path.dirname(BASE), "data")

def load_graph():
    """
    Load dữ liệu stations và edges từ JSON files
    """
    with open(os.path.join(DATA, "stations.json"), encoding='utf-8') as f:
        stations = json.load(f)
    with open(os.path.join(DATA, "edges.json"), encoding='utf-8') as f:
        edges = json.load(f)
    return stations, edges
