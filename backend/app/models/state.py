"""SQLAlchemy model for administrative States."""

from sqlalchemy import Column, Integer, String, Boolean, Float
from sqlalchemy.orm import relationship
from geoalchemy2 import Geometry
from app.core.database import Base


class State(Base):
    """Represents an administrative state with PostGIS geometry."""

    __tablename__ = "states"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(255), nullable=False, doc="Official state name")
    code = Column(String(50), unique=True, index=True, nullable=False, doc="State identifier/code (e.g. IN-KA)")
    geometry = Column(
        Geometry(geometry_type="MULTIPOLYGON", srid=4326, spatial_index=True),
        nullable=True,
        doc="PostGIS MultiPolygon boundary in EPSG:4326",
    )
    is_union_territory = Column(
        Boolean,
        nullable=False,
        default=False,
        doc="True if administrative unit is a Union Territory",
    )
    is_disputed = Column(
        Boolean,
        nullable=False,
        default=False,
        doc="True if administrative polygon represents an inter-state disputed area",
    )
    source_objectid = Column(
        Integer,
        nullable=True,
        doc="Original OBJECTID from Survey of India dataset",
    )
    area_sq_km = Column(
        Float,
        nullable=True,
        doc="Total geographic area in square kilometres calculated from source projected CRS",
    )
    source = Column(
        String(255),
        nullable=True,
        default="Survey of India",
        doc="Authoritative dataset provenance",
    )

    # Relationships
    districts = relationship(
        "District",
        back_populates="state",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    def __repr__(self) -> str:
        return f"<State(id={self.id}, code='{self.code}', name='{self.name}')>"
