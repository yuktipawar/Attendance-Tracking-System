import sqlite3

def create_tables():
    conn = sqlite3.connect('attendance.db')
    cur = conn.cursor()
    cur.execute('''CREATE TABLE IF NOT EXISTS students
                   (id INTEGER PRIMARY KEY,
                    name TEXT,
                    section TEXT)''')
    conn.commit()
    conn.close()


def add_student(id,name,section):
    conn = sqlite3.connect('attendance.db')
    cur = conn.cursor()
    cur.execute("INSERT OR REPLACE INTO students VALUES (?,?,?)",(id,name,section))
    conn.commit()
    conn.close()