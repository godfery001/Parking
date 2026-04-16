#!/usr/bin/env python3
"""Convert circle obstacles into GeoJSON polygon obstacles for phy_simulator.

Inputs:
  - circle_obstacles.json
Outputs:
  - obstacles_norm.json   (GeoJSON MultiPolygon features)
  - vehicle_set.json      (minimal ego vehicle init from Init_pos)
  - lane_net_norm.json    (empty lane net placeholder)
  - parking.json          (empty parking set placeholder)
  - agent_config.json     (single-agent config)
"""

import json
import math
from pathlib import Path


def circle_to_polygon(cx, cy, radius, n_vertices=20):
    pts = []
    for i in range(n_vertices):
        ang = 2.0 * math.pi * i / n_vertices
        pts.append([cx + radius * math.cos(ang), cy + radius * math.sin(ang)])
    pts.append(pts[0])
    return pts


def build_obstacles_feature_collection(src):
    init = src.get("Init_pos", {})
    x0 = float(init.get("x", 0.0))
    y0 = float(init.get("y", 0.0))

    features = []
    for obs in src.get("Obstacles", []):
        obs_id = int(obs["id"])
        radius = float(obs["radius"])
        # Shift all obstacle coordinates so Init_pos becomes the map origin.
        cx = float(obs["pox_x"]) - x0
        cy = float(obs["pox_y"]) - y0

        poly = circle_to_polygon(cx, cy, radius, n_vertices=24)
        features.append(
            {
                "type": "Feature",
                "properties": {"is_valid": 1, "id": obs_id, "is_spec": 0},
                "geometry": {
                    "type": "MultiPolygon",
                    "coordinates": [[[poly]]],
                },
            }
        )

    return {
        "type": "FeatureCollection",
        "name": "obstacles",
        "crs": {
            "type": "name",
            "properties": {"name": "urn:ogc:def:crs:EPSG::32610"},
        },
        "features": features,
    }


def build_vehicle_set(src):
    init = src.get("Init_pos", {})
    vx = float(init.get("speed_x", 0.0))
    vy = float(init.get("speed_y", 0.0))
    speed = math.hypot(vx, vy)

    return {
        "vehicles": {
            "_COMMENT": "[Vehicles info] - START",
            "num": 1,
            "info": [
                {
                    "id": 0,
                    "subclass": "car",
                    "type": "VehicleWithBicycleKinematics",
                    "init_state": {
                        "x": 0.0,
                        "y": 0.0,
                        "angle": float(init.get("heading", 0.0)),
                        "curvature": 0.0,
                        "velocity": speed,
                        "acceleration": 0.0,
                        "steer": 0.0,
                    },
                    "params": {
                        "width": 1.90,
                        "length": 4.88,
                        "wheel_base": 2.85,
                        "front_suspension": 0.93,
                        "rear_suspension": 1.10,
                        "max_steering_angle": 45.0,
                        "max_longitudinal_acc": 2.0,
                        "max_lateral_acc": 2.0,
                    },
                }
            ],
            "COMMENT_": "[Vehicles info] - END",
        }
    }


def build_empty_lane_net():
    return {
        "type": "FeatureCollection",
        "name": "lane_net",
        "crs": {
            "type": "name",
            "properties": {"name": "urn:ogc:def:crs:EPSG::32610"},
        },
        "features": [],
    }


def build_empty_parking():
    return {
        "type": "FeatureCollection",
        "name": "parking",
        "crs": {
            "type": "name",
            "properties": {"name": "urn:ogc:def:crs:EPSG::32610"},
        },
        "features": [],
    }


def build_agent_config():
    return {
        "agent_config": {
            "_COMMENT": "[AgentConfig] - START",
            "num": 1,
            "info": [
                {
                    "id": 0,
                    "type": "car",
                    "obstacle_map_meta_info": {
                        "width": 1500,
                        "height": 1500,
                        "resolution": 0.2,
                    },
                    "surrounding_search_radius": 100.0,
                    "enable_openloop_prediction": False,
                }
            ],
            "__COMMENT": "[AgentConfig] - END",
        }
    }


def main():
    base = Path(__file__).resolve().parent
    src_path = base / "circle_obstacles.json"

    with src_path.open("r", encoding="utf-8") as f:
        src = json.load(f)

    outputs = {
        "obstacles_norm.json": build_obstacles_feature_collection(src),
        "vehicle_set.json": build_vehicle_set(src),
        "lane_net_norm.json": build_empty_lane_net(),
        "parking.json": build_empty_parking(),
        "agent_config.json": build_agent_config(),
    }

    for name, obj in outputs.items():
        out_path = base / name
        with out_path.open("w", encoding="utf-8") as f:
            json.dump(obj, f, ensure_ascii=False, indent=2)
        print(f"wrote {out_path}")


if __name__ == "__main__":
    main()
