import sqlite3
import pandas as pd

def add_breach(cursor, row):
    try:
        cursor.execute("""
            INSERT INTO breaches 
            (breach_name, pwn_count, hibp_date, breach_date, compromised_data, description, breach_year, compromised_data_list)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            row['breach_name'],
            row['pwn_count'],
            row['hibp_date'],
            row['breach_date'],
            row['compromised_data'],
            row['description'],
            row['breach_year'],
            row['compromised_data_list']
        ))
    except sqlite3.IntegrityError:
        print(f"Breach '{row['breach_name']}' is already in the database.")

with sqlite3.connect("./db/data_breaches.db") as conn:
    conn.execute("PRAGMA foreign_keys = 1")
    cursor = conn.cursor()

    try:
        cursor.execute('''CREATE TABLE IF NOT EXISTS breaches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            breach_name TEXT NOT NULL UNIQUE,
            pwn_count INTEGER,
            hibp_date TEXT,
            breach_date TEXT,
            compromised_data TEXT,
            description TEXT,
            breach_year INTEGER,
            compromised_data_list TEXT
        )''')

        # Load CSV into a df and insert each row
        df = pd.read_csv("./csv/data_breaches.csv")
        for _, row in df.iterrows():
            add_breach(cursor, row)

        conn.commit()
        print(f"Successfully inserted breach records.")

    except sqlite3.Error as e:
        print(f"An error occurred: {e}")