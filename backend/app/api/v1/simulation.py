from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user, require_roles
from app.models.system import SimulationSession
from app.models.user import User
from app.schemas.operations import SimulationSessionOut, SimulationStartRequest
from app.simulation.engine import (
    pause_simulation,
    reset_simulation,
    resume_simulation,
    start_simulation,
    step_simulation,
)
from app.simulation.scenarios import SCENARIOS

router = APIRouter(prefix="/simulation", tags=["Disaster Simulation"])


@router.get("/scenarios")
def list_scenarios(_user: User = Depends(get_current_user)) -> list[dict]:
    return [
        {
            "key": s["key"],
            "name": s["name"],
            "category": s["category"],
            "severity": s["severity"],
            "weather": s["weather"],
            "emergencies_count": len(s["emergencies"]),
            "closures_count": len(s["road_closures"]),
        }
        for s in SCENARIOS.values()
    ]


@router.get("/sessions", response_model=list[SimulationSessionOut])
def list_sessions(
    _user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[SimulationSession]:
    return db.query(SimulationSession).order_by(SimulationSession.id.desc()).limit(15).all()


@router.get("/current", response_model=Optional[SimulationSessionOut])
def get_current_session(
    _user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Optional[SimulationSession]:
    return (
        db.query(SimulationSession)
        .filter(SimulationSession.status != "reset")
        .order_by(SimulationSession.id.desc())
        .first()
    )


@router.post("/start", response_model=SimulationSessionOut, status_code=status.HTTP_201_CREATED)
def start(
    payload: SimulationStartRequest,
    user: User = Depends(require_roles("admin", "coordinator")),
    db: Session = Depends(get_db),
) -> SimulationSession:
    return start_simulation(db, scenario_key=payload.scenario_key, user=user)


@router.post("/{session_id}/pause", response_model=SimulationSessionOut)
def pause(
    session_id: int,
    user: User = Depends(require_roles("admin", "coordinator")),
    db: Session = Depends(get_db),
) -> SimulationSession:
    return pause_simulation(db, session_id=session_id, user=user)


@router.post("/{session_id}/resume", response_model=SimulationSessionOut)
def resume(
    session_id: int,
    user: User = Depends(require_roles("admin", "coordinator")),
    db: Session = Depends(get_db),
) -> SimulationSession:
    return resume_simulation(db, session_id=session_id, user=user)


@router.post("/{session_id}/step", response_model=SimulationSessionOut)
def step(
    session_id: int,
    user: User = Depends(require_roles("admin", "coordinator")),
    db: Session = Depends(get_db),
) -> SimulationSession:
    return step_simulation(db, session_id=session_id, user=user)


@router.post("/{session_id}/reset", response_model=SimulationSessionOut)
def reset(
    session_id: int,
    user: User = Depends(require_roles("admin", "coordinator")),
    db: Session = Depends(get_db),
) -> SimulationSession:
    return reset_simulation(db, session_id=session_id, user=user)


@router.get("/{session_id}/report")
def get_report(
    session_id: int,
    _user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    session = db.query(SimulationSession).filter(SimulationSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Simulation session not found")
    return {
        "session_code": session.session_code,
        "scenario_name": session.scenario_name,
        "status": session.status,
        "report": session.report_json,
        "logs": (session.state_json or {}).get("logs", []),
    }
