"""SQLAlchemy model for Administrative Disputes."""

from sqlalchemy import Column, Integer, String, Float
from geoalchemy2 import Geometry
from app.core.database import Base


class AdministrativeDispute(Base):
    """Represents an inter-state disputed territorial boundary with PostGIS geometry."""

    __tablename__ = "administrative_disputes"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    source_objectid = Column(
        Integer,
        nullable=False,
        doc="Original OBJECTID from Survey of India dataset",
    )
    name = Column(
        String(255),
        nullable=False,
        doc="Official disputed area label (e.g. DISPUTED (MADHYA PRADESH & GUJARAT))",
    )
    code = Column(
        String(50),
        unique=True,
        index=True,
        nullable=False,
        doc="Deterministic dispute identifier code (e.g. DISP_MP_GJ)",
    )
    geometry = Column(
        Geometry(geometry_type="MULTIPOLYGON", srid=4326, spatial_index=True),
        nullable=True,
        doc="PostGIS MultiPolygon boundary in EPSG:4326",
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

    def __repr__(self) -> str:
        return f"<AdministrativeDispute(id={self.id}, code='{self.code}', name='{self.name}')>"
