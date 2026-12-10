#!/usr/bin/env python3

from main_pkg.fuzzy_avoidance import triangle_fuzz, trapezoid_fuzz, centroid

def front_membership(d):
    d = min(d, 10.0)
    return {
        "Close":  trapezoid_fuzz(d, 0, 0, 0.5, 1.1),
        "Medium": triangle_fuzz(d, 0.5, 1.0, 1.5),
        "Far":    trapezoid_fuzz(d, 1.0, 1.5, 10, 10),
    }

def target_membership(d):
    if d is None:
        return {"None": 1.0, "Close": 0.0, "Medium": 0.0, "Far": 0.0}
    d = min(d, 10.0)
    return {
        "None":   0.0,
        "Close":  trapezoid_fuzz(d, 0, 0, 0.5, 0.8),
        "Medium": triangle_fuzz(d, 0.5, 1.0, 1.8),
        "Far":    trapezoid_fuzz(d, 1.0, 1.8, 10, 10),
    }

weight_outputs = {
    "Zero":   {
        "type":"triangle",
          "a": 0.0, "b": 0.0, "c": 0.0
          },
    "Low":    {
        "type": "triangle",
         "a": 0.0, "b": 0.2, "c": 0.4
         },
    "Medium": {
        "type": "triangle",
         "a": 0.3, "b": 0.5, "c": 0.7
         },
    "High":   {
        "type": "triangle",
         "a": 0.6, "b": 1.0, "c": 1.4
         },
}

def apply_rules():


    rule_base = [
        {"Front": "Close",  "Target": "None",   "OA": "High",   "REF": "Low",  "GS": "Zero"},
        {"Front": "Close",  "Target": "Far",    "OA": "High",   "REF": "Zero", "GS": "Low"},
        {"Front": "Close",  "Target": "Medium", "OA": "Medium",   "REF": "Zero", "GS": "Low"},
        {"Front": "Close",  "Target": "Close",  "OA": "Zero",    "REF": "Zero", "GS": "High"},  
        {"Front": "Medium", "Target": "None",   "OA": "Low",     "REF": "High", "GS": "Zero"},
        {"Front": "Medium", "Target": "Far",    "OA": "Medium", "REF": "Low",  "GS": "Medium"},
        {"Front": "Medium", "Target": "Medium", "OA": "Medium", "REF": "Low",  "GS": "High"},
        {"Front": "Medium", "Target": "Close",  "OA": "Low",    "REF": "Zero", "GS": "High"},
        {"Front": "Far",    "Target": "None",   "OA": "Low",    "REF": "High", "GS": "Zero"},
        {"Front": "Far",    "Target": "Far",    "OA": "Low",    "REF": "Low",  "GS": "High"},
        {"Front": "Far",    "Target": "Medium", "OA": "Low",    "REF": "Zero", "GS": "High"},
        {"Front": "Far",    "Target": "Close",  "OA": "Zero",   "REF": "Zero", "GS": "High"},
    ]
    return rule_base

def FLC_blender(front_distance, target_distance):
    front = front_membership(front_distance)
    target = target_membership(target_distance)
    num = {"OA": 0.0, "REF": 0.0, "GS": 0.0}
    den = 0.0
    rule_base = apply_rules()
    for rule in rule_base:
        strength = min(front[rule["Front"]], target[rule["Target"]])
        if strength > 0:
            den += strength
            for key in num:
                num[key] += strength * centroid(weight_outputs[rule[key]])

    if den == 0.0:
        return 0.0, 0.0, 0.0

    w_oa, w_ref, w_gs = num["OA"] / den, num["REF"] / den, num["GS"] / den

    if target_distance is None:
        w_gs = 0.0

    return w_oa, w_ref, w_gs
