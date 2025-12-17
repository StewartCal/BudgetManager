"""
Functions:
1. Constructor
2. to_dict
3. from_dict
getters and setters
"""

class Transaction:
    # 1
    def __init__(self, amount, category_name, description, date):
        self._amount = amount
        self._category_name = category_name
        self._description = description
        self._date = date

    # 2
    def to_dict(self):
        return {
            "amount": self._amount,
            "category": self._category_name,
            "description": self._description,
            "date": self._date
        }
    
    # 3
    @staticmethod
    def from_dict(data: dict):
        return Transaction(
            amount=data.get("amount", 0),
            category_name=data.get("category", ""),
            description=data.get("description", ""),
            date=data.get("date", "")
        )

    # GETTERS AND SETTERS
    def get_amount(self):
        return self._amount
    
    def get_category(self):
        return self._category_name
    
    def get_description(self):
        return self._description
    
    def get_date(self):
        return self._date
    
    def set_amount(self, new_amount):
        self._amount = new_amount

    def set_category(self, new_category):
        self._category_name = new_category

    def set_description(self, new_description):
        self._description = new_description

    def set_date(self, new_date):
        self._date = new_date

    