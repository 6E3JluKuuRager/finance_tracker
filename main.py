from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

import models
from database import engine, get_db


models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Finance Tracker API")

class UserCreate(BaseModel):
    firstname: str
    surname: str
    account_number: str

class UserAccountResponse(BaseModel):
    account_number: str
    balance: float

    class Config:
        from_attributes = True

class UserResponse(BaseModel):
    id: int
    firstname: str
    surname: str
    account: UserAccountResponse | None = None

    class Config:
        from_attributes = True

class ExpenseCreate(BaseModel):
    amount: float
    category: str
    user_id: int
    description: str | None = None

class ExpenseResponse(ExpenseCreate):
    id: int

    class Config:
        from_attributes = True

@app.post("/users", response_model=UserResponse)
def create_user(user_data: UserCreate, db: Session = Depends(get_db)):
    existing_account = db.query(models.UserAccount).filter(
        models.UserAccount.account_number == user_data.account_number).first()
    
    if existing_account:
        raise HTTPException(status_code=400, detail="Этот номер счета уже используется")
    
    new_user = models.UserModel(firstname=user_data.firstname, surname=user_data.surname)
    db.add(new_user)
    db.flush()

    new_account = models.UserAccount(
        account_number=user_data.account_number,
        balance=0.0,
        user_id=new_user.id
    )
    db.add(new_account)

    db.commit()
    db.refresh(new_user)

    return new_user

@app.get("/users", response_model=list[UserResponse])
def get_users(db: Session = Depends(get_db)):
    return db.query(models.UserModel).all()

@app.post("/users/{user_id}/deposit")
def deposit_money(user_id: int, amount: float, db: Session = Depends(get_db)):
    if amount <= 0:
        raise HTTPException(status_code=400, detail="Пополнение должно быть больше нуля")
    
    user = db.query(models.UserModel).filter(models.UserModel.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    if not user.account:
        raise HTTPException(status_code=404, detail="Счет не найден")

    user.account.balance += amount
    db.commit()
    return {"message": "Баланс успешно пополнен",
            "new_balance": user.account.balance}

@app.post("/expenses", response_model=ExpenseResponse)
def create_expense(expense_data: ExpenseCreate, db: Session = Depends(get_db)):
    user = db.query(models.UserModel).filter(
        models.UserModel.id == expense_data.user_id
    ).first()
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    
    if not user.account:
        raise HTTPException(status_code=404, detail="У пользоавтеля не найден банковский счет")
    
    if user.account.balance < expense_data.amount:
        raise HTTPException(status_code=400, detail="Недостаточно средств")
    
    user.account.balance -= expense_data.amount
    
    new_expense = models.ExpenseModel(**expense_data.model_dump())
    db.add(new_expense)
    db.commit()
    db.refresh(new_expense)

    return new_expense

@app.get("/expenses", response_model=list[ExpenseResponse])
def get_expenses(db: Session = Depends(get_db)):
    return db.query(models.ExpenseModel).all()