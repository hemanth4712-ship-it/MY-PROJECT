from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user, require_roles
from app.models.system import RoadClosure
from app.models.user import User
from app.schemas.operations import RoadClosureCreate, RoadClosureOut, RouteRequest
from app.services.route_service import compute_route

router = APIRouter(prefix="/routes", tags=["Route Intelligence"])


@router.post("/recommend")
def recommend_route(
    payload: RouteRequest,
    _user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    return compute_route(
        db,
        origin_lat=payload.origin_lat,
        origin_lon=payload.origin_lon,
        dest_lat=payload.dest_lat,
        dest_lon=payload.dest_lon,
        try_external_osrm=True,
    )


@router.get("/closures", response_model=list[RoadClosureOut])
def list_closures(
    _user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[RoadClosure]:
    return db.query(RoadClosure).order_by(RoadClosure.id.desc()).all()


@router.post("/closures", response_model=RoadClosureOut, status_code=status.HTTP_201_CREATED)
def create_closure(
    payload: RoadClosureCreate,
    _user: User = Depends(require_roles("admin", "coordinator")),
    db: Session = Depends(get_db),
) -> RoadClosure:
    rc = RoadClosure(**payload.model_dump(), is_active=True, is_simulated=False)
    db.add(rc)
    db.commit()
    db.refresh(rc)
    return rc


@router.patch("/closures/{closure_id}/toggle", response_model=RoadClosureOut)
def toggle_closure(
    closure_id: int,
    _user: User = Depends(require_roles("admin", "coordinator")),
    db: Session = Depends(get_db),
) -> RoadClosure:
    rc = db.query(RoadClosure).filter(RoadClosure.id == closure_id).first()
    if not rc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Road closure not found")
    rc.is_active = not rc.is_active
    db.commit()
    db.refresh(rc)
    return rc


@router.delete("/closures/{closure_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_closure(
    closure_id: int,
    _user: User = Depends(require_roles("admin", "coordinator")),
    db: Session = Depends(get_db),
) -> None:
    rc = db.query(RoadClosure).filter(RoadClosure.id == closure_id).first()
    if not rc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Road closure not found")
    db.delete(rc)
    db.commit()
