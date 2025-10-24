from sqlalchemy.orm import Session, joinedload
from sqlalchemy import or_, and_
from sqlalchemy.sql import func
from core.models import Organization, Activity, OrganizationPhone, Building
from core.schemas import (
    Organization as OrgSchema,
    Activity as ActivitySchema,
    OrganizationPhone as PhoneSchema,
    Building as BuildingSchema,
)
from sqlalchemy import select


def activity_to_schema(activity: Activity) -> ActivitySchema:
    try:
        children = list(activity.children)
    except TypeError:
        children = []
    return ActivitySchema(
        id=activity.id,
        name=activity.name,
        parent_id=activity.parent_id,
        level=activity.level,
        created_at=activity.created_at,
        children=[activity_to_schema(child) for child in children],
    )


def building_to_schema(building: Building) -> BuildingSchema:
    return BuildingSchema(
        id=building.id,
        address=building.address,
        latitude=building.latitude,
        longitude=building.longitude,
        created_at=building.created_at,
    )


def phone_to_schema(phone: OrganizationPhone) -> PhoneSchema:
    return PhoneSchema(
        id=phone.id,
        organization_id=phone.organization_id,
        phone_number=phone.phone_number,
    )


def organization_to_schema(org: Organization) -> OrgSchema:
    return OrgSchema(
        id=org.id,
        name=org.name,
        building_id=org.building_id,
        created_at=org.created_at,
        building=building_to_schema(org.building) if org.building else None,
        phones=[phone_to_schema(phone) for phone in org.phones],
        activities=[activity_to_schema(act) for act in org.activities],
    )


def get_organization_by_id(db: Session, org_id: int) -> OrgSchema | None:
    org = (
        db.query(Organization)
        .options(
            joinedload(Organization.building),
            joinedload(Organization.phones),
            joinedload(Organization.activities).joinedload(Activity.children),
        )
        .filter(Organization.id == org_id)
        .first()
    )
    return organization_to_schema(org) if org else None


def get_all_organizations(
    db: Session,
    building_id=None,
    building_address=None,
    activity_id=None,
    name=None,
    latitude=None,
    longitude=None,
    radius_meters=None,
    activity_tree=None,
):
    query = db.query(Organization)

    if any([building_address, latitude, longitude, radius_meters]):
        query = query.join(Building)
    if building_id:
        query = query.filter(Organization.building_id == building_id)
    if building_address:
        query = query.filter(Building.address.ilike(f"%{building_address}%"))
    if latitude and longitude and radius_meters:
        query = query.filter(
            func.acos(
                func.sin(func.radians(Building.latitude))
                * func.sin(func.radians(float(latitude)))
                + func.cos(func.radians(Building.latitude))
                * func.cos(func.radians(float(latitude)))
                * func.cos(
                    func.radians(Building.longitude) - func.radians(float(longitude))
                )
            )
            * 6371000
            <= float(radius_meters)
        )
    if activity_id:
        query = query.join(Organization.activities).filter(Activity.id == activity_id)
    if activity_tree:
        ids = get_activity_tree_ids(db, activity_tree)
        query = query.join(Organization.activities).filter(Activity.id.in_(ids))
    if name:
        query = query.filter(Organization.name.ilike(f"%{name}%"))

    orgs = query.options(
        joinedload(Organization.building),
        joinedload(Organization.phones),
        joinedload(Organization.activities).joinedload(Activity.children),
    ).all()
    return [organization_to_schema(org) for org in orgs]


def get_activity_tree_ids(db: Session, activity_name: str):
    root = db.query(Activity).filter(Activity.name == activity_name).first()
    if not root:
        return []
    result = []

    def collect_children(node):
        result.append(node.id)
        for child in node.children:
            collect_children(child)

    collect_children(root)
    return result


def search_organizations(db: Session, **kwargs):
    return get_all_organizations(db, **kwargs)


def get_buildings(db: Session):
    builds = db.query(Building).all()
    return [building_to_schema(b) for b in builds]


def get_activities(db: Session, max_level=2):
    acts = db.query(Activity).filter(Activity.level <= max_level).all()
    return [activity_to_schema(a) for a in acts]
