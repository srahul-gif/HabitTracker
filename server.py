#!/usr/bin/env python3
"""Habit Tracker - local-only server. Standard library only. Binds to 127.0.0.1."""
import json, os, sqlite3, threading, webbrowser
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.environ.get("HABIT_DATA_DIR",
           os.path.expanduser("~/Library/Application Support/HabitTracker"))
DB_PATH = os.path.join(DATA_DIR, "habits.db")
PORT = 8765
SEED = [("Wake up by 7:00 AM", 30), ("Gym Session", 15), ("Read 30 minutes", 30),
        ("Meditation 10 min", 25), ("Learn Code", 20), ("No Social Media", 28), ("Night Routine", 30)]

def db():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys=ON")
    return c

def init():
    os.makedirs(DATA_DIR, exist_ok=True)
    new = not os.path.exists(DB_PATH)
    with db() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS habits(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL DEFAULT '',
            goal INTEGER NOT NULL DEFAULT 20, position INTEGER NOT NULL DEFAULT 0);
        CREATE TABLE IF NOT EXISTS entries(habit_id INTEGER NOT NULL REFERENCES habits(id) ON DELETE CASCADE,
            day TEXT NOT NULL, PRIMARY KEY(habit_id, day));
        CREATE TABLE IF NOT EXISTS ratings(kind TEXT NOT NULL, day TEXT NOT NULL, value INTEGER NOT NULL,
            PRIMARY KEY(kind, day));""")
        if new:
            c.executemany("INSERT INTO habits(name,goal,position) VALUES(?,?,?)",
                          [(n, g, i) for i, (n, g) in enumerate(SEED)])

def clamp_goal(v):
    try: return max(1, min(31, int(v)))
    except (TypeError, ValueError): return 20

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send(self, obj, code=200):
        b = json.dumps(obj).encode()
        self.send_response(code); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(n) or b"{}")
    def do_GET(self):
        u = urlparse(self.path)
        if u.path in ("/", "/index.html"):
            b = open(os.path.join(HERE, "index.html"), "rb").read()
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
        elif u.path == "/api/month":
            q = parse_qs(u.query); p = "%04d-%02d-" % (int(q["y"][0]), int(q["m"][0]))
            with db() as c:
                habits = [dict(r) for r in c.execute("SELECT id,name,goal FROM habits ORDER BY position,id")]
                ent = [[r[0], int(r[1][8:])] for r in c.execute(
                    "SELECT habit_id,day FROM entries WHERE day LIKE ?", (p + "%",))]
                rat = {"energy": {}, "motivation": {}}
                for r in c.execute("SELECT kind,day,value FROM ratings WHERE day LIKE ?", (p + "%",)):
                    rat[r[0]][int(r[1][8:])] = r[2]
            self.send({"habits": habits, "entries": ent, "ratings": rat})
        else: self.send({"error": "not found"}, 404)
    def do_POST(self):
        u, d = self.path, self.body()
        with db() as c:
            if u == "/api/habits":
                pos = c.execute("SELECT COALESCE(MAX(position),-1)+1 FROM habits").fetchone()[0]
                c.execute("INSERT INTO habits(name,goal,position) VALUES(?,?,?)",
                          (str(d.get("name", ""))[:80], clamp_goal(d.get("goal")), pos))
            elif u == "/api/toggle":
                k = (int(d["habit_id"]), d["day"])
                if c.execute("DELETE FROM entries WHERE habit_id=? AND day=?", k).rowcount == 0:
                    c.execute("INSERT INTO entries VALUES(?,?)", k)
            elif u == "/api/rating":
                kind, day, v = d["kind"], d["day"], d.get("value")
                if kind not in ("energy", "motivation"): return self.send({"error": "bad kind"}, 400)
                if v is None: c.execute("DELETE FROM ratings WHERE kind=? AND day=?", (kind, day))
                else: c.execute("INSERT OR REPLACE INTO ratings VALUES(?,?,?)", (kind, day, max(1, min(5, int(v)))))
            else: return self.send({"error": "not found"}, 404)
        self.send({"ok": True})
    def do_PUT(self):
        d = self.body(); hid = int(self.path.rsplit("/", 1)[1])
        with db() as c:
            if "name" in d: c.execute("UPDATE habits SET name=? WHERE id=?", (str(d["name"])[:80], hid))
            if "goal" in d: c.execute("UPDATE habits SET goal=? WHERE id=?", (clamp_goal(d["goal"]), hid))
        self.send({"ok": True})
    def do_DELETE(self):
        hid = int(self.path.rsplit("/", 1)[1])
        with db() as c: c.execute("DELETE FROM habits WHERE id=?", (hid,))
        self.send({"ok": True})

if __name__ == "__main__":
    init()
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), H)
    url = "http://localhost:%d" % PORT
    print("Habit Tracker running at %s\nData: %s\nPress Ctrl+C to stop." % (url, DB_PATH))
    threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try: srv.serve_forever()
    except KeyboardInterrupt: print("\nStopped.")
