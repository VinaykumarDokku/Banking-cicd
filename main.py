from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from database import get_db
from models import Customer, Transaction

from schemas import (
    CustomerCreate,
    CustomerResponse,
    TransactionCreate,
    TransactionResponse,
    TransactionResult,
)

app = FastAPI(title="Day 23 Banking API")

@app.get("/")
def home():
    return {"message": "Banking API is running"}


@app.post("/customers", response_model=CustomerResponse, status_code=201)
def create_customer(
    customer: CustomerCreate,
    db: Session = Depends(get_db),
):
    new_customer = Customer(
        name=customer.name,
        balance=customer.balance,
        phone_number=customer.phone_number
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
    customer_id: int,
    data: TransactionCreate,
    transaction_type: str,
    db: Session
):
    try:
        customer = (
            db.query(Customer)
            .filter(Customer.id == customer_id)
            .with_for_update()
            .first()
        )

        if customer is None:
            raise HTTPException(
                status_code=404,
                detail="Customer not found"
            )

        if transaction_type == "deposit":
            customer.balance += data.amount

        elif transaction_type == "withdrawal":
            if customer.balance < data.amount:
                raise HTTPException(
                    status_code=400,
                    detail="Insufficient balance"
                )

            customer.balance -= data.amount

        else:
            raise HTTPException(
                status_code=400,
                detail="Invalid transaction type"
            )

        transaction = Transaction(
            customer_id=customer.id,
            transaction_type=transaction_type,
            amount=data.amount
        )

        db.add(transaction)
        db.flush()

        result = TransactionResult(
            message=f"{transaction_type.capitalize()} successful",
            customer_id=customer.id,
            balance=customer.balance,
            transaction_id=transaction.id
        )

        db.commit()

        return result

    except HTTPException:
        db.rollback()
        raise

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Transaction failed"
        )
    
@app.post(
    "/customers/{customer_id}/deposit",
    response_model=TransactionResult
)
def deposit(
    customer_id: int,
    data: TransactionCreate,
    db: Session = Depends(get_db)
):
    return process_transaction(
        customer_id,
        data,
        "deposit",
        db
    )

@app.post(
    "/customers/{customer_id}/withdraw",
    response_model=TransactionResult
)
def withdraw(
    customer_id: int,
    data: TransactionCreate,
    db: Session = Depends(get_db)
):
    return process_transaction(
        customer_id,
        data,
        "withdrawal",
        db
    )

@app.get(
    "/customers/{customer_id}/transactions",
    response_model=list[TransactionResponse]
)
def get_transactions(
    customer_id: int,
    db: Session = Depends(get_db)
):
    customer = db.get(Customer, customer_id)

    if customer is None:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    return (
        db.query(Transaction)
        .filter(Transaction.customer_id == customer_id)
        .order_by(Transaction.id.desc())
        .all()
    )

