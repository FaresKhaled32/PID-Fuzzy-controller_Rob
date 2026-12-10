#!/usr/bin/env python3
from main_pkg.fuzzy_avoidance import (
    triangle_fuzz, trapezoid_fuzz, centroid, defuzzification
)

def right_membership(d):
    d = min(d, 10.0)
    return {
        "Close": trapezoid_fuzz(d, 0, 0, 0.3, 0.5),
        "Good":  triangle_fuzz(d, 0.3, 0.5, 0.8),
        "Far":   trapezoid_fuzz(d, 0.5, 0.8, 10, 10),
    }

def front_membership(d):
    d = min(d, 10.0)
    return {
        "Close":  trapezoid_fuzz(d, 0, 0, 0.5, 0.9),
        "Medium": triangle_fuzz(d, 0.5, 1.0, 1.5),
        "Far":    trapezoid_fuzz(d, 1.0, 1.5, 10, 10),
    }

RULES = [
    {"Right": "Close", "Front": "Close", "Action": "Turn Left"},
    {"Right": "Good",  "Front": "Close", "Action": "Turn Left"},
    {"Right": "Far",   "Front": "Close", "Action": "Turn Left"},
    {"Right": "Close", "Front": "Medium", "Action": "Veer Left"},
    {"Right": "Good",  "Front": "Medium", "Action": "Move Forward"},
    {"Right": "Far",   "Front": "Medium", "Action": "Veer Right"},
    {"Right": "Close", "Front": "Far", "Action": "Veer Left"},
    {"Right": "Good",  "Front": "Far", "Action": "Move Forward"},
    {"Right": "Far",   "Front": "Far", "Action": "Veer Right"},
]

linear_outputs = {
    "Move Forward": {"type": "triangle", "a": 0.1,  "b": 0.2,  "c": 0.3},
    "Veer Left":    {"type": "triangle", "a": 0.1,  "b": 0.15, "c": 0.2},
    "Veer Right":   {"type": "triangle", "a": 0.1,  "b": 0.15, "c": 0.2},
    "Turn Left":    {"type": "triangle", "a": 0.0,  "b": 0.0,  "c": 0.0},
}

angular_outputs = {
    "Move Forward": {"type": "triangle", "a": -0.1, "b": 0.0,  "c": 0.1},
    "Veer Left":    {"type": "triangle", "a": 0.1,  "b": 0.3,  "c": 0.5},
    "Veer Right":   {"type": "triangle", "a": -0.5, "b": -0.3, "c": -0.1},
    "Turn Left":    {"type": "triangle", "a": 0.4,  "b": 0.8,  "c": 1.2},
}

def run_inference(fuzzy_inputs):
    fired = []
    for rule in RULES:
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
