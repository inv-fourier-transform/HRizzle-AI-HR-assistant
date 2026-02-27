from collections import defaultdict
from typing import Dict
from datetime import datetime

from HRMS.schemas import LeaveApplyRequest


class LeaveManager:
    def __init__(self):
        self.employee_leaves: Dict[str, Dict] = defaultdict(
            lambda: {"balance": 20, "history": []}
        )

    def get_leave_balance(self, employee_id: str) -> str:
        data = self.employee_leaves[employee_id]  # Always returns a dict due to defaultdict
        return f"{employee_id} has {data['balance']} leave days remaining."

    def apply_leave(self, req: LeaveApplyRequest) -> str:
        employee_id = req.emp_id
        leave_dates = [d.isoformat() for d in req.leave_dates]
        _ = self.employee_leaves[employee_id]
        requested = len(leave_dates)
        available = self.employee_leaves[employee_id]["balance"]
        if available < requested:
            return f"Insufficient leave balance: requested {requested}, available {available}."
        self.employee_leaves[employee_id]["balance"] -= requested
        self.employee_leaves[employee_id]["history"].extend(leave_dates)
        return (f"Leave applied for {requested} day(s). Remaining balance: "
                f"{self.employee_leaves[employee_id]['balance']}")

    def get_leave_history(self, employee_id: str) -> str:
        data = self.employee_leaves[employee_id]
        hist = data['history']
        dates = [datetime.fromisoformat(date_str).strftime("%B %d, %Y") for date_str in hist]
        return f"Leave history for {employee_id}: {', '.join(dates)}." if dates else "No leave history found."


if __name__ == "__main__":

    lm = LeaveManager()
    print(lm.get_leave_balance("E001"))