#!/usr/bin/env python3

def triangle_fuzz(x,a,b,c):
    if x == b:
        return 1.0
    elif a <= x <= b:
     return (x-a)/(b-a)
    elif b < x <= c:
     return (c-x)/(c-b)
    else:
     return 0.0


def trapezoid_fuzz(x, a, b, c, d):
    if a <= x <= d:

        if b <= x <= c:
            return 1.0

        elif a <= x < b:
            if a == b:
                return 1.0
            return (x-a)/(b-a)

        elif c < x <= d:
            if c == d:
                return 1.0
            return (d-x)/(d-c)

    return 0.0



def distance_membership(distance):

    close = trapezoid_fuzz(distance, 0, 0, 0.7, 1.2)

    medium = triangle_fuzz(distance, 0.5,1.5, 2.5)

    far = trapezoid_fuzz(distance, 1.5, 2.5, 10, 10)

    return {
        "Close": close,
        "Medium": medium,
        "Far": far
    }

def calculate_firing_strength(rule, fuzzy_inputs):

    left_value = fuzzy_inputs["left"][rule["Left"]]

    front_value = fuzzy_inputs["front"][rule["Front"]]

    right_value = fuzzy_inputs["right"][rule["Right"]]

    firing_strength = min(
        left_value,
        front_value,
        right_value
    )

    return firing_strength


def apply_rules():

    rule_base = [

        {"Left": "Close", "Front": "Close", "Right": "Close", "Action": "Turn Left"},

        {"Left": "Close", "Front": "Close", "Right": "Medium", "Action": "Turn Right"},

        {"Left": "Close", "Front": "Close", "Right": "Far", "Action": "Turn Right"},

        {"Left": "Close", "Front": "Medium", "Right": "Close", "Action": "Move Forward"},

        {"Left": "Close", "Front": "Medium", "Right": "Medium", "Action": "Move Forward"},

        {"Left": "Close", "Front": "Medium", "Right": "Far", "Action": "Turn Right"},

        {"Left": "Close", "Front": "Far", "Right": "Close", "Action": "Move Forward"},

        {"Left": "Close", "Front": "Far", "Right": "Medium", "Action": "Move Forward"},

        {"Left": "Close", "Front": "Far", "Right": "Far", "Action": "Move Forward"},

        {"Left": "Medium", "Front": "Close", "Right": "Close", "Action": "Turn Left"},

        {"Left": "Medium", "Front": "Close", "Right": "Medium", "Action": "Turn Left"},

        {"Left": "Medium", "Front": "Close", "Right": "Far", "Action": "Turn Right"},

        {"Left": "Medium", "Front": "Medium", "Right": "Close", "Action": "Move Forward"},

        {"Left": "Medium", "Front": "Medium", "Right": "Medium", "Action": "Move Forward"},

        {"Left": "Medium", "Front": "Medium", "Right": "Far", "Action": "Turn Right"},

        {"Left": "Medium", "Front": "Far", "Right": "Close", "Action": "Move Forward"},

        {"Left": "Medium", "Front": "Far", "Right": "Medium", "Action": "Move Forward"},

        {"Left": "Medium", "Front": "Far", "Right": "Far", "Action": "Move Forward"},

        {"Left": "Far", "Front": "Close", "Right": "Close", "Action": "Turn Left"},

        {"Left": "Far", "Front": "Close", "Right": "Medium", "Action": "Turn Left"},

        {"Left": "Far", "Front": "Close", "Right": "Far", "Action": "Turn Left"},

        {"Left": "Far", "Front": "Medium", "Right": "Close", "Action": "Turn Left"},

        {"Left": "Far", "Front": "Medium", "Right": "Medium", "Action": "Turn Left"},

        {"Left": "Far", "Front": "Medium", "Right": "Far", "Action": "Move Forward"},

        {"Left": "Far", "Front": "Far", "Right": "Close", "Action": "Move Forward"},

        {"Left": "Far", "Front": "Far", "Right": "Medium", "Action": "Move Forward"},

        {"Left": "Far", "Front": "Far", "Right": "Far", "Action": "Move Forward"}

    ]

    return rule_base

def run_inference(rule_base, fuzzy_inputs):
    fired_values = []

    for rule in rule_base:

        strength = calculate_firing_strength(rule,fuzzy_inputs)
        if strength > 0:
            fired_values.append({"Action":rule["Action"],"Strength":strength})
        
    return fired_values


def centroid(membership_function):
    if membership_function["type"] == "triangle":
        a = membership_function["a"]
        b = membership_function["b"]
        c = membership_function["c"]
        return (a + b +c) / 3

    elif membership_function["type"] == "trapezoid":
        a = membership_function["a"]
        b = membership_function["b"]
        c = membership_function["c"]
        d = membership_function["d"]
        return (a + 2*b +2*c + d) / 6

    return 0.0


linear_outputs = {

    "Move Forward": {
        "type": "triangle",
        "a": 0.2, "b": 0.3, "c": 0.4
    },

    "Turn Left": {
        "type": "triangle",
        "a": 0.05, "b": 0.1, "c": 0.15
    },

    "Turn Right": {
        "type": "triangle",
        "a": 0.05, "b": 0.1, "c": 0.15
    }
}

angular_outputs = {


    "Turn Left": {
        "type": "triangle",
        "a": 0.4,
        "b": 0.8,
        "c": 1.2
    },

    "Turn Right": {
        "type": "triangle",
        "a": -1.2,
        "b": -0.8,
        "c": -0.4
    },

    "Move Forward": {
        "type": "triangle",
        "a": -0.1,
        "b": 0.0,
        "c": 0.1
    }
}

def defuzzification(fired_rules, output_functios):
    numerator = 0.0
    denominator = 0.0
    crisp_output = 0.0
    for rule in fired_rules:
        action = rule["Action"]
        strength = rule["Strength"]
        out_centroid = centroid(output_functios[action])
        numerator += strength * out_centroid
        denominator += strength
    if denominator == 0.0:
         return 0.0
    else:
        crisp_output = numerator/denominator

    return crisp_output

def FLC(left_distance,front_distance, right_distance):
    fuzzy_inputs = {"left" : distance_membership(left_distance),
                     "front": distance_membership(front_distance),
                     "right": distance_membership(right_distance)}

    rule_base = apply_rules()
    fired_rules = run_inference(rule_base, fuzzy_inputs)
    linaer_velocity = defuzzification(fired_rules, linear_outputs)
    angular_velocity = defuzzification(fired_rules , angular_outputs)
    return linaer_velocity , angular_velocity