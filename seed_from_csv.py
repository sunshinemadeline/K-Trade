import csv
import sqlite3

conn = sqlite3.connect("database.db")
c = conn.cursor()

# Clear old photocard data
c.execute("DELETE FROM usercards")
c.execute("DELETE FROM photocards")

with open("photocards.csv", "r", encoding="utf-8") as file:
    reader = csv.DictReader(file)

    for row in reader:
        c.execute("""
            INSERT INTO photocards 
            (group_name, member_name, album, card_type, image_url)
            VALUES (?, ?, ?, ?, ?)
        """, (
            row["group_name"],
            row["member_name"],
            row["album"],
            row["card_type"],
            row["image_url"]
        ))

conn.commit()
conn.close()

print("Seeded database from photocards.csv.")