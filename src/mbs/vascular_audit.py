"""Approximate vascular pressure–volume mapping and systemic pressure budget."""
from __future__ import annotations


SYSTEMIC_PRESSURE_TERMS = {
    "central_venous_pressure_mmHg": ("P_vc", None),
    "aorta_to_arterial_drop_mmHg": ("P_ao", "P_sa"),
    "arterial_to_capillary_drop_mmHg": ("P_sa", "P_sc"),
    "capillary_to_venous_drop_mmHg": ("P_sc", "P_sv"),
    "venous_to_caval_drop_mmHg": ("P_sv", "P_vc"),
}


def systemic_pressure_terms(pressures):
    return {
        key: pressures[upstream] - (pressures[downstream] if downstream else 0.0)
        for key, (upstream, downstream) in SYSTEMIC_PRESSURE_TERMS.items()
    }


class ApproximateVolumePlant:
    def __init__(self, baseline, reduction_fraction, *, thoracic_mmHg=0.0):
        self.thoracic_mmHg = thoracic_mmHg
        self.plant = baseline.plant
        self.baseline_volume_ml = baseline.v_total_ml
        self.storage_nodes = self.plant.storage_nodes
        self.volume_rhs = self.plant.volume_rhs
        self.valve_flow_rhs = self.plant.valve_flow_rhs
        self.passive_flows = self.plant.passive_flows
        self.vascular_offsets = {
            node: values["V0"] for node, values in self.plant.base_vessels.items()
        }
        self.unstressed_total = sum(self.vascular_offsets.values())
        self.reduction_fraction = reduction_fraction

    def pressure_state(self, volumes_ml, time_s, scenario):
        removed = self.baseline_volume_ml - scenario["V_total_ml"]
        adjustment = min(self.reduction_fraction * max(removed, 0.0), self.unstressed_total)
        arterial_factor = scenario.get("experimental_arterial_elastance_factor", 1.0)
        if adjustment or arterial_factor != 1.0:
            volumes_ml = dict(volumes_ml)
        if adjustment:
            for node, unstressed in self.vascular_offsets.items():
                volumes_ml[node] += adjustment * unstressed / self.unstressed_total
        if arterial_factor != 1.0:
            for node in ("P_ao", "P_sa"):
                unstressed = self.vascular_offsets[node]
                volumes_ml[node] += (arterial_factor - 1.0) * (volumes_ml[node] - unstressed)
        pressures = self.plant.pressure_state(volumes_ml, time_s, scenario)
        if self.thoracic_mmHg:
            for node in ("P_ao", "P_vc", "P_la", "P_lv", "P_ra", "P_rv", "P_pa", "P_pc", "P_pu"):
                pressures[node] += self.thoracic_mmHg
        return pressures
