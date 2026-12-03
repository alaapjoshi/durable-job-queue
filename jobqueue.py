"""Durable job queue: leases, retries with backoff, dead-letter, plus a token-bucket rate limiter."""
import sqlite3, time

class Queue:
    def __init__(self, path=":memory:", max_attempts=3, lease=30, clock=time.time):
        self.db = sqlite3.connect(path, isolation_level=None); self.clock = clock
        self.max_attempts, self.lease = max_attempts, lease
        self.db.execute("""CREATE TABLE IF NOT EXISTS jobs(id INTEGER PRIMARY KEY, payload TEXT,
            state TEXT DEFAULT 'ready', attempts INT DEFAULT 0, run_at REAL, lease_until REAL DEFAULT 0, err TEXT)""")

    def put(self, payload, delay=0):
        return self.db.execute("INSERT INTO jobs(payload,run_at) VALUES(?,?)", (payload, self.clock() + delay)).lastrowid

    def take(self):
        """Claim one due job (or a job whose lease expired = crashed worker). Atomic via one UPDATE."""
        now = self.clock()
        row = self.db.execute("""UPDATE jobs SET state='running', attempts=attempts+1, lease_until=? WHERE id=(
            SELECT id FROM jobs WHERE (state='ready' AND run_at<=?) OR (state='running' AND lease_until<?)
            ORDER BY run_at LIMIT 1) RETURNING id,payload,attempts""", (now + self.lease, now, now)).fetchone()
        return row

    def done(self, jid): self.db.execute("UPDATE jobs SET state='done' WHERE id=?", (jid,))

    def fail(self, jid, err):
        a = self.db.execute("SELECT attempts FROM jobs WHERE id=?", (jid,)).fetchone()[0]
        if a >= self.max_attempts: self.db.execute("UPDATE jobs SET state='dead', err=? WHERE id=?", (err, jid))
        else: self.db.execute("UPDATE jobs SET state='ready', err=?, run_at=? WHERE id=?",
                              (err, self.clock() + 2 ** a, jid))   # exponential backoff: 2s, 4s, ...

    def counts(self): return dict(self.db.execute("SELECT state,COUNT(*) FROM jobs GROUP BY state").fetchall())

class TokenBucket:
    def __init__(self, rate, burst, clock=time.time):
        self.rate, self.burst, self.clock = rate, burst, clock; self.tokens, self.t = burst, clock()
    def allow(self, n=1):
        now = self.clock(); self.tokens = min(self.burst, self.tokens + (now - self.t) * self.rate); self.t = now
        if self.tokens >= n: self.tokens -= n; return True
        return False
