# hostel_life.py
# Simple Hostel Management (Students, Rooms, Fees, Complaints, Mess, Attendance)
import sqlite3, datetime, os

DB = "hostel_life.db"

def conn():
    return sqlite3.connect(DB)

def setup():
    with conn() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS students(
            sid INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT,
            room_no TEXT,
            join_date TEXT
        )""")
        c.execute("""CREATE TABLE IF NOT EXISTS rooms(
            room_no TEXT PRIMARY KEY,
            capacity INTEGER,
            occupied INTEGER DEFAULT 0
        )""")
        c.execute("""CREATE TABLE IF NOT EXISTS fees(
            fid INTEGER PRIMARY KEY AUTOINCREMENT,
            sid INTEGER,
            month TEXT, amount REAL, paid_on TEXT,
            FOREIGN KEY(sid) REFERENCES students(sid)
        )""")
        c.execute("""CREATE TABLE IF NOT EXISTS complaints(
            cid INTEGER PRIMARY KEY AUTOINCREMENT,
            sid INTEGER,
            text TEXT, status TEXT DEFAULT 'OPEN',
            created_on TEXT,
            FOREIGN KEY(sid) REFERENCES students(sid)
        )""")
        c.execute("""CREATE TABLE IF NOT EXISTS mess_menu(
            day TEXT PRIMARY KEY,
            breakfast TEXT, lunch TEXT, dinner TEXT
        )""")
        c.execute("""CREATE TABLE IF NOT EXISTS attendance(
            aid INTEGER PRIMARY KEY AUTOINCREMENT,
            sid INTEGER, date TEXT, present INTEGER,
            FOREIGN KEY(sid) REFERENCES students(sid)
        )""")
    print("✔ Database ready:", os.path.abspath(DB))

# ---------- Students ----------
def add_student():
    name = input("Name: ").strip()
    phone = input("Phone: ").strip()
    room_no = input("Room No: ").strip()
    with conn() as c:
        # Update room occupancy if room exists
        c.execute("INSERT INTO students(name,phone,room_no,join_date) VALUES(?,?,?,?)",
                  (name, phone, room_no, str(datetime.date.today())))
        c.execute("SELECT capacity, occupied FROM rooms WHERE room_no=?",(room_no,))
        r = c.fetchone()
        if r:
            cap, occ = r
            if occ < cap:
                c.execute("UPDATE rooms SET occupied=? WHERE room_no=?", (occ+1, room_no))
            else:
                print("⚠ Room is full. Student added but occupancy not updated.")

def list_students():
    with conn() as c:
        for row in c.execute("SELECT sid,name,phone,room_no,join_date FROM students ORDER BY sid"):
            print(row)

# ---------- Rooms ----------
def add_room():
    room = input("Room No: ").strip()
    cap = int(input("Capacity: "))
    with conn() as c:
        c.execute("INSERT OR REPLACE INTO rooms(room_no,capacity,occupied) VALUES(?,?,COALESCE((SELECT occupied FROM rooms WHERE room_no=?),0))",
                  (room, cap, room))
    print("✔ Room saved")

def list_rooms():
    with conn() as c:
        for row in c.execute("SELECT room_no,capacity,occupied FROM rooms ORDER BY room_no"):
            print(row)

# ---------- Fees ----------
def add_fee():
    sid = int(input("Student ID: "))
    month = input("Month (e.g. 2025-09): ").strip()
    amount = float(input("Amount: "))
    with conn() as c:
        c.execute("INSERT INTO fees(sid,month,amount,paid_on) VALUES(?,?,?,?)",
                  (sid, month, amount, str(datetime.date.today())))
    print("✔ Fee entry added")

def fee_report():
    with conn() as c:
        for row in c.execute("""SELECT s.sid,s.name,f.month,f.amount,f.paid_on
                                FROM fees f JOIN students s ON s.sid=f.sid
                                ORDER BY f.paid_on DESC"""):
            print(row)

# ---------- Complaints ----------
def new_complaint():
    sid = int(input("Student ID: "))
    text = input("Complaint: ")
    with conn() as c:
        c.execute("INSERT INTO complaints(sid,text,created_on) VALUES(?,?,?)",
                  (sid, text, str(datetime.datetime.now())[:19]))
    print("✔ Complaint logged")

def resolve_complaint():
    cid = int(input("Complaint ID: "))
    with conn() as c:
        c.execute("UPDATE complaints SET status='RESOLVED' WHERE cid=?", (cid,))
    print("✔ Marked resolved")

def list_complaints():
    with conn() as c:
        for row in c.execute("SELECT cid,sid,text,status,created_on FROM complaints ORDER BY cid DESC"):
            print(row)

# ---------- Mess Menu ----------
DAYS = ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]

def set_menu():
    day = input("Day (Mon..Sun): ").title()[:3]
    if day not in DAYS: 
        print("Invalid day"); return
    b = input("Breakfast: ")
    l = input("Lunch: ")
    d = input("Dinner: ")
    with conn() as c:
        c.execute("INSERT OR REPLACE INTO mess_menu(day,breakfast,lunch,dinner) VALUES(?,?,?,?)",(day,b,l,d))
    print("✔ Menu saved")

def show_menu():
    with conn() as c:
        rows = list(c.execute("SELECT day,breakfast,lunch,dinner FROM mess_menu"))
        if not rows:
            print("No menu yet."); return
        for r in rows: print(r)

# ---------- Attendance ----------
def mark_attendance():
    sid = int(input("Student ID: "))
    date = input("Date (YYYY-MM-DD, blank=today): ").strip() or str(datetime.date.today())
    present = 1 if input("Present? (y/n): ").lower().startswith("y") else 0
    with conn() as c:
        c.execute("INSERT INTO attendance(sid,date,present) VALUES(?,?,?)",(sid,date,present))
    print("✔ Attendance marked")

def attendance_report():
    sid = int(input("Student ID: "))
    with conn() as c:
        total = list(c.execute("SELECT COUNT(*), SUM(present) FROM attendance WHERE sid=?", (sid,)))[0]
        count, present = total[0] or 0, total[1] or 0
        pct = (present*100.0/count) if count else 0.0
        print(f"Days: {count}, Present: {present}, Attendance: {pct:.2f}%")

# ---------- Menu ----------
def menu():
    setup()
    while True:
        print("\n=== HOSTEL LIFE ===")
        print("1. Add Student     2. List Students")
        print("3. Add Room        4. List Rooms")
        print("5. Add Fee         6. Fee Report")
        print("7. New Complaint   8. List Complaints  9. Resolve Complaint")
        print("10. Set Mess Menu  11. Show Mess Menu")
        print("12. Mark Attendance 13. Attendance Report")
        print("0. Exit")
        ch = input("Enter choice: ").strip()
        try:
            if ch=="1": add_student()
            elif ch=="2": list_students()
            elif ch=="3": add_room()
            elif ch=="4": list_rooms()
            elif ch=="5": add_fee()
            elif ch=="6": fee_report()
            elif ch=="7": new_complaint()
            elif ch=="8": list_complaints()
            elif ch=="9": resolve_complaint()
            elif ch=="10": set_menu()
            elif ch=="11": show_menu()
            elif ch=="12": mark_attendance()
            elif ch=="13": attendance_report()
            elif ch=="0": print("Bye!"); break
            else: print("Invalid choice")
        except Exception as e:
            print("Error:", e)

if __name__ == "__main__":
    menu()