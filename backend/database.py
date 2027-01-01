from sqlmodel import SQLModel, Field, create_engine, Session
from typing import Optional
from dotenv import load_dotenv
import os
from datetime import date

# Load the .env file
load_dotenv()

# Get the database URL from .env
DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_engine(DATABASE_URL)

# Ingredient table
class Ingredient(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    inci_name: str
    function: str
    safety_score: int
    skin_types: str
    conflicts: str
    notes: str
    
# Ingredients researched from real sources
class VerifiedIngredient(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    inci_name: str
    function: str
    safety_finding: str
    avoid_with: str
    caution: str
    source_urls: str
    verified: bool = False  # True only after I check the links myself
    last_checked: Optional[date] = None

# Creates the table in Supabase 
def create_db():
    SQLModel.metadata.create_all(engine)
    
if __name__ == "__main__":
    create_db()
    print("Table created!")