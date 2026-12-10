# Durable Job Queue

> A SQLite-backed job queue with leases, retries, dead-lettering, and a token-bucket rate limiter.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat&logo=python&logoColor=white) ![SQLite](https://img.shields.io/badge/SQLite-3.35+-003B57?style=flat&logo=sqlite&logoColor=white) ![License](https://img.shields.io/badge/license-MIT-blue?style=flat)

![Project cover](docs/images/cover.png)

## About

Background workers crash and jobs fail. This queue hands a job out under a time-limited lease, so a job whose worker died becomes available again, retries failures with exponential backoff, and moves jobs that keep failing to a dead state. It uses only the Python standard library, and the clock is injected so tests move time forward instead of sleeping.

## Features

- Claims a job atomically with a single `UPDATE ... RETURNING` statement.
- Recovers jobs from crashed workers when their lease expires.
- Retries failed jobs with 2s, 4s, 8s backoff, then marks the job dead.
- Delays a job until its run time with the `delay` argument to `put`.
- Limits request rates with a token bucket.
- Counts jobs by state (`ready`, `running`, `done`, `dead`) with `counts()`.

## Gallery

<table>
  <tr>
    <td width="50%"><img src="docs/images/gallery-1.png" alt="Terminal output of demo.py showing resize-image failing three times with 2s and 4s backoff and then dead-lettering while send-email completes" /><br /><sub>demo.py output: resize-image backs off 2s, then 4s, then is dead-lettered, while send-email finishes</sub></td>
    <td width="50%"><img src="docs/images/gallery-2.png" alt="Terminal output of python3 -m unittest -v showing five passing tests and OK" /><br /><sub>Five unittest tests pass in 0.001s, covering lease expiry, delays, double delivery, backoff, and the token bucket</sub></td>
  </tr>
</table>

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python (standard library only) |
| Database | SQLite 3.35+ (uses `RETURNING`) |
| Tools | unittest, `make` |

## Getting Started

### Prerequisites

- Python 3.10+ (tested on 3.15)

### Installation

~~~bash
git clone https://github.com/alaapjoshi/job-queue.git
cd job-queue
~~~

There is nothing to install.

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

`make run`, `make test`, and `make lint` do the same things.

## Project Structure

~~~text
job-queue/
  jobqueue.py          # Queue and TokenBucket
  demo.py              # runnable walkthrough
  test_jobqueue.py     # tests with an injected clock
  Makefile             # install, run, test, lint
  docs/images/         # cover and gallery images, rendered from real output
  docs/images/src/     # HTML sources for those images
~~~

The module is named `jobqueue.py` because `queue.py` would shadow the standard library.

## How It Works

~~~mermaid
flowchart LR
  Producer[put] --> Jobs[(SQLite jobs table)]
  Jobs --> Take[take: one UPDATE ... RETURNING]
  Take --> Worker[Worker]
  Worker --> Done[done]
  Worker --> Fail[fail]
  Fail --> Jobs
~~~

`take()` runs one `UPDATE ... WHERE id = (SELECT ...) RETURNING`, selecting a ready job whose run time has passed or a running job whose lease expired, and sets its state to running with a new lease. `fail()` puts the job back to ready with a run time of `2 ** attempts` seconds later, or marks it dead once `max_attempts` is reached. `TokenBucket` refills at a fixed rate up to a burst size and is independent of the queue. Both classes take a clock function, so tests move time forward instead of sleeping.

## Future Improvements

- Add job priorities and a visibility timeout per job.
- Add a worker loop with graceful shutdown.
- Benchmark throughput with several worker processes.

## Author

**Alaap Joshi** - Computer Science + Data Science, Rutgers University-New Brunswick
[GitHub](https://github.com/alaapjoshi) | [LinkedIn](https://linkedin.com/in/alaapjoshi)

## License

MIT. See [LICENSE](LICENSE).
