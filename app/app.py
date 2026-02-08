from fastapi import FastAPI,Depends
from app.api.routes import applications, auth
from app.core.rate_limiter import rate_limit

app = FastAPI(dependencies=[Depends(rate_limit)])

app.include_router(applications.router)
app.include_router(auth.router)
