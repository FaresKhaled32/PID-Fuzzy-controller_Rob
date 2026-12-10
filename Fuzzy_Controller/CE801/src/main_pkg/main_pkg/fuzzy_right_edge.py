#!/usr/bin/env python3

from main_pkg.fuzzy_avoidance import (
    triangle_fuzz, trapezoid_fuzz, centroid, defuzzification
)

def right_membership(d):
    d = min(d, 10.0)
    return {
        "Close":  trapezoid_fuzz(d, 0, 0, 0.15, 0.3),
        "Medium": triangle_fuzz(d, 0.15, 0.3, 0.55),
        "Far":    trapezoid_fuzz(d, 0.3, 0.55, 10, 10),
    }

def front_membership(d):
    d = min(d, 10.0)
    return {
        "Close":  trapezoid_fuzz(d, 0, 0, 0.5, 1.1),
        "Medium": triangle_fuzz(d, 0.5, 1.0, 1.5),
        "Far":    trapezoid_fuzz(d, 1.0, 1.5, 10, 10),
    }

def apply_rules():
    rule_base = [
        {"Right": "Close",  "Front": "Close",  "Action": "Turn Left"},
        {"Right": "Medium", "Front": "Close",  "Action": "Turn Left"},
        {"Right": "Far",    "Front": "Close",  "Action": "Turn Left"},
        {"Right": "Close",  "Front": "Medium", "Action": "Turn Left"},
        {"Right": "Medium", "Front": "Medium", "Action": "Move Forward"},
        {"Right": "Far",    "Front": "Medium", "Action": "Turn Right"},
        {"Right": "Close",  "Front": "Far",    "Action": "Turn Left"},
        {"Right": "Medium", "Front": "Far",    "Action": "Move Forward"},
        {"Right": "Far",    "Front": "Far",    "Action": "Turn Right"},
    ]
    return rule_base

linear_outputs = {

    "Move Forward": {
        "type": "triangle",
        "a": 0.2, "b": 0.3, "c": 0.4
    },

    "Turn Left": {
        "type": "triangle",
        "a": 0.1, "b": 0.15, "c": 0.2
    },

    "Turn Right": {
        "type": "triangle",
        "a": 0.1, "b": 0.15, "c": 0.2
    }
}

angular_outputs = {

    "Turn Left": {
        "type": "triangle",
        "a": 0.1,
        "b": 0.3,
        "c": 0.5
    },

    "Turn Right": {
        "type": "triangle",
        "a": -0.5,
        "b": -0.3,
        "c": -0.1
    },

    "Move Forward": {
        "type": "triangle",
        "a": -0.1,
        "b": 0.0,
        "c": 0.1
    }
}

def run_inference(fuzzy_inputs):
    fired = []
    rule_base = apply_rules()
    for rule in rule_base:
        strength = min(fuzzy_inputs["right"][rule["Right"]],
                       fuzzy_inputs["front"][rule["Front"]])
        if strength > 0:
            fired.append({"Action": rule["Action"], "Strength": strength})
    return fired

def FLC_right_edge(right_distance, front_distance):
    fuzzy_inputs = {
        "right": right_membership(right_distance),
        "front": front_membership(front_distance),
    }
    fired = run_inference(fuzzy_inputs)
    linear = defuzzification(fired, linear_outputs)
    angular = defuzzification(fired, angular_outputs)
    return linear, angular