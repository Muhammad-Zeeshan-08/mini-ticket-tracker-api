"""FastAPI application factory and HTTP routes."""
import os
from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query, status

from app import db
from app.schemas import Priority, Status, TicketCreate, TicketOut, TicketUpdate

load_dotenv()
DEFAULT_DB_PATH = Path(os.getenv("DB_PATH", "tickets.db"))


def create_app(db_path: Path | None = None) -> FastAPI:
    resolved_db = Path(db_path) if db_path is not None else DEFAULT_DB_PATH

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        db.init_db(resolved_db)
        yield

    application = FastAPI(
        title="Mini Task/Ticket Tracker API",
        description="Create, view, filter, update and delete task tickets.",
        version="1.0.0",
        lifespan=lifespan,
    )
    application.state.db_path = resolved_db

    @application.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @application.post("/tickets", response_model=TicketOut,
                      status_code=status.HTTP_201_CREATED)
    def post_ticket(payload: TicketCreate) -> dict:
        return db.create_ticket(
            application.state.db_path,
            title=payload.title,
            description=payload.description,
            priority=payload.priority,
        )

    @application.get("/tickets", response_model=list[TicketOut])
    def get_tickets(
        ticket_status: Status | None = Query(default=None, alias="status"),
        priority: Priority | None = None,
    ) -> list[dict]:
        return db.list_tickets(application.state.db_path, status=ticket_status, priority=priority)

    @application.patch("/tickets/{ticket_id}", response_model=TicketOut)
    def patch_ticket(ticket_id: int, payload: TicketUpdate) -> dict:
        updated = db.update_ticket(
            application.state.db_path,
            ticket_id,
            status=payload.status,
            priority=payload.priority,
        )
        if updated is None:
            raise HTTPException(status_code=404, detail="Ticket not found")
        return updated

    @application.delete("/tickets/{ticket_id}", status_code=status.HTTP_204_NO_CONTENT)
    def remove_ticket(ticket_id: int) -> None:
        deleted = db.delete_ticket(application.state.db_path, ticket_id)
        if not deleted:
            raise HTTPException(status_code=404, detail="Ticket not found")
        return None

    return application


app = create_app()
