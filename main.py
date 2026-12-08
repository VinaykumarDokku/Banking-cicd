import asyncio
from fastapi import Depends, FastAPI, Header, HTTPException
from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from database import engine, get_db
from logging_config import logger
from metrics import setup_metrics
from middleware import request_logging_middleware
from models import Customer, Transaction, Transfer
from schemas import (
    CustomerCreate,
    CustomerResponse,
    TransactionCreate,
    TransactionResponse,
    TransactionResult,
    TransferCreate,
    TransferResponse,
)

app = FastAPI(title="Day 23 Banking API")
app.middleware("http")(request_logging_middleware)
setup_metrics(app)


@app.get("/")
def home():
    return {"message": "Banking API is running"}


@app.post("/customers", response_model=CustomerResponse, status_code=201)
def create_customer(
    customer: CustomerCreate,
    db: Session = Depends(get_db),
):
    new_customer = Customer(
        name=customer.name, balance=customer.balance, phone_number=customer.phone_number
    )

    db.add(new_customer)
    db.commit()
    db.refresh(new_customer)

    return new_customer


@app.get("/customers", response_model=list[CustomerResponse])
def get_customers(db: Session = Depends(get_db)):
    return db.query(Customer).order_by(Customer.id).all()


@app.get("/customers/{customer_id}", response_model=CustomerResponse)
def get_customer(
    customer_id: int,
    db: Session = Depends(get_db),
):
    customer = db.get(Customer, customer_id)

    if customer is None:
        raise HTTPException(status_code=404, detail="Customer not found")

    return customer


def process_transaction(
    customer_id: int, data: TransactionCreate, transaction_type: str, db: Session
):
    try:
        customer = (
            db.query(Customer)
            .filter(Customer.id == customer_id)
            .with_for_update()
            .first()
        )

        if customer is None:
            raise HTTPException(status_code=404, detail="Customer not found")

        if transaction_type == "deposit":
            customer.balance += data.amount

        elif transaction_type == "withdrawal":
            if customer.balance < data.amount:
                raise HTTPException(status_code=400, detail="Insufficient balance")

            customer.balance -= data.amount

        else:
            raise HTTPException(status_code=400, detail="Invalid transaction type")

        transaction = Transaction(
            customer_id=customer.id,
            transaction_type=transaction_type,
            amount=data.amount,
        )

        db.add(transaction)
        db.flush()

        result = TransactionResult(
            message=f"{transaction_type.capitalize()} successful",
            customer_id=customer.id,
            balance=customer.balance,
            transaction_id=transaction.id,
        )

        db.commit()

        return result

    except HTTPException:
        db.rollback()
        raise

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(status_code=500, detail="Transaction failed")


@app.post("/customers/{customer_id}/deposit", response_model=TransactionResult)
def deposit(customer_id: int, data: TransactionCreate, db: Session = Depends(get_db)):
    return process_transaction(customer_id, data, "deposit", db)


@app.post("/customers/{customer_id}/withdraw", response_model=TransactionResult)
def withdraw(customer_id: int, data: TransactionCreate, db: Session = Depends(get_db)):
    return process_transaction(customer_id, data, "withdrawal", db)


@app.get(
    "/customers/{customer_id}/transactions", response_model=list[TransactionResponse]
)
def get_transactions(customer_id: int, db: Session = Depends(get_db)):
    customer = db.get(Customer, customer_id)

    if customer is None:
        raise HTTPException(status_code=404, detail="Customer not found")

    return (
        db.query(Transaction)
        .filter(Transaction.customer_id == customer_id)
        .order_by(Transaction.id.desc())
        .all()
    )


@app.post("/transfers", response_model=TransferResponse, status_code=201)
def transfer_money(
    transfer: TransferCreate,
    idempotency_key: str = Header(..., min_length=1, max_length=100),
    db: Session = Depends(get_db),
):
    if transfer.sender_id == transfer.receiver_id:
        raise HTTPException(
            status_code=400, detail="Cannot transfer to the same account"
        )

    def check_existing(existing):
        if (
            existing.sender_id != transfer.sender_id
            or existing.receiver_id != transfer.receiver_id
            or existing.amount != transfer.amount
        ):
            raise HTTPException(status_code=409, detail="Idempotency key already used")
        return existing

    try:
        existing = (
            db.query(Transfer)
            .filter(Transfer.idempotency_key == idempotency_key)
            .first()
        )

        if existing:
            return check_existing(existing)

        # Lock both accounts in consistent order
        accounts = (
            db.execute(
                select(Customer)
                .where(Customer.id.in_([transfer.sender_id, transfer.receiver_id]))
                .order_by(Customer.id)
                .with_for_update()
            )
            .scalars()
            .all()
        )

        account_map = {account.id: account for account in accounts}

        sender = account_map.get(transfer.sender_id)
        receiver = account_map.get(transfer.receiver_id)

        if sender is None or receiver is None:
            raise HTTPException(status_code=404, detail="Customer not found")

        # Check again after acquiring locks
        existing = (
            db.query(Transfer)
            .filter(Transfer.idempotency_key == idempotency_key)
            .first()
        )

        if existing:
            return check_existing(existing)

        if sender.balance < transfer.amount:
            raise HTTPException(status_code=400, detail="Insufficient balance")

        sender.balance -= transfer.amount
        receiver.balance += transfer.amount

        new_transfer = Transfer(
            sender_id=transfer.sender_id,
            receiver_id=transfer.receiver_id,
            amount=transfer.amount,
            idempotency_key=idempotency_key,
        )

        db.add(new_transfer)

        db.commit()
        db.refresh(new_transfer)

        return new_transfer

    except IntegrityError:
        db.rollback()

        existing = (
            db.query(Transfer)
            .filter(Transfer.idempotency_key == idempotency_key)
            .first()
        )

        if existing:
            return check_existing(existing)

        raise HTTPException(status_code=409, detail="Transfer constraint violation")

    except HTTPException:
        db.rollback()
        raise

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(status_code=500, detail="Transfer failed")


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "banking-api",
    }


@app.get("/ready")
def readiness_check():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "ready",
            "database": "connected",
        }

    except SQLAlchemyError:
        logger.error("Database readiness check failed")

        raise HTTPException(
            status_code=503,
            detail="Database unavailable",
        )
@app.get("/test/slow")
async def slow_endpoint():
    await asyncio.sleep(2)

    return {
        "status": "success",
        "message": "Simulated slow API response",
        "delay_seconds": 2,
    }