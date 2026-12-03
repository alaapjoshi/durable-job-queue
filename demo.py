"""Walk one failing job and one healthy job through the queue with a fake clock."""
from jobqueue import Queue
t = [1000.0]; q = Queue(clock=lambda: t[0], max_attempts=3)
bad, good = q.put("resize-image"), q.put("send-email")
def show(msg): print(f"t=+{t[0]-1000:>4.0f}s  {msg:<46} {q.counts()}")
for _ in range(7):
    job = q.take()
    if job is None: show("no job due, waiting"); t[0] += 2; continue
    jid, payload, attempt = job
    if payload == "send-email": q.done(jid); show(f"{payload}: done (attempt {attempt})")
    else:
        q.fail(jid, "timeout")
        show(f"{payload}: failed (attempt {attempt}), " + (f"backoff {2**attempt}s" if attempt < 3 else "dead-lettered"))
