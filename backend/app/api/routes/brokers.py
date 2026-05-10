from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.security import encrypt_secret
from app.db.models import BrokerAccount, User
from app.db.session import get_db
from app.services.brokers.registry import broker_registry

router = APIRouter()


class BrokerAccountRequest(BaseModel):
    broker_name: str
    label: str
    credentials: dict[str, str]


@router.get("")
def list_brokers(user: User = Depends(get_current_user)):
    return {
        "available": broker_registry.available_brokers(),
        "user": user.email,
    }


@router.post("/accounts")
def create_broker_account(
    payload: BrokerAccountRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    encrypted_credentials = {key: encrypt_secret(value) for key, value in payload.credentials.items()}
    account = BrokerAccount(
        user_id=user.id,
        broker_name=payload.broker_name,
        label=payload.label,
        encrypted_credentials=encrypted_credentials,
    )
    db.add(account)
    db.commit()
    db.refresh(account)
    return {"id": account.id, "broker_name": account.broker_name, "label": account.label}
