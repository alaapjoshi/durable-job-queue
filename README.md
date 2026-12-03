# Durable Job Queue

> A SQLite-backed job queue with leases, retries, dead-lettering, and a token-bucket rate limiter.

![Language](https://img.shields.io/badge/Python-3776AB) ![Tests](https://img.shields.io/badge/tests-passing-brightgreen) ![License](https://img.shields.io/badge/license-MIT-blue)

![Project cover](docs/images/cover.png)

## About
Background workers crash and jobs fail. This queue hands a job out under a time-limited lease, so a job whose worker died becomes available again, retries failures with exponential backoff, and moves jobs that keep failing to a dead state.

## Features
- Claims a job atomically with a single UPDATE.
- Recovers jobs from crashed workers when their lease expires.
- Retries with 2s, 4s, 8s backoff, then marks the job dead.
- Limits request rates with a token bucket.

## Gallery
<table>
  <tr>
    <td width="50%"><img src="docs/images/gallery-1.png" alt="A failing job retries, then dead-letters" /><br /><sub>A failing job retries, then dead-letters</sub></td>
    <td width="50%"><img src="docs/images/gallery-2.png" alt="Tests cover retries, crashes, and rate limits" /><br /><sub>Tests cover retries, crashes, and rate limits</sub></td>
  </tr>
</table>

## Tech Stack
| Layer | Technology |
|---|---|
| Language | Python (standard library only) |
| Database | SQLite 3.35+ (uses RETURNING) |
| Tools | unittest |

## Getting Started

### Prerequisites
- Python 3.10+ (tested on 3.15)

### Installation
~~~bash
git clone https://github.com/alaapjoshi/job-queue.git
cd job-queue
~~~

### Usage
~~~bash
python3 demo.py   # one failing and one healthy job on a fake clock
~~~

Example output from a real run:

~~~text
t=+   0s  resize-image: failed (attempt 1), backoff 2s   {'ready': 2}
t=+   0s  send-email: done (attempt 1)                   {'done': 1, 'ready': 1}
t=+   0s  no job due, waiting                            {'done': 1, 'ready': 1}
t=+   2s  resize-image: failed (attempt 2), backoff 4s   {'done': 1, 'ready': 1}
t=+   2s  no job due, waiting                            {'done': 1, 'ready': 1}
t=+   4s  no job due, waiting                            {'done': 1, 'ready': 1}
t=+   6s  resize-image: failed (attempt 3), dead-lettered {'dead': 1, 'done': 1}
~~~

Run the tests:

~~~bash
python3 -m unittest -q
~~~

## Project Structure
~~~text
job-queue/
  jobqueue.py                 # Queue and TokenBucket
  demo.py                     # runnable walkthrough
  test_jobqueue.py            # tests with an injected clock
~~~

Images in `docs/images/` are rendered from real output; the HTML sources are in `docs/images/src/`.

## How It Works
`take()` runs one `UPDATE ... WHERE id = (SELECT ...) RETURNING`, selecting a ready job whose run time has passed or a running job whose lease expired. The clock is injected, so tests move time forward instead of sleeping.

## Limitations
The module is named `jobqueue.py` because `queue.py` would shadow the standard library.

## Future Improvements
- Add job priorities and a visibility timeout per job.
- Add a worker loop with graceful shutdown.
- Benchmark throughput with several worker processes.

## Author
**Alaap Joshi** - Computer Science + Data Science, Rutgers University-New Brunswick
[GitHub](https://github.com/alaapjoshi) | [LinkedIn](https://linkedin.com/in/alaapjoshi)

## License
MIT. See [LICENSE](LICENSE).
