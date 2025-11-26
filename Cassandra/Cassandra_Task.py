from cassandra.cluster import Cluster
from cassandra.auth import PlainTextAuthProvider
from datetime import date
import time

# Connection settings for Cassandra running in Docker
CASSANDRA_HOST = '127.0.0.1'
CASSANDRA_PORT = 9042
CONNECT_TIMEOUT = 10
KEYSPACE = 'student_db'
TABLE = 'students'

def create_connection():
    """
    Establish connection to Cassandra
    """
    try:
        cluster = Cluster([CASSANDRA_HOST], port=CASSANDRA_PORT, connect_timeout=CONNECT_TIMEOUT)
        session = cluster.connect()
        print("✓ Successfully connected to Cassandra!")
        return cluster, session
    except Exception as e:
        print(f"✗ Failed to connect to Cassandra: {e}")
        return None, None

def create_keyspace(session):
    """
    Create keyspace if it doesn't exist
    """
    try:
        create_keyspace_query = f"""
        CREATE KEYSPACE IF NOT EXISTS {KEYSPACE}
        WITH REPLICATION = {{'class': 'SimpleStrategy', 'replication_factor': 1}}
        """
        session.execute(create_keyspace_query)
        print(f"✓ Keyspace '{KEYSPACE}' created or already exists!")
    except Exception as e:
        print(f"✗ Error creating keyspace: {e}")

def create_table(session):
    """
    Create table with composite primary key (student_id, enrollment_date)
    Attributes: student_id, student_name, enrollment_date, gpa, email
    """
    try:
        session.set_keyspace(KEYSPACE)
        create_table_query = f"""
        CREATE TABLE IF NOT EXISTS {TABLE} (
            student_id INT,
            enrollment_date DATE,
            student_name TEXT,
            gpa DECIMAL,
            email TEXT,
            PRIMARY KEY (student_id, enrollment_date)
        )
        """
        session.execute(create_table_query)
        print(f"✓ Table '{TABLE}' created with composite primary key!")
        print(f"  Attributes: student_id, enrollment_date (Composite Key), student_name, gpa, email")
    except Exception as e:
        print(f"✗ Error creating table: {e}")

def insert_rows(session):
    """
    Insert at least 5 rows into the students table
    """
    try:
        session.set_keyspace(KEYSPACE)
        insert_query = f"""
        INSERT INTO {TABLE} (student_id, enrollment_date, student_name, gpa, email)
        VALUES (%s, %s, %s, %s, %s)
        """
        
        rows = [
            (1, date(2023, 1, 15), 'Ahmed Hassan', 3.85, 'ahmed@university.edu'),
            (2, date(2023, 2, 20), 'Fatima Ahmed', 3.92, 'fatima@university.edu'),
            (3, date(2023, 3, 10), 'Mohammed Ali', 3.45, 'mohammed@university.edu'),
            (4, date(2023, 4, 5), 'Layla Ibrahim', 3.78, 'layla@university.edu'),
            (5, date(2023, 5, 12), 'Omar Khalil', 3.65, 'omar@university.edu'),
        ]
        
        for row in rows:
            session.execute(insert_query, row)
        
        print(f"✓ Inserted {len(rows)} rows into the table:")
        for i, row in enumerate(rows, 1):
            print(f"  Row {i}: ID={row[0]}, Date={row[1]}, Name={row[2]}, GPA={row[3]}, Email={row[4]}")
    except Exception as e:
        print(f"✗ Error inserting rows: {e}")

def display_table(session):
    """
    Display all rows in the table
    """
    try:
        session.set_keyspace(KEYSPACE)
        select_query = f"SELECT * FROM {TABLE}"
        rows = session.execute(select_query)
        print("\n--- Current Table Contents ---")
        for row in rows:
            print(f"ID: {row.student_id}, Date: {row.enrollment_date}, Name: {row.student_name}, GPA: {row.gpa}, Email: {row.email}")
    except Exception as e:
        print(f"✗ Error displaying table: {e}")

def update_row(session):
    """
    Update the GPA value of a student
    """
    try:
        session.set_keyspace(KEYSPACE)
        # Update student with ID=1 and enrollment_date='2023-01-15'
        update_query = f"""
        UPDATE {TABLE}
        SET gpa = %s
        WHERE student_id = %s AND enrollment_date = %s
        """
        session.execute(update_query, (3.95, 1, date(2023, 1, 15)))
        print("✓ Updated GPA for student ID=1 to 3.95")
    except Exception as e:
        print(f"✗ Error updating row: {e}")

def delete_row(session):
    """
    Delete a row from the table
    """
    try:
        session.set_keyspace(KEYSPACE)
        # Delete student with ID=5 and enrollment_date='2023-05-12'
        delete_query = f"""
        DELETE FROM {TABLE}
        WHERE student_id = %s AND enrollment_date = %s
        """
        session.execute(delete_query, (5, date(2023, 5, 12)))
        print("✓ Deleted row for student ID=5")
    except Exception as e:
        print(f"✗ Error deleting row: {e}")

def main():
    """
    Main function to orchestrate all operations
    """
    print("=" * 60)
    print("CASSANDRA DATABASE OPERATIONS")
    print("=" * 60)
    
    # Step 1: Create connection
    cluster, session = create_connection()
    if not cluster or not session:
        return
    
    # Step 2: Create keyspace
    print("\n[1] Creating Keyspace...")
    create_keyspace(session)
    
    # Step 3: Create table with composite primary key
    print("\n[2] Creating Table with Composite Primary Key...")
    create_table(session)
    
    # Step 4: Insert 5 rows
    print("\n[3] Inserting 5 Rows...")
    insert_rows(session)
    
    # Display table before update/delete
    display_table(session)
    
    # Step 5: Update a row
    print("\n[4] Updating a Row...")
    update_row(session)
    
    # Display table after update
    display_table(session)
    
    # Step 6: Delete a row
    print("\n[5] Deleting a Row...")
    delete_row(session)
    
    # Display final table
    display_table(session)
    
    # Close connection
    print("\n" + "=" * 60)
    session.shutdown()
    cluster.shutdown()
    print("✓ Connection closed successfully!")

if __name__ == "__main__":
    main()
