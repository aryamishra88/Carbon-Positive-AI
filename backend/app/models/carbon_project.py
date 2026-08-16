"""SQLAlchemy model for Carbon Projects."""

from sqlalchemy import Column, Integer, String, Float
from sqlalchemy.orm import relationship
from app.core.database import Base


class CarbonProject(Base):
    """Represents a carbon offset / positive afforestation project storing calculation outputs."""

    __tablename__ = "carbon_projects"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(255), nullable=False, index=True, doc="Project name")
    region = Column(String(255), nullable=True, doc="Target geographic region / state / district")
    annual_emissions = Column(Float, nullable=False, doc="Estimated annual baseline emissions (tCO2e/year)")
    carbon_target = Column(Float, nullable=False, doc="Required annual carbon sequestration target (tCO2e/year)")
    trees_required = Column(Integer, nullable=False, doc="Estimated total trees required for planting")

    # Relationships
    plantation_sites = relationship(
        "PlantationSite",
        back_populates="project",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    def __repr__(self) -> str:
        return f"<CarbonProject(id={self.id}, name='{self.name}', trees_required={self.trees_required})>"
