"""Configurable Emission and Sequestration Factors.

NOTE: These values represent prototype baseline assumptions used for illustrative
modeling. They are configurable parameters and should NOT be construed as official
static Indian national environmental standards.
"""

from typing import Dict, Any


class EmissionFactors:
    """Configurable prototype emission factors."""

    # Grid Electricity emission factor (kg CO2e / kWh)
    # Prototype baseline inspired by approximate Indian national grid averages (CEA)
    ELECTRICITY_KG_CO2_PER_KWH: float = 0.82

    # Liquefied Petroleum Gas (LPG) emission factor (kg CO2e / kg)
    LPG_KG_CO2_PER_KG: float = 2.983

    # Passenger Petrol Vehicle composite factor (kg CO2e / km)
    PETROL_KG_CO2_PER_KM: float = 0.142

    # Passenger / Transport Diesel Vehicle composite factor (kg CO2e / km)
    DIESEL_KG_CO2_PER_KM: float = 0.171

    # Municipal Solid Waste per capita annual factor (kg CO2e / person / year)
    WASTE_KG_CO2_PER_CAPITA_YEAR: float = 115.0

    # Default annual carbon sequestration per mature native tree (kg CO2e / tree / year)
    DEFAULT_TREE_SEQUESTRATION_KG_YEAR: float = 22.0

    # Default sapling survival rate (0.0 to 1.0)
    DEFAULT_SURVIVAL_RATE: float = 0.75

    # Target multipliers
    TARGET_MULTIPLIERS: Dict[str, float] = {
        "neutral": 1.0,
        "positive_20": 1.2,
        "positive_50": 1.5,
    }

    DISCLAIMER: str = (
        "Calculations use configurable prototype emission factors for decision support "
        "and scenario analysis. They are not official statutory or regulatory values."
    )

    @classmethod
    def get_summary(cls) -> Dict[str, Any]:
        """Returns a serializable dictionary of all configured baseline factors."""
        return {
            "electricity_kg_co2_per_kwh": cls.ELECTRICITY_KG_CO2_PER_KWH,
            "lpg_kg_co2_per_kg": cls.LPG_KG_CO2_PER_KG,
            "petrol_kg_co2_per_km": cls.PETROL_KG_CO2_PER_KM,
            "diesel_kg_co2_per_km": cls.DIESEL_KG_CO2_PER_KM,
            "waste_kg_co2_per_capita_year": cls.WASTE_KG_CO2_PER_CAPITA_YEAR,
            "default_tree_sequestration_kg_year": cls.DEFAULT_TREE_SEQUESTRATION_KG_YEAR,
            "default_survival_rate": cls.DEFAULT_SURVIVAL_RATE,
            "target_multipliers": cls.TARGET_MULTIPLIERS,
            "disclaimer": cls.DISCLAIMER,
        }


emission_factors = EmissionFactors()
