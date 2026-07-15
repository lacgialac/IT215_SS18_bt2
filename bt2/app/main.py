from fastapi import FastAPI
from app.database import Base, engine
from app.routers import students, workshops, registrations

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Workshop Registration API")

app.include_router(students.router)
app.include_router(workshops.router)
app.include_router(registrations.router)