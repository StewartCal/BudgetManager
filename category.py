"""
Function List:
1. Constructor
2. get_spent_amount
3. to_dict
4. from_dict
getters and setters
"""

class Category:
    # 1
    def __init__(self, name, budget_limit):
        self._name = name
        self._budget_limit = budget_limit

    # 2
    def get_spent_amount(self, transaction_list):
        category_transactions = []
        amount = 0.0
        for transaction in transaction_list:
            if transaction.get_category() == self._name:
                category_transactions.append(transaction)
        for transaction in category_transactions:
            amount += transaction.get_amount()
        return amount
    
    # 3
    def to_dict(self):
        return {
            "name": self._name,
            "budget_limit": self._budget_limit
        }

    # 4
    @staticmethod
    def from_dict(data: dict):
        return Category(
            name=data.get("name", ""),
            budget_limit=data.get("budget_limit", 0)
        )

    
    # GETTERS AND SETTERS
    def get_name(self):
        return self._name

    def get_budget_limit(self):
        return self._budget_limit
    
    def set_name(self, new_name):
        self._name = new_name

    def set_budget_limit(self, new_limit):
        self._budget_limit = new_limit
    