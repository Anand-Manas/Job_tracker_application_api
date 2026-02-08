from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError
import json

from app.models.schemas import ApplicationCreate, ApplicationResponse
from app.services.application_service import create_application, get_all_applications
from app.core.database import get_db
from app.core.config import SECRET_KEY, ALGORITHM
from app.core.cache import redis_client
from app.tasks.activity import log_activity
from app.core.rate_limiter import rate_limit

router = APIRouter(
    prefix="/applications",
    tags=["Applications"],
    dependencies=[Depends(rate_limit)]
)
security = HTTPBearer()


@router.get("/")
def list_apps(db=Depends(get_db)):
    # ✅ SAFE REDIS READ
    if redis_client:
        cached = redis_client.get("applications")
        if cached:
            return json.loads(cached)

    apps = get_all_applications(db)

    response = [
        {
            "id": a.id,
            "company": a.company,
            "position": a.position,
            "status": a.status
        }
        for a in apps
    ]

    # ✅ SAFE REDIS WRITE
    if redis_client:
        redis_client.setex(
            "applications",
            60,
            json.dumps(response)
        )

    return response


@router.post("/", response_model=ApplicationResponse, status_code=201)
def create_app(
    data: ApplicationCreate,
    background_tasks: BackgroundTasks,
    db=Depends(get_db)
):
    app = create_application(db, data)

    background_tasks.add_task(
        log_activity,
        data.company,
        data.position
    )

    # ✅ SAFE CACHE INVALIDATION
    if redis_client:
        redis_client.delete("applications")

    return app


@router.get("/secure")
def secure_route(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    token = credentials.credentials

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    return {
        "user": payload.get("sub"),
        "message": "Access granted"
    }
