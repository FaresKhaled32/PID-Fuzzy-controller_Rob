#!/usr/bin/env python3

class PIDController:
    def __init__(self, kp, ki, kd, out_limit=0.5, i_limit=1.0):
        self.kp, self.ki, self.kd = kp, ki, kd
        self.out_limit = out_limit
        self.i_limit = i_limit
        self.previous_error = None
        self.ei = 0.0

    def reset(self):
        self.previous_error = None
        self.ei = 0.0

    def compute(self, desired, current, dt):
        if dt <= 0.0:
            return 0.0
        error = desired - current

        self.ei += error * dt
        self.ei = max(-self.i_limit, min(self.i_limit, self.ei))

        ed = 0.0 if self.previous_error is None else (error - self.previous_error) / dt
        self.previous_error = error

        output = self.kp * error + self.ki * self.ei + self.kd * ed
        return max(-self.out_limit, min(self.out_limit, output))