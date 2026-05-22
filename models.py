from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from database import Base


class ExpenseModel(Base):
    __tablename__= "expenses"
    id = Column(Integer, primary_key=True)
    amount = Column(Float, nullable=False)
    category = Column(String, nullable=False)
    description = Column(String, nullable=True)

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    user = relationship("UserModel", back_populates="expenses")

class UserModel(Base):
    __tablename__= "users"
    id = Column(Integer, primary_key=True)
    firstname = Column(String, nullable=False)
    surname = Column(String, nullable=False)
    
    account = relationship("UserAccount", back_populates="user", uselist=False)
    expenses = relationship("ExpenseModel", back_populates="user")
    
class UserAccount(Base):
    __tablename__="users_account"
    id = Column(Integer, primary_key=True)
    account_number = Column(String(16), unique=True, nullable=False)
    balance = Column(Float, nullable=False, default=0.0)

    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)

    user = relationship("UserModel", back_populates="account")