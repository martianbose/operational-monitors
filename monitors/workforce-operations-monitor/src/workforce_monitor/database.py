import sqlite3
from pathlib import Path

class WorkforceRepository:
    def __init__(self,path="workforce.db"):self.path=str(path)
    def connect(self):
        c=sqlite3.connect(self.path);c.row_factory=sqlite3.Row;return c
    def initialize(self):
        with self.connect() as c:c.executescript("""
        CREATE TABLE IF NOT EXISTS employees(id TEXT PRIMARY KEY,name TEXT NOT NULL,department TEXT NOT NULL,role TEXT NOT NULL,hourly_rate REAL NOT NULL,active INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS shifts(id TEXT PRIMARY KEY,employee_id TEXT NOT NULL REFERENCES employees(id),shift_date TEXT NOT NULL,start_time TEXT NOT NULL,end_time TEXT NOT NULL,status TEXT NOT NULL,clock_in TEXT,clock_out TEXT);
        CREATE INDEX IF NOT EXISTS shift_date_department ON shifts(shift_date,employee_id);
        """)
    def seed(self):
        with self.connect() as c:
            if c.execute("SELECT COUNT(*) FROM employees").fetchone()[0]:return
            people=[("EMP-101","Maya Chen","Operations","Shift Lead",32),("EMP-102","Jon Bell","Warehouse","Coordinator",27),("EMP-103","Amir Khan","Customer Care","Specialist",25),("EMP-104","Sofia Patel","Operations","Analyst",29),("EMP-105","Leon Tan","Warehouse","Associate",23),("EMP-106","Nora Evans","Customer Care","Specialist",25)]
            c.executemany("INSERT INTO employees VALUES(?,?,?,?,?,1)",people)
            shifts=[("SH-1","EMP-101","2026-07-26","08:00","17:00","present","08:02","17:18"),("SH-2","EMP-102","2026-07-26","07:00","16:00","late","07:24","16:10"),("SH-3","EMP-103","2026-07-26","09:00","18:00","present","08:55","18:00"),("SH-4","EMP-104","2026-07-26","08:00","17:00","absent",None,None),("SH-5","EMP-105","2026-07-26","07:00","16:00","present","06:57","17:35"),("SH-6","EMP-106","2026-07-26","09:00","18:00","scheduled",None,None)]
            c.executemany("INSERT INTO shifts VALUES(?,?,?,?,?,?,?,?)",shifts)
    def rows(self):
        with self.connect() as c:return [dict(x) for x in c.execute("SELECT s.*,e.name,e.department,e.role,e.hourly_rate FROM shifts s JOIN employees e ON e.id=s.employee_id ORDER BY s.shift_date,start_time").fetchall()]
