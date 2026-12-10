#!/usr/bin/env python3

from main_pkg.fuzzy_avoidance import (
    triangle_fuzz, trapezoid_fuzz, centroid, defuzzification
)

def angle_membership(a):
    a = max(-1.0, min(a, 1.0))
    return {
        "Left":   trapezoid_fuzz(a, -1.0, -1.0, -0.3, 0.0),
        "Center": triangle_fuzz(a, -0.3, 0.0, 0.3),
        "Right":  trapezoid_fuzz(a, 0.0, 0.3, 1.0, 1.0),
    }

def goal_distance_membership(d):
    d = min(d, 10.0)
    return {
        "Close":  trapezoid_fuzz(d, 0, 0, 0.3, 0.5),
        "Medium": triangle_fuzz(d, 0.3, 0.7, 1.2),
        "Far":    trapezoid_fuzz(d, 0.7, 1.2, 10, 10),
    }
def apply_rules():

    rule_base = [
        {"Angle": "Left",   "Distance": "Close",  "Action": "Stop"},
        {"Angle": "Center", "Distance": "Close",  "Action": "Stop"},
        {"Angle": "Right",  "Distance": "Close",  "Action": "Stop"},
        {"Angle": "Left",   "Distance": "Medium", "Action": "Turn Left"},
        {"Angle": "Center", "Distance": "Medium", "Action": "Move Forward"},
        {"Angle": "Right",  "Distance": "Medium", "Action": "Turn Right"},
        {"Angle": "Left",   "Distance": "Far",    "Action": "Turn Left"},
        {"Angle": "Center", "Distance": "Far",    "Action": "Move Forward"},
        {"Angle": "Right",  "Distance": "Far",    "Action": "Turn Right"},
    ]
    return rule_base

linear_outputs = {
    "Stop":         {
        "type": "triangle",
         "a": 0.0,  "b": 0.0,  "c": 0.0
         },
    "Move Forward": {
        "type": "triangle",
         "a": 0.1,  "b": 0.2,  "c": 0.3
         },
    "Turn Left":    {
        "type": "triangle",
         "a": 0.0,  "b": 0.05, "c": 0.1
         },
    "Turn Right":   {
        "type": "triangle",
         "a": 0.0,  "b": 0.05, "c": 0.1
         },
}

angular_outputs = {
    "Stop":         {
        "type": "triangle",
          "a": -0.1,
          "b": 0.0,
          "c": 0.1
        },
    "Move Forward": {
        "type": "triangle",
          "a": -0.1,
           "b": 0.0,
           "c": 0.1
        },
    "Turn Left":    {
        "type": "triangle",
           "a": 0.2,
           "b": 0.4,
           "c": 0.6
             },
    "Turn Right":   {
        "type": "triangle",
         "a": -0.6,
         "b": -0.4,
         "c": -0.2
        },
}

def run_inference(rule_base,fuzzy_inputs):
    fired = []
    for rule in rule_base:
        strength = min(fuzzy_inputs["angle"][rule["Angle"]],
                       fuzzy_inputs["distance"][rule["Distance"]])
        if strength > 0:
            fired.append({"Action": rule["Action"], "Strength": strength})
    return fired

def FLC_goal_seeking(distance, angle):
    # No marker seen: nothing to act on
    if distance is None or angle is None:
        return 0.0, 0.0

    fuzzy_inputs = {
        "angle":    angle_membership(angle),
        "distance": goal_distance_membership(distance),
    }
    rule_base = apply_rules()
    fired = run_inference(rule_base,fuzzy_inputs)
    linear = defuzzification(fired, linear_outputs)
    angular = defuzzification(fired, angular_outputs)
    return linear, angular