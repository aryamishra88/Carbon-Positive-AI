import math
from typing import Dict
from app.core.emission_factors import emission_factors
from app.schemas.carbon import (
    CarbonCalculateRequest,
    CarbonCalculateResponse,
    CarbonTargetRequest,
    CarbonTargetResponse,
    TreeCalculateRequest,
    TreeCalculateResponse,
    TargetType,
)


class CarbonService:
    """Modular service handling carbon footprint, targets, and afforestation tree computations."""

    @staticmethod
    def calculate_footprint(data: CarbonCalculateRequest) -> CarbonCalculateResponse:
        """Calculates estimated annual carbon footprint across energy, transport, waste, and additional sources."""
        # Convert kg CO2e to metric tons CO2e (tCO2e)
        electricity_tco2e = (data.electricity_kwh_year * emission_factors.ELECTRICITY_KG_CO2_PER_KWH) / 1000.0
        lpg_tco2e = (data.lpg_kg_year * emission_factors.LPG_KG_CO2_PER_KG) / 1000.0
        petrol_tco2e = (data.petrol_km_year * emission_factors.PETROL_KG_CO2_PER_KM) / 1000.0
        diesel_tco2e = (data.diesel_km_year * emission_factors.DIESEL_KG_CO2_PER_KM) / 1000.0
        waste_tco2e = (data.population * emission_factors.WASTE_KG_CO2_PER_CAPITA_YEAR) / 1000.0
        additional_tco2e = float(data.additional_emissions)

        total_tco2e = (
            electricity_tco2e
            + lpg_tco2e
            + petrol_tco2e
            + diesel_tco2e
            + waste_tco2e
            + additional_tco2e
        )

        # Compute breakdown percentages
        breakdown = {}
        if total_tco2e > 0:
            breakdown = {
                "electricity": round((electricity_tco2e / total_tco2e) * 100, 1),
                "lpg": round((lpg_tco2e / total_tco2e) * 100, 1),
                "petrol": round((petrol_tco2e / total_tco2e) * 100, 1),
                "diesel": round((diesel_tco2e / total_tco2e) * 100, 1),
                "waste": round((waste_tco2e / total_tco2e) * 100, 1),
                "additional": round((additional_tco2e / total_tco2e) * 100, 1),
            }

        return CarbonCalculateResponse(
            electricity_emissions=round(electricity_tco2e, 3),
            lpg_emissions=round(lpg_tco2e, 3),
            petrol_emissions=round(petrol_tco2e, 3),
            diesel_emissions=round(diesel_tco2e, 3),
            waste_emissions=round(waste_tco2e, 3),
            additional_emissions=round(additional_tco2e, 3),
            total_estimated_emissions=round(total_tco2e, 3),
            unit="tCO2e/year",
            breakdown_percentages=breakdown,
            disclaimer=emission_factors.DISCLAIMER,
        )

    @staticmethod
    def calculate_target(data: CarbonTargetRequest) -> CarbonTargetResponse:
        """Calculates required annual sequestration target and carbon gap for a chosen ambition."""
        multiplier = emission_factors.TARGET_MULTIPLIERS.get(data.target_type.value, 1.0)
        required_target = round(data.total_annual_emissions * multiplier, 3)
        carbon_gap = round(required_target, 3)

        descriptions = {
            TargetType.NEUTRAL: "Net-Zero / Carbon-Neutral: Sequester 100% of generated emissions annually.",
            TargetType.POSITIVE_20: "Carbon-Positive (+20%): Sequester 120% of emissions to generate a net 20% atmospheric removal surplus.",
            TargetType.POSITIVE_50: "Carbon-Positive (+50%): High-ambition ecological restoration sequestering 150% of emissions annually.",
        }

        return CarbonTargetResponse(
            annual_emissions=round(data.total_annual_emissions, 3),
            target_type=data.target_type.value,
            target_multiplier=multiplier,
            required_annual_sequestration_target=required_target,
            carbon_gap=carbon_gap,
            unit="tCO2e/year",
            description=descriptions.get(data.target_type, "Custom carbon ambition target."),
        )

    @staticmethod
    def calculate_trees(data: TreeCalculateRequest) -> TreeCalculateResponse:
        """Calculates effective sequestration per sapling and estimated trees to plant accounting for mortality."""
        effective_sequestration_kg = (
            data.estimated_annual_sequestration_per_tree * data.expected_survival_rate
        )
        effective_sequestration_tco2e = effective_sequestration_kg / 1000.0

        # Convert target from tCO2e to kg CO2e for precise integer tree count calculation
        target_kg = data.carbon_target * 1000.0

        if effective_sequestration_kg > 0:
            trees_required = math.ceil(target_kg / effective_sequestration_kg)
        else:
            trees_required = 0

        surviving_trees = math.floor(trees_required * data.expected_survival_rate)

        notes = (
            f"Calculated assuming an average baseline of {data.estimated_annual_sequestration_per_tree} kg CO2e/tree/year "
            f"and an expected sapling survival rate of {int(data.expected_survival_rate * 100)}%. "
            f"Planting {trees_required:,} trees provides a buffer for expected mortality."
        )

        return TreeCalculateResponse(
            carbon_target=round(data.carbon_target, 3),
            estimated_annual_sequestration_per_tree_kg=round(data.estimated_annual_sequestration_per_tree, 2),
            expected_survival_rate=round(data.expected_survival_rate, 2),
            effective_sequestration_per_planted_tree=round(effective_sequestration_kg, 2),
            effective_sequestration_per_planted_tree_tco2e=round(effective_sequestration_tco2e, 5),
            estimated_number_trees_required=trees_required,
            surviving_trees_at_maturity=surviving_trees,
            unit="trees",
            assumptions_note=notes,
        )


carbon_service = CarbonService()
