from dataclasses import dataclass
from datetime import date

@dataclass
class Expense:
    id: int
    amount: float
    category: str
    note: str
    date: date
     