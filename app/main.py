from fastapi import FastAPI, Depends, BackgroundTasks, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional, List

from app.database import get_db, engine
from app import models
from app.schemas import CustomerSchema, ActivitySchema
from app.services.sync import run_sync

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Unified Activity Center API", version="1.0")


@app.post("/sync")
async def sync(background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """Trigger sync from all external systems."""
    results = await run_sync(db)
    return {"status": "sync complete", "results": results}


@app.get("/customers", response_model=List[CustomerSchema])
def get_customers(db: Session = Depends(get_db)):
    return db.query(models.Customer).all()


@app.get("/customers/{customer_id}/activities", response_model=List[ActivitySchema])
def get_customer_activities(customer_id: int, db: Session = Depends(get_db)):
    activities = db.query(models.Activity)\
        .filter(models.Activity.customer_id == customer_id).all()
    if not activities:
        raise HTTPException(status_code=404, detail="No activities found")
    return activities


@app.get("/activities", response_model=List[ActivitySchema])
def get_activities(
    source: Optional[str] = Query(None),
    type: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(models.Activity)
    if source:
        query = query.filter(models.Activity.source == source)
    if type:
        query = query.filter(models.Activity.type == type)
    return query.all()