import csv
import sqlite3

with open("../master_series.csv", "r", newline="", encoding="utf-8") as csvfile:
    reader = csv.reader(csvfile)
    headers = next(reader)
    rows = list(reader)

connection = sqlite3.connect(":memory:")
cursor = connection.cursor()

columns = ", ".join([f'"{h}"' for h in headers])
placeholders = ", ".join(["?" for _ in headers])

cursor.execute(f"CREATE TABLE temporary_db ({columns})")
cursor.executemany(f"INSERT INTO temporary_db VALUES ({placeholders})", rows)

cursor.execute('SELECT * FROM temporary_db ORDER BY "date_in_days" DESC')
sorted_rows = cursor.fetchall()

with open("../master_series_sorted.csv", "w", newline="", encoding="utf-8") as csvfile:
    writer = csv.writer(csvfile)
    writer.writerow(headers)
    writer.writerows(sorted_rows)

connection.close()
