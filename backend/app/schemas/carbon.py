from enum import Enum
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field, field_validator


class TargetType(str, Enum):
    """Supported carbon target ambitions."""

    NEUTRAL = "neutral"
    POSITIVE_20 = "positive_20"
    POSITIVE_50 = "positive_50"


class CarbonCalculateRequest(BaseModel):
    """Request schema for calculating annual carbon footprint."""

    electricity_kwh_year: float = Field(
        ...,
        ge=0,
        description="Annual electricity consumption in kilowatt-hours (kWh)",
        example=3600.0,
    )
    lpg_kg_year: float = Field(
        ...,
        ge=0,
        description="Annual LPG consumption in kilograms (kg)",
        example=170.0,
    )
    petrol_km_year: float = Field(
        ...,
        ge=0,
        description="Annual travel distance with petrol vehicle in kilometers (km)",
        example=6000.0,
    )
    diesel_km_year: float = Field(
        ...,
        ge=0,
        description="Annual travel distance with diesel vehicle in kilometers (km)",
        example=2000.0,
    )
    population: int = Field(
        default=1,
        ge=1,
        description="Number of individuals/residents for per-capita waste calculation",
        example=4,
    )
    additional_emissions: float = Field(
        default=0.0,
        ge=0,
        description="Optional additional annual emissions in metric tons of CO2e (tCO2e)",
        example=0.5,
    )


class CarbonCalculateResponse(BaseModel):
    """Response schema returning categorized and total annual carbon footprint."""

    electricity_emissions: float = Field(..., description="Electricity emissions in tCO2e/year")
    lpg_emissions: float = Field(..., description="LPG emissions in tCO2e/year")
    petrol_emissions: float = Field(..., description="Petrol transport emissions in tCO2e/year")
    diesel_emissions: float = Field(..., description="Diesel transport emissions in tCO2e/year")
    waste_emissions: float = Field(..., description="Municipal solid waste emissions in tCO2e/year")
    additional_emissions: float = Field(..., description="Additional emissions in tCO2e/year")
    total_estimated_emissions: float = Field(..., description="Total annual emissions in tCO2e/year")
    unit: str = Field(default="tCO2e/year", description="Measurement unit")
    breakdown_percentages: Optional[Dict[str, float]] = Field(
        default=None, description="Percentage contribution of each source"
    )
    disclaimer: str = Field(..., description="Prototype calculation disclaimer")


class CarbonTargetRequest(BaseModel):
    """Request schema for calculating required afforestation sequestration targets."""

    total_annual_emissions: float = Field(
        ...,
        gt=0,
        description="Total annual emissions in metric tons of CO2e (tCO2e/year)",
        example=5.84,
    )
    target_type: TargetType = Field(
        ...,
        description="Target ambition: 'neutral' (100% offset), 'positive_20' (120% offset), 'positive_50' (150% offset)",
        example=TargetType.POSITIVE_20,
    )


class CarbonTargetResponse(BaseModel):
    """Response schema for carbon sequestration target."""

    annual_emissions: float = Field(..., description="Input annual emissions in tCO2e/year")
    target_type: str = Field(..., description="Selected ambition type")
    target_multiplier: float = Field(..., description="Multiplier applied to emissions")
    required_annual_sequestration_target: float = Field(
        ..., description="Required annual sequestration target in tCO2e/year"
    )
    carbon_gap: float = Field(
        ..., description="Net carbon sequestration required to achieve target in tCO2e/year"
    )
    unit: str = Field(default="tCO2e/year", description="Measurement unit")
    description: str = Field(..., description="Target explanation summary")


class TreeCalculateRequest(BaseModel):
    """Request schema for calculating tree planting requirements."""

    carbon_target: float = Field(
        ...,
        gt=0,
        description="Annual carbon sequestration target in metric tons of CO2e (tCO2e/year)",
        example=7.008,
    )
    estimated_annual_sequestration_per_tree: float = Field(
        default=22.0,
        gt=0,
        description="Estimated annual sequestration per mature tree in kg CO2e/tree/year",
        example=22.0,
    )
    expected_survival_rate: float = Field(
        default=0.75,
        gt=0,
        le=1.0,
        description="Expected sapling survival rate as a decimal between 0.01 and 1.0 (e.g. 0.75 for 75%)",
        example=0.75,
    )

    @field_validator("expected_survival_rate")
    @classmethod
    def validate_survival_rate(cls, v: float) -> float:
        if v <= 0 or v > 1.0:
            raise ValueError("Expected survival rate must be between 0.01 and 1.00 (1% to 100%)")
        return v


class TreeCalculateResponse(BaseModel):
    """Response schema for required trees and effective sequestration."""

    carbon_target: float = Field(..., description="Target carbon sequestration in tCO2e/year")
    estimated_annual_sequestration_per_tree_kg: float = Field(
        ..., description="Base sequestration per tree in kg CO2e/year"
    )
    expected_survival_rate: float = Field(
        ..., description="Survival rate applied (e.g., 0.75 for 75%)"
    )
    effective_sequestration_per_planted_tree: float = Field(
        ..., description="Effective annual sequestration per planted sapling in kg CO2e/year"
    )
    effective_sequestration_per_planted_tree_tco2e: float = Field(
        ..., description="Effective annual sequestration per planted sapling in tCO2e/year"
    )
    estimated_number_trees_required: int = Field(
        ..., description="Total number of saplings to plant accounting for mortality"
    )
    surviving_trees_at_maturity: int = Field(
        ..., description="Expected number of mature surviving trees"
    )
    unit: str = Field(default="trees", description="Count unit")
    assumptions_note: str = Field(..., description="Calculation assumptions and guidance")
