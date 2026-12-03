import unittest
from jobqueue import Queue, TokenBucket  
class Clock:
    def __init__(s): s.t = 1000.0
    def __call__(s): return s.t
class T(unittest.TestCase):
    def test_retry_backoff_then_dead_letter(self):
        c = Clock(); q = Queue(clock=c, max_attempts=2); q.put("x")
        j = q.take(); q.fail(j[0], "boom"); self.assertIsNone(q.take())      # backing off
        c.t += 2.1; j = q.take(); self.assertEqual(j[2], 2); q.fail(j[0], "boom")
        self.assertEqual(q.counts(), {"dead": 1})
    def test_crashed_worker_lease_expires(self):
        c = Clock(); q = Queue(clock=c, lease=10); q.put("x"); q.take()
        self.assertIsNone(q.take()); c.t += 11; self.assertEqual(q.take()[2], 2)
    def test_no_double_delivery_while_leased(self):
        q = Queue(); q.put("x"); self.assertIsNotNone(q.take()); self.assertIsNone(q.take())
    def test_delayed_job_waits(self):
        c = Clock(); q = Queue(clock=c); q.put("x", delay=5); self.assertIsNone(q.take()); c.t += 5; self.assertIsNotNone(q.take())
    def test_token_bucket(self):
        c = Clock(); b = TokenBucket(rate=1, burst=2, clock=c)
        self.assertEqual([b.allow() for _ in range(3)], [True, True, False]); c.t += 1; self.assertTrue(b.allow())
if __name__ == "__main__": unittest.main()
