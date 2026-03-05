import sqlite3

def fix_db():
    conn = sqlite3.connect('travel.db')
    cursor = conn.cursor()
    tables = ['flight_booking', 'train_booking', 'bus_booking', 'hotel_booking', 'package_booking']
    for table in tables:
        try:
            cursor.execute(f"ALTER TABLE {table} ADD COLUMN passenger_details TEXT")
            print(f"Added passenger_details to {table}")
        except sqlite3.OperationalError as e:
            print(f"Skipped {table}: {e}")
    conn.commit()
    conn.close()

if __name__ == '__main__':
    fix_db()
