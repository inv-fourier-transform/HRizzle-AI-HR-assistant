from HRMS.employee_manager import EmployeeManager
from HRMS.meeting_manager import MeetingManager
from HRMS.leave_manager import LeaveManager
from HRMS.ticket_manager import TicketManager
from HRMS.schemas import *

if __name__ == "__main__":
    em = EmployeeManager()
    em.add_employee(EmployeeCreate(name="Karan Grover", manager_id=None, emp_id=em.get_next_emp_id()))
    epids = em.search_employee_by_name("Karan Grover")
    print(epids)

    em.add_employee(EmployeeCreate(name="Varun Dhawan", manager_id="E001", emp_id=em.get_next_emp_id()))
    # eid_varun = em.search_employee_by_name("Varun Dhawan")[0]
    # print(eid_varun)
    print(em.get_direct_reports("E001"))

    lm = LeaveManager()

    print(lm.get_leave_balance("E002"))

    # Create a LeaveApplyRequest
    leave_request = LeaveApplyRequest(
        emp_id="E002",
        leave_dates=[date(2025, 10, 22), date(2025, 10, 23)]  # Requesting leave for 2 days
    )

    # Apply for leave
    result = lm.apply_leave(leave_request)

    print(f"Result is {result}")

    print(f"Updated leave balance is {lm.get_leave_balance('E002')}")

    # Get leave history for "E002"
    print(lm.get_leave_history("E002"))

    mm = MeetingManager()
    print(mm.get_meetings("E002"))

    # Step 2: Create a meeting request using MeetingCreate schema
    meeting_req = MeetingCreate(
        emp_id="E001",
        meeting_dt=datetime(2025, 11, 2, 15, 0),  # 2025-11-02 at 3:00 PM
        topic="Quarterly Review"
    )

    # Step 3: Schedule the meeting
    try:
        response = mm.schedule_meeting(meeting_req)
        print("Schedule:", response)
    except ValueError as e:
        print("Schedule Error:", e)

    # Step 4: View meetings for the employee
    print("Meetings for E001:", mm.get_meetings("E001"))

    # Step 5: Cancel the meeting using MeetingCancelRequest schema
    cancel_req = MeetingCancelRequest(
        emp_id="E001",
        meeting_dt=datetime(2025, 11, 2, 15, 0),
        topic="Quarterly Review"  # optional, but recommended for precision
    )

    try:
        cancel_response = mm.cancel_meeting(cancel_req)
        print("Cancel:", cancel_response)
    except ValueError as e:
        print("Cancel Error:", e)

    # Step 6: Confirm cancellation
    print("Meetings after cancel:", mm.get_meetings("E001"))

    tm = TicketManager()
    # Create Ticket
    ticket_req = TicketCreate(emp_id="E001", item="Laptop", reason="Laptop is not charging")
    print(tm.create_ticket(ticket_req))

    # Update Ticket Status
    status_req = TicketStatusUpdate(status="In Progress")
    print(tm.update_ticket_status(status_req, ticket_id="T0001"))

    # List all tickets for E001
    print("All Tickets:", tm.list_tickets(employee_id="E001"))

    # List filtered by status
    print("In Progress Tickets:", tm.list_tickets(employee_id="E001", status="In Progress"))
