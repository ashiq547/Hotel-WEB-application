from threading import Lock

import pymysql

from audit import ensure_audit
from security import ensure_members, ensure_tables

_ready = False
_lock = Lock()


def ensure_schema(db):
    global _ready
    with _lock:
        if _ready:
            return
        ensure_tables(db)
        ensure_members(db)
        ensure_audit(db)
        db.query('''CREATE TABLE IF NOT EXISTS Booking_Group (
          Group_ID INT AUTO_INCREMENT PRIMARY KEY, Name VARCHAR(100) NOT NULL,
          Owner_ID INT NOT NULL, Created_At TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
          FOREIGN KEY (Owner_ID) REFERENCES Guest(Guest_ID) ON DELETE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4''')
        db.query('''CREATE TABLE IF NOT EXISTS Booking_Member (
          Group_ID INT NOT NULL, Guest_ID INT NOT NULL, Permission VARCHAR(20) NOT NULL,
          PRIMARY KEY (Group_ID, Guest_ID),
          FOREIGN KEY (Group_ID) REFERENCES Booking_Group(Group_ID) ON DELETE CASCADE,
          FOREIGN KEY (Guest_ID) REFERENCES Guest(Guest_ID) ON DELETE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4''')
        db.query('''CREATE TABLE IF NOT EXISTS Shared_Reservation (
          Reservation_ID INT PRIMARY KEY, Group_ID INT NOT NULL, Assignee_ID INT NULL,
          FOREIGN KEY (Reservation_ID) REFERENCES Reservation(Reservation_ID) ON DELETE CASCADE,
          FOREIGN KEY (Group_ID) REFERENCES Booking_Group(Group_ID) ON DELETE CASCADE,
          FOREIGN KEY (Assignee_ID) REFERENCES Guest(Guest_ID) ON DELETE SET NULL
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4''')
        if not db.one("SHOW COLUMNS FROM User_Account LIKE 'Created_At'"):
            try:
                db.query('ALTER TABLE User_Account ADD COLUMN Created_At TIMESTAMP NULL DEFAULT NULL')
            except pymysql.MySQLError as error:
                if error.args[0] != 1060:
                    raise
        db.query("UPDATE User_Account SET Role = 'User' WHERE Role NOT IN ('User', 'Admin')")
        db.query("""INSERT IGNORE INTO User_Account (User_Type, User_Ref_ID, Role, Created_At)
            SELECT 'Guest', Guest_ID, 'User', NULL FROM Guest""")
        db.query("""INSERT IGNORE INTO User_Account (User_Type, User_Ref_ID, Role, Created_At)
            SELECT 'Employee', Employee_ID, IF(Role = 'Admin', 'Admin', 'User'), Joining_Date FROM Employee""")
        db.connection.commit()
        _ready = True
