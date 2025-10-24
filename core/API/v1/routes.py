from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from core.schemas import Organization, Activity, Building
from core.crud import (
    get_organization_by_id,
    get_all_organizations,
    get_buildings,
    get_activities,
    search_organizations,
)
from core.database import get_db

router = APIRouter(prefix="/api/v1")


@router.get("/organizations/{organization_id}", response_model=Organization)
async def get_organization(organization_id: int, db: Session = Depends(get_db)):
    org = get_organization_by_id(db, organization_id)
    if org is None:
        raise HTTPException(status_code=404, detail="Организация не найдена")
    return org


@router.get("/organizations", response_model=list[Organization])
async def list_organizations(
    building_id: int = None,
    building_address: str = None,
    activity_id: int = None,
    name: str = None,
    latitude: float = None,
    longitude: float = None,
    radius_meters: float = None,
    activity_tree: str = None,
    db: Session = Depends(get_db),
):
    return get_all_organizations(
        db,
        building_id=building_id,
        building_address=building_address,
        activity_id=activity_id,
        name=name,
        latitude=latitude,
        longitude=longitude,
        radius_meters=radius_meters,
        activity_tree=activity_tree,
    )


@router.get("/organizations/search", response_model=list[Organization])
async def search_orgs(
    building_id: int = None,
    building_address: str = None,
    activity_id: int = None,
    name: str = None,
    latitude: float = None,
    longitude: float = None,
    radius_meters: float = None,
    activity_tree: str = None,
    db: Session = Depends(get_db),
):
    return search_organizations(
        db,
        building_id=building_id,
        building_address=building_address,
        activity_id=activity_id,
        name=name,
        latitude=latitude,
        longitude=longitude,
        radius_meters=radius_meters,
        activity_tree=activity_tree,
    )


@router.get("/buildings", response_model=list[Building])
async def list_buildings(db: Session = Depends(get_db)):
    return get_buildings(db)


@router.get("/activities", response_model=list[Activity])
async def list_activities(max_level: int = 2, db: Session = Depends(get_db)):
    return get_activities(db, max_level=max_level)
