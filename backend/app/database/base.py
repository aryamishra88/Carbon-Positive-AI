"""Base declaration and metadata registry for SQLAlchemy and Alembic."""

from app.core.database import Base
from app.models.state import State
from app.models.district import District
from app.models.administrative_dispute import AdministrativeDispute
from app.models.species import Species
from app.models.carbon_project import CarbonProject
from app.models.plantation_site import PlantationSite

__all__ = [
    "Base",
    "State",
    "District",
    "AdministrativeDispute",
    "Species",
    "CarbonProject",
    "PlantationSite",
]
