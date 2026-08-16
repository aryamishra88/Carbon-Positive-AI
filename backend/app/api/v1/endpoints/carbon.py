from fastapi import APIRouter, HTTPException, status
from app.schemas.carbon import (
    CarbonCalculateRequest,
    CarbonCalculateResponse,
    CarbonTargetRequest,
    CarbonTargetResponse,
    TreeCalculateRequest,
    TreeCalculateResponse,
)
from app.services.carbon_service import carbon_service
from app.core.emission_factors import emission_factors

router = APIRouter()


@router.post(
    "/carbon/calculate",
    response_model=CarbonCalculateResponse,
    status_code=status.HTTP_200_OK,
    summary="Calculate Annual Carbon Footprint",
    description="Calculates estimated annual carbon emissions across electricity, LPG, transport, waste, and additional activities.",
    tags=["Carbon Calculator"],
)
async def calculate_carbon_footprint(payload: CarbonCalculateRequest) -> CarbonCalculateResponse:
    """Calculate annual carbon footprint with categorization."""
    try:
        return carbon_service.calculate_footprint(payload)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Error calculating carbon footprint: {str(e)}",
        )


@router.post(
    "/carbon/target",
    response_model=CarbonTargetResponse,
    status_code=status.HTTP_200_OK,
    summary="Calculate Carbon Target & Sequestration Requirement",
    description="Calculates the annual sequestration target required to achieve Net-Zero (neutral), +20% Carbon Positive, or +50% Carbon Positive.",
    tags=["Carbon Calculator"],
)
async def calculate_carbon_target(payload: CarbonTargetRequest) -> CarbonTargetResponse:
    """Calculate annual sequestration target."""
    try:
        return carbon_service.calculate_target(payload)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Error calculating carbon target: {str(e)}",
        )


@router.post(
    "/trees/calculate",
    response_model=TreeCalculateResponse,
    status_code=status.HTTP_200_OK,
    summary="Calculate Required Tree Planting Count",
    description="Calculates the number of trees required to meet an annual sequestration target, accounting for survival rate and growth assumptions.",
    tags=["Afforestation Calculator"],
)
async def calculate_trees_required(payload: TreeCalculateRequest) -> TreeCalculateResponse:
    """Calculate tree planting requirement."""
    try:
        return carbon_service.calculate_trees(payload)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Error calculating tree planting requirement: {str(e)}",
        )


@router.get(
    "/carbon/factors",
    summary="Get Configured Baseline Emission Factors",
    description="Retrieves the active prototype emission factors and tree sequestration constants.",
    tags=["Carbon Calculator"],
)
async def get_emission_factors():
    """Returns active prototype baseline assumptions."""
    return emission_factors.get_summary()
