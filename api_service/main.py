from fastapi import FastAPI
from contextlib import asynccontextmanager
from apscheduler.schedulers.background import BackgroundScheduler
from api_service.routes import attendance, alerts

# Setup the scheduler
scheduler = BackgroundScheduler()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Start the scheduler when FastAPI starts
    from api_service.routes.alerts import check_upcoming_classes_and_remind
    scheduler.add_job(check_upcoming_classes_and_remind, 'interval', minutes=15)
    scheduler.start()
    print("🕰️ APScheduler started. Checking for upcoming classes every 15 minutes.")
    yield
    # Shut down cleanly
    scheduler.shutdown()

app = FastAPI(lifespan=lifespan)

# Include both routers
app.include_router(attendance.router)
app.include_router(alerts.router)