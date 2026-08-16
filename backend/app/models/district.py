"""SQLAlchemy model for administrative Districts."""

from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from geoalchemy2 import Geometry
from app.core.database import Base


class District(Base):
    """Represents an administrative district belonging to a state with PostGIS geometry."""

    __tablename__ = "districts"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    state_id = Column(
        Integer,
        ForeignKey("states.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        doc="Foreign key referencing states.id",
    )
    name = Column(String(255), nullable=False, doc="District name")
    code = Column(String(50), nullable=True, index=True, doc="District identifier code")
    geometry = Column(
        Geometry(geometry_type="MULTIPOLYGON", srid=4326, spatial_index=True),
        nullable=True,
        doc="PostGIS MultiPolygon district boundary in EPSG:4326",
    )

    # Relationships
    state = relationship("State", back_populates="districts")

    def __repr__(self) -> str:
        return f"<District(id={self.id}, name='{self.name}', state_id={self.state_id})>"
