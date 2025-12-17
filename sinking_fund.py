"""
Functions:
1. Constructor
2. add_contribution
3. get_progress
4. get_percent_saved
5. to_dict
6. from_dict
getters and setters
"""

class Sinking_Fund:
    # 1
    def __init__(self, name, goal_amount):
        self._name = name
        self._goal_amount = goal_amount
        self._current_amount = 0.0

    # 2
    def add_contribution(self, amount):
        self._current_amount += amount

    # 3
    def get_progress(self):
        return self._goal_amount - self._current_amount
    
    # 4
    def get_percent_saved(self) -> float:
        if self._goal_amount == 0:
            return 0.0
        return (self._current_amount / self._goal_amount) * 100
    
    # 5
    def to_dict(self):
        return {
            "name": self._name,
            "goal_amount": self._goal_amount,
            "current_amount": self._current_amount
        }

    # 6
    @staticmethod
    def from_dict(data: dict):
        fund = Sinking_Fund(
            name=data.get("name", ""),
            goal_amount=data.get("goal_amount", 0)
        )
        fund.set_current_amount(data.get("current_amount", 0))
        return fund


    # GETTERS
    def get_name(self):
        return self._name
    
    def get_goal_amount(self):
        return self._goal_amount
    
    def get_current_amount(self):
        return self._current_amount
    
    def set_name(self, new_name):
        self._name = new_name
    
    def set_goal_amount(self, new_goal):
        self._goal_amount = new_goal
    
    def set_current_amount(self, new_current):
        self._current_amount = new_current