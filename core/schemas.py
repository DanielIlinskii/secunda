from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel, ConfigDict


class Activity(BaseModel):
    id: int
    name: str
    parent_id: Optional[int]
    level: int
    created_at: Optional[datetime]
    children: List["Activity"] = []

    model_config = ConfigDict(from_attributes=True)


Activity.model_rebuild()


class OrganizationPhone(BaseModel):
    id: int
    organization_id: int
    phone_number: str

    model_config = ConfigDict(from_attributes=True)


class Building(BaseModel):
    id: int
    address: str
    latitude: float
    longitude: float
    created_at: Optional[datetime]

    model_config = ConfigDict(from_attributes=True)


class Organization(BaseModel):
    id: int
    name: str
    building_id: int
    created_at: Optional[datetime]
    building: Optional[Building]
    phones: List[OrganizationPhone] = []
    activities: List[Activity] = []

    model_config = ConfigDict(from_attributes=True)
