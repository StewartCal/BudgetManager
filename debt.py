"""
Functions:
1. Constructor
2. make_payment
3. get_remaining_balance
4. to_dict
5. from_dict
getters and setters
"""

class Debt:
    # 1
    def __init__(self, name, total_amount):
        self._name = name
        self._total_amount = total_amount
        self._amount_paid = 0.0

    # 2
    def make_payment(self, amount):
        self._amount_paid += amount

    # 3
    def get_remaining_balance(self):
        return self._total_amount - self._amount_paid
    
    # 4
    def to_dict(self):
        return {
            "name": self._name,
            "total_amount": self._total_amount,
            "amount_paid": self._amount_paid
        }

    # 5
    @staticmethod
    def from_dict(data: dict):
        debt = Debt(
            name=data.get("name", ""),
            total_amount=data.get("total_amount", 0)
        )
        debt.set_amount_paid(data.get("amount_paid", 0))
        return debt

    
    # GETTERS AND SETTERS
    def get_name(self):
        return self._name
    
    def get_total_amount(self):
        return self._total_amount
    
    def get_amount_paid(self):
        return self._amount_paid
    
    def set_name(self, new_name):
        self._name = new_name
    
    def set_total_amount(self, new_total):
        self._total_amount = new_total
    
    def set_amount_paid(self, new_paid):
        self._amount_paid = new_paid