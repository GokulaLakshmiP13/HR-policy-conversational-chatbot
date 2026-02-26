import mysql.connector
from datetime import datetime
import uuid
import json


def create_ticket(state):
    """
    Create a claim ticket and store it in MySQL
    """

    # Generate unique ticket ID
    ticket_id = "TKT-" + str(uuid.uuid4())[:8]
    
    saved_successfully = False
    
    # 1. Try MySQL Storage
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="hr_claims",
            port=3306,
            autocommit=True,
            connection_timeout=2 # Fast fail
        )
        
        if conn.is_connected():
            cursor = conn.cursor()
            query = """
            INSERT INTO tickets
            (ticket_id, employee_id, claim_type, claim_data, documents, status, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            values = (
                ticket_id,
                state["employee_id"],
                state["claim_type"],
                json.dumps(state["data"]),
                ",".join(state["documents"]),
                "OPEN",
                datetime.now()
            )
            cursor.execute(query, values)
            cursor.close()
            conn.close()
            saved_successfully = True
            print(f"✅ Ticket {ticket_id} stored in MySQL")

    except mysql.connector.Error as err:
        print(f"⚠️ MySQL Error: {err}")
        print("➡️ Switching to Local JSON Storage...")
    
    # 2. Fallback to Local JSON Storage if MySQL failed
    if not saved_successfully:
        try:
            import os
            
            # Ensure folder exists
            data_dir = os.path.join(os.path.dirname(__file__), "..", "data")
            os.makedirs(data_dir, exist_ok=True)
            
            json_file = os.path.join(data_dir, "tickets.json")
            
            # Load existing
            tickets = []
            if os.path.exists(json_file):
                try:
                    with open(json_file, "r") as f:
                        content = f.read().strip()
                        if content:
                            tickets = json.loads(content)
                except json.JSONDecodeError:
                    pass # Ignore corrupted file
            
            # Append new ticket
            new_ticket = {
                "ticket_id": ticket_id,
                "employee_id": state["employee_id"],
                "claim_type": state["claim_type"],
                "data": state["data"],
                "documents": state["documents"],
                "status": "OPEN",
                "created_at": str(datetime.now()),
                "storage_mode": "local_fallback"
            }
            tickets.append(new_ticket)
            
            # Save back
            with open(json_file, "w") as f:
                json.dump(tickets, f, indent=4)
                
            print(f"✅ Ticket {ticket_id} stored in LOCAL JSON ({json_file})")
            saved_successfully = True

        except Exception as e:
            print(f"❌ Critical Storage Failure: {e}")
            return None

    return ticket_id
