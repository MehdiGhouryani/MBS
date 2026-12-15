"""Open-loop replay of the article's reported speed endpoints."""
from __future__ import annotations

import math


def endpoint_speed_voltage(parameters, start_rpm, end_rpm):
    """Return feed-forward voltage for a smooth 60–70 s endpoint transition."""
    mechanical = parameters.motor_mechanical
    electrical = parameters.motor_electrical
    if any((mechanical.a, mechanical.b, mechanical.d)):
        raise ValueError("Speed endpoint replay requires the provisional linear motor load")

    start = start_rpm * math.tau / 60.0
    change = (end_rpm - start_rpm) * math.tau / 60.0
    torque_constant = parameters.torque_constant_nm_per_a

    def voltage(time_s, state):
        u = min(1.0, max(0.0, (time_s - 60.0) / 10.0))
        speed = start + change * u**3 * (10.0 - 15.0 * u + 6.0 * u**2)
        accel = change * 3.0 * u**2 * (1.0 - u)**2
        jerk = change * 0.6 * u * (1.0 - u) * (1.0 - 2.0 * u)
        current = (mechanical.inertia_kg_m2 * accel + mechanical.c * speed) / torque_constant
        current_rate = (mechanical.inertia_kg_m2 * jerk + mechanical.c * accel) / torque_constant
        return (electrical.k_emf_v_s * speed + electrical.resistance_ohm * current
                + electrical.inductance_h * current_rate)

    return voltage
