from mcp.server.fastmcp import FastMCP
from HRMS import *
from HRMS.meeting_manager import MeetingManager
from HRMS.schemas import MeetingCancelRequest
from datetime import datetime
from utils import seed_services
from typing import Dict, List, Optional, TypedDict
from emails import EmailSender
import os
from dotenv import load_dotenv

_ = load_dotenv()

email_sender = EmailSender(
    smtp_server="smtp.gmail.com",
    port=587,
    username=os.getenv("GMAIL"),
    password=os.getenv("EMAIL_PWD"),
    use_tls=True
)

employee_manager = EmployeeManager()
leave_manager = LeaveManager()
meeting_manager = MeetingManager()
ticket_manager = TicketManager()
meeting_manager = MeetingManager()

seed_services(employee_manager, leave_manager, meeting_manager, ticket_manager)

mcp = FastMCP("HRizzle-HR-Assist")

# MCP will have tools, resources, prompts. We will use tools & prompts here

@mcp.tool()
def add_employee(emp_name: str, manager_id: str, email: str) -> str:
    # Resolve manager name to ID if a name is provided
    if manager_id not in employee_manager.employees:
        # Try resolving manager_id as a name
        matches = employee_manager.search_employee_by_name(manager_id)
        if not matches:
            raise ValueError(f"Manager '{manager_id}' not found.")
        manager_id = matches[0]  # Take the closest match

    emp = EmployeeCreate(
        emp_id=employee_manager.get_next_emp_id(),
        name=emp_name,
        manager_id=manager_id,
        email=email
    )
    employee_manager.add_employee(emp)
    return f"Employee {emp_name} added successfully under manager ID {manager_id}."

@mcp.tool()
def get_employee_details(emp_name: str) -> Dict[str, str]:
    matches = employee_manager.search_employee_by_name(emp_name)
    if not matches:
        raise ValueError(f"Employee with name '{emp_name}' not found.")
    emp_id = matches[0]
    return employee_manager.get_employee_details(emp_id)

@mcp.tool()
def send_email(subject: str, body: str, to_emails: List[str]):
    email_sender.send_email(
        subject=subject,
        body=body,
        to_emails=to_emails,
        from_email=email_sender.username)

    return "Email sent successfully."

@mcp.tool()
# Generate a function to create a ticket
def create_ticket(emp_id: str, item: str, reason: str) -> str:
    ticket = TicketCreate(emp_id=emp_id, item=item, reason=reason)
    return ticket_manager.create_ticket(ticket)

@mcp.tool()
def update_ticket_status(ticket_id: str, status: str) -> str:

    ticket_status_update = TicketStatusUpdate(status=status)
    return ticket_manager.update_ticket_status(ticket_status_update, ticket_id)

@mcp.tool()
# Generate a function that will list all the tickets for an employee with optional status filter
def list_tickets(emp_id: str, status: Optional[str] = None) -> List[Dict[str, str]]:
    return ticket_manager.list_tickets(employee_id=emp_id, status=status)

@mcp.tool()
def schedule_meeting(emp_id: str, meeting_datetime: str, topic: str) -> str:
    """
    Schedule a meeting for an employee.
    
    Args:
        emp_id: Employee ID of the meeting attendee
        meeting_datetime: ISO formatted datetime string (e.g., '2025-10-25T15:30:00')
        topic: Description or title of the meeting
        
    Returns:
        str: Confirmation message or error details
    """
    try:
        # Create a MeetingCreate object with the provided parameters
        meeting = MeetingCreate(
            emp_id=emp_id,
            meeting_dt=datetime.fromisoformat(meeting_datetime),
            topic=topic
        )
        # Schedule the meeting using the meeting manager
        return meeting_manager.schedule_meeting(meeting)
    except ValueError as e:
        return f"Error scheduling meeting: {str(e)}"
    except Exception as e:
        return f"An unexpected error occurred: {str(e)}"

