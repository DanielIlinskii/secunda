from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    ForeignKey,
    DateTime,
    CheckConstraint,
    Table,
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from core.database import Base

org_activities = Table(
    "organization_activities",
    Base.metadata,
    Column(
        "organization_id",
        Integer,
        ForeignKey("organizations.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "activity_id",
        Integer,
        ForeignKey("activities.id", ondelete="CASCADE"),
        primary_key=True,
    ),
)


class Building(Base):
    __tablename__ = "buildings"

    id = Column(Integer, primary_key=True, index=True)
    address = Column(String(500), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    organizations = relationship(
        "Organization", back_populates="building", cascade="all, delete-orphan"
    )


class Activity(Base):
    __tablename__ = "activities"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False, unique=True, index=True)
    parent_id = Column(
        Integer, ForeignKey("activities.id", ondelete="CASCADE"), nullable=True
    )
    level = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    __table_args__ = (
        CheckConstraint("level >= 0 AND level <= 2", name="check_max_depth"),
    )

    children = relationship(
        "Activity", backref="parent", remote_side=[id], cascade="all, delete-orphan", single_parent=True
    )

    organizations = relationship(
        "Organization", secondary=org_activities, back_populates="activities"
    )


class Organization(Base):
    __tablename__ = "organizations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(300), nullable=False, index=True)
    building_id = Column(
        Integer, ForeignKey("buildings.id", ondelete="CASCADE"), nullable=False
    )
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    building = relationship("Building", back_populates="organizations")
    phones = relationship(
        "OrganizationPhone", back_populates="organization", cascade="all, delete-orphan"
    )
    activities = relationship(
        "Activity", secondary=org_activities, back_populates="organizations"
    )


class OrganizationPhone(Base):
    __tablename__ = "organization_phones"

    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(
        Integer, ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False
    )
    phone_number = Column(String(20), nullable=False)

    organization = relationship("Organization", back_populates="phones")
