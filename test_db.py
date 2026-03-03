

import psycopg2
from datetime import datetime

# Connect to Neon
conn = psycopg2.connect(
    "postgresql://neondb_owner:npg_C5Zbw8SsnuYA@ep-purple-glitter-a10sdisq-pooler.ap-southeast-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require"
)

cursor = conn.cursor()

# Input values
employee_id = "EMP101"
leave_type = "SICK"
start_date = "2026-03-05"
end_date = "2026-03-07"
reason = "High fever"
ticket_id = "TKT2001"

# Calculate total days
start = datetime.strptime(start_date, "%Y-%m-%d")
end = datetime.strptime(end_date, "%Y-%m-%d")
total_days = (end - start).days + 1

# Insert query
cursor.execute("""
    INSERT INTO leave_requests
    (employee_id, leave_type, start_date, end_date, total_days, reason, ticket_id)
    VALUES (%s, %s, %s, %s, %s, %s, %s)
""", (employee_id, leave_type, start_date, end_date, total_days, reason, ticket_id))

# Commit changes
conn.commit()

print("Leave request inserted successfully!")

conn.close()