"""
Function List:
1. Constructor
2. add_transaction
3. get_total_spent
4. get_remaining_budget
5. get_summary_by_category
6. add_sinking_fund
7. add_debt
8. get_category_summary
9. get_transaction_choices
10. get_transaction_by_name
11. get_debt_choices
12. delete_debt_by_name
13. get_debt_by_name
14. get_fund_choices
15. delete_sinking_fund_by_name
16. get_sinking_fund_by_name
17. add_category
18. delete_transaction_by_name
19. get_category_by_name
20. to_dict
21. save_to_file
22. from_dict
23. load_from_file
24. rollover
getters and setters
"""

import json
from category import Category
from debt import Debt
from sinking_fund import Sinking_Fund
from transaction import Transaction

class Budget:
    # 1
    def __init__(self):
        self._monthly_income = 0.0
        self._categories = []
        self._transactions = []
        self._sinking_funds = []
        self._debts = []

    # 2
    def add_transaction(self, amount: float, category: str, description: str, date: str):
        new_t = Transaction(amount, category, description, date)
        self._transactions.append(new_t)

    # 3
    def get_total_spent(self):
        total = 0.0
        for transaction in self._transactions:
            total += transaction.get_amount()
        return total
    
    # 4
    def get_remaining_budget(self):
        spent = self.get_total_spent()
        remaining = self._monthly_income - spent
        return remaining
    
    # 5
    def get_summary_by_category(self):
        category_dict = {}
        for category in self._categories:
            category_dict[category.get_name()] = category.get_spent_amount(self._transactions)
        return category_dict

    # 6
    def add_sinking_fund(self, name: str, goal: float, amount: float = 0.0):
        new_f = Sinking_Fund(name, goal)
        new_f.add_contribution(amount)
        self._sinking_funds.append(new_f)

    # 7
    def add_debt(self, name: str, total: float, paid: float = 0.0):
        new_d = Debt(name, total)
        new_d.make_payment(paid)
        self._debts.append(new_d)

    # 8
    def get_category_summary(self, category_name: str) -> dict:
        matching = []
        for transaction in self._transactions:
            if transaction.get_category() == category_name:
                matching.append(transaction)

        total = 0
        for transaction in matching:
            total += transaction.get_amount()

        budget_limit = None
        for category in self._categories:
            if category.get_name() == category_name:
                budget_limit = category.get_budget_limit()

        formatted = []
        for transaction in matching:
            entry = {
                "amount": transaction.get_amount(),
                "description": transaction.get_description(),
                "date": transaction.get_date()
            }
            formatted.append(entry)

        summary = {
            "category": category_name,
            "total": total,
            "limit": budget_limit,
            "transactions": formatted
        }

        return summary

    # 9
    def get_transaction_choices(self):
        return [
            (i, f"{t.get_date()} - {t.get_description()} (${t.get_amount():.2f}) in {t.get_category()}")
            for i, t in enumerate(self._transactions)
        ]


    # 10
    def get_transaction_by_name(self, description: str):
        for transaction in self._transactions:
            if transaction.get_description() == description:
                return transaction
        return None

    # 11
    def get_debt_choices(self) -> list:
        choices = []
        for i, debt in enumerate(self._debts):
            label = f"{debt.get_name()}: Paid ${debt.get_amount_paid():.2f} / ${debt.get_total_amount():.2f}"
            choices.append({"index": i, "label": label})
        return choices

    # 12
    def delete_debt_by_name(self, name: str):
        self._debts = [
            d for d in self._debts
            if d.get_name() != name
        ]
    
    # 13
    def get_debt_by_name(self, name: str):
        for debt in self._debts:
            if debt.get_name() == name:
                return debt
        return None

    # 14
    def get_fund_choices(self) -> list:
        choices = []
        for i, fund in enumerate(self._sinking_funds):
            label = f"{fund.get_name()}: Saved ${fund.get_current_amount():.2f} / ${fund.get_goal_amount():.2f}"
            choices.append({"index": i, "label": label})
        return choices

    # 15
    def get_sinking_fund_by_name(self, name: str):
        for fund in self._sinking_funds:
            if fund.get_name() == name:
                return fund
        return None 

    # 16
    def get_sinking_fund_by_name(self, name: str):
        for fund in self._sinking_funds:
            if fund.get_name() == name:
                return fund
        return None
    
    # 17
    def add_category(self, name: str, limit: float):
        new_c = Category(name, limit)
        self._categories.append(new_c)

    # 18
    def delete_transaction_by_name(self, description: str):
        self._transactions = [
            t for t in self._transactions
            if t.get_description() != description
        ]

    # 19
    def get_category_by_name(self, name: str):
        for category in self._categories:
            if category.get_name() == name:
                return category
        return None

    # 20
    def to_dict(self):
        return {
            "monthly_income": self._monthly_income,
            "categories": [c.to_dict() for c in self._categories],
            "transactions": [t.to_dict() for t in self._transactions],
            "debts": [d.to_dict() for d in self._debts],
            "sinking_funds": [f.to_dict() for f in self._sinking_funds]
        }

    # 21
    def save_to_file(self, filename: str):
        with open(filename, "w") as f:
            json.dump(self.to_dict(), f, indent=2)

    # 22
    @staticmethod
    def from_dict(data: dict):
        """Rebuild a Budget object from a saved dictionary."""
        budget = Budget()
        budget.set_monthly_income(data.get("monthly_income", 0.0))

        # Load categories
        categories = [Category.from_dict(c) for c in data.get("categories", [])]
        budget.set_categories(categories)

        # Load transactions
        transactions = [Transaction.from_dict(t) for t in data.get("transactions", [])]
        for t in transactions:
            budget.add_transaction(
                t.get_amount(),
                t.get_category(),
                t.get_description(),
                t.get_date()
            )

        # Load sinking funds
        funds = [Sinking_Fund.from_dict(f) for f in data.get("sinking_funds", [])]
        for f in funds:
            budget.add_sinking_fund(
                f.get_name(),
                f.get_goal_amount(),
                f.get_current_amount()
            )

        # Load debts
        debts = [Debt.from_dict(d) for d in data.get("debts", [])]
        for d in debts:
            budget.add_debt(
                d.get_name(),
                d.get_total_amount(),
                d.get_amount_paid()
            )

        return budget
    
    # 23
    @staticmethod
    def load_from_file(filename):
        with open(filename, "r") as f:
            data = json.load(f)
        return Budget.from_dict(data)
    
    # 24
    @staticmethod
    def rollover(prev_budget):
        """Create a new Budget by carrying forward income, categories, funds, and debts."""
        new_b = Budget()
        new_b.set_monthly_income(prev_budget.get_monthly_income())

        # categories (limits only)
        for c in prev_budget.get_categories():
            new_b.add_category(c.get_name(), c.get_budget_limit())

        # sinking funds (carry balances + goals)
        for f in prev_budget.get_sinking_funds():
            new_b.add_sinking_fund(f.get_name(), f.get_goal_amount(), f.get_current_amount())

        # debts (carry totals + paid)
        for d in prev_budget.get_debts():
            new_b.add_debt(d.get_name(), d.get_total_amount(), d.get_amount_paid())

        return new_b

    # GETTERS AND SETTERS
    def get_monthly_income(self):
        return self._monthly_income
    
    def get_categories(self):
        return self._categories
    
    def get_transactions(self):
        return self._transactions
    
    def get_debts(self):
        return self._debts
    
    def get_sinking_funds(self):
        return self._sinking_funds
    
    def set_monthly_income(self, new_monthly_income):
        self._monthly_income = new_monthly_income
    
    def set_categories(self, categories):
        self._categories = categories
    
    def set_transactions(self, transactions):
        self._transactions  = transactions
    
    def set_debts(self, debts):
        self._debts = debts
    
    def set_sinking_funds(self, funds):
        self._sinking_funds = funds