@mcp.tool()
def get_employee_leave_history(emp_id: str) -> str:
    """
    Get the leave history for an employee.
    
    Args:
        emp_id: Employee ID to get leave history for
        
    Returns:
        str: Formatted leave history or error message
    """
    try:
        return leave_manager.get_leave_history(emp_id)
    except Exception as e:
        return f"Error retrieving leave history: {str(e)}"

@mcp.tool()
def get_employee_leave_balance(emp_id: str) -> str:
    """
    Get the current leave balance for an employee.
    
    Args:
        emp_id: Employee ID to get leave balance for
        
    Returns:
        str: Leave balance information or error message
    """
    try:
        return leave_manager.get_leave_balance(emp_id)
    except Exception as e:
        return f"Error retrieving leave balance: {str(e)}"

@mcp.tool()
def apply_for_leave(emp_id: str, leave_dates: List[str]) -> str:
    """
    Apply for leave on behalf of an employee.
    
    Args:
        emp_id: Employee ID applying for leave
        leave_dates: List of dates in 'YYYY-MM-DD' format
        
    Returns:
        str: Confirmation message or error details
    """
    try:
        # Convert string dates to date objects
        dates = []
        for date_str in leave_dates:
            try:
                # Convert string to datetime and then to date
                dt = datetime.fromisoformat(date_str)
                dates.append(dt.date())
            except ValueError:
                return f"Invalid date format: {date_str}. Please use YYYY-MM-DD format."
        
        # Create and submit leave request
        leave_request = LeaveApplyRequest(emp_id=emp_id, leave_dates=dates)
        return leave_manager.apply_leave(leave_request)
    except Exception as e:
        return f"Error applying for leave: {str(e)}"
    return leave_manager.apply_leave(leave_request)

@mcp.tool()
def fetch_all_meetings(emp_id: str) -> List[Dict[str, str]]:
    """
    Get all scheduled meetings for an employee.
    
    Args:
        emp_id: Employee ID to fetch meetings for
        
    Returns:
        List of dictionaries containing meeting details (date and topic)
    """
    return meeting_manager.get_meetings(emp_id)

@mcp.tool()
def cancel_scheduled_meeting(emp_id: str, meeting_datetime: str, topic: str = None) -> str:
    """
    Cancel a scheduled meeting for an employee.
    
    Args:
        emp_id: Employee ID who scheduled the meeting
        meeting_datetime: ISO formatted datetime string of the meeting to cancel (e.g., '2025-10-25T15:30:00')
        topic: (Optional) Topic of the meeting to cancel (required if multiple meetings at same time)
        
    Returns:
        str: Confirmation message or error details
    """
    try:
        # Parse the datetime string to ensure it's valid
        meeting_dt = datetime.fromisoformat(meeting_datetime)
        # Create the request object
        request = MeetingCancelRequest(
            emp_id=emp_id,
            meeting_dt=meeting_dt,
            topic=topic
        )
        return meeting_manager.cancel_meeting(request)
    except ValueError as e:
        return f"Error: {str(e)}"
    except Exception as e:
        return f"Failed to cancel meeting: {str(e)}"

@mcp.prompt("onboard_new_employee")
def onboard_new_employee(employee_name: str, manager_name: str):
    return f"""
    Onboard the new employee with the following details:
    - Name: {employee_name}
    - Manager Name: {manager_name}
    Steps to follow:
    - Add the employee to the HRMS system.
    - Send out a welcome email to the employee with their login credentials. (Format: employee_name@atliq.com)
    - Through email, notify the manager about the new employee's onboarding.
    - Create a ticket for the new employee. Examples (not inclusive): Laptop, Monitor, Keyboard, Mouse, Headset, Office Chair, Software License, ID Card.
    - Schedule an introductory meeting call between the new employee and their manager. This meeting will be to discuss about job roles, responsibilities, company culture. Meeting invite email to be sent to both new employee and manager.
    """

if __name__ == "__main__":
    mcp.run(transport="stdio")