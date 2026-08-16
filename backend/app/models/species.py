"""SQLAlchemy model for Tree Species."""

from sqlalchemy import Column, Integer, String, Float
from app.core.database import Base


class Species(Base):
    """Represents a tree species and its silvicultural / carbon sequestration attributes."""

    __tablename__ = "species"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    common_name = Column(String(255), nullable=False, index=True, doc="Common vernacular name")
    scientific_name = Column(String(255), nullable=False, index=True, doc="Botanical scientific name")
    native_status = Column(String(100), nullable=True, doc="Native / Naturalized / Introduced status")
    water_requirement = Column(String(100), nullable=True, doc="Low / Moderate / High water requirement")
    carbon_sequestration_rate = Column(
        Float,
        nullable=True,
        doc="Average annual carbon sequestration rate (kg CO2e/tree/year)",
    )
    survival_rate = Column(
        Float,
        nullable=True,
        doc="Expected baseline sapling survival rate (0.0 - 1.0)",
    )

    def __repr__(self) -> str:
        return f"<Species(id={self.id}, common_name='{self.common_name}', scientific_name='{self.scientific_name}')>"
