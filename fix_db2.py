import sqlite3

def fix_db():
    conn = sqlite3.connect('travel.db')
    cursor = conn.cursor()
    
    # Adding passengers column to train_booking and bus_booking
    tables_to_update = ['train_booking', 'bus_booking']
    for table in tables_to_update:
        try:
            cursor.execute(f"ALTER TABLE {table} ADD COLUMN passengers INTEGER NOT NULL DEFAULT 1")
            print(f"Added passengers to {table}")
        except sqlite3.OperationalError as e:
            print(f"Skipped {table}: {e}")

    conn.commit()
    conn.close()

if __name__ == '__main__':
    fix_db()
