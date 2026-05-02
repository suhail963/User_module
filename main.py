from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Import all the routers we just built
import routes.auth_router



from routes.auth_router import router as auth_router

from routes.user_router import router as user_router
from routes.address_router import router as address_router
from routes.verification_router import router as verification_router
from routes.admin_router import router as admin_router
from database import engine, Base

# Create database tables (In production, use Alembic migrations instead!)


app = FastAPI(
    title="User Management API",
    description="Core Authentication, Profile, and RBAC APIs",
    version="1.0.0"
)
@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)

# Configure CORS so your frontend can communicate with the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Change to specific domains in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register the routers
app.include_router(auth_router)
app.include_router(user_router)
app.include_router(address_router)
app.include_router(verification_router)
app.include_router(admin_router)

@app.get("/health")
def health_check():
    return {"status": "ok", "service": "user_module"}