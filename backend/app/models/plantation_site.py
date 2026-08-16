"""SQLAlchemy model for Plantation Sites."""

from sqlalchemy import Column, Integer, Float, ForeignKey
from sqlalchemy.orm import relationship
from geoalchemy2 import Geometry
from app.core.database import Base


class PlantationSite(Base):
    """Represents a candidate or active plantation parcel with PostGIS Point geometry."""

    __tablename__ = "plantation_sites"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    project_id = Column(
        Integer,
        ForeignKey("carbon_projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        doc="Foreign key referencing carbon_projects.id",
    )
    latitude = Column(Float, nullable=False, doc="WGS84 Latitude")
    longitude = Column(Float, nullable=False, doc="WGS84 Longitude")
    area = Column(Float, nullable=True, doc="Plantation area in hectares")
    suitability_score = Column(Float, nullable=True, doc="Composite ecological suitability score (0.0 - 1.0)")
    geometry = Column(
        Geometry(geometry_type="POINT", srid=4326, spatial_index=True),
        nullable=True,
        doc="PostGIS Point geometry in EPSG:4326 with POINT(longitude latitude) convention",
    )

    # Relationships
    project = relationship("CarbonProject", back_populates="plantation_sites")

    def __repr__(self) -> str:
        return f"<PlantationSite(id={self.id}, project_id={self.project_id}, lat={self.latitude}, lon={self.longitude})>"
