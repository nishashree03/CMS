import sqlite3

def check_schema():
    # Connect to the SQLite database
    conn = sqlite3.connect('db.sqlite3')
    cursor = conn.cursor()
    
    # Get the list of tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    print("\nTables in the database:")
    for table in cursor.fetchall():
        print(f"\nTable: {table[0]}")
        
        # Get the table info
        cursor.execute(f"PRAGMA table_info({table[0]})")
        columns = cursor.fetchall()
        print("Columns:")
        for col in columns:
            print(f"  {col[1]} ({col[2]})")
    
    # Close the connection
    conn.close()

if __name__ == "__main__":
    check_schema()
