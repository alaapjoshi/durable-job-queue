<p align="center"><img src="docs/images/banner.png" alt="Durable Job Queue"></p>

Durable Job Queue helps Python developers schedule background jobs, recover work after a worker crash, and retry failures using SQLite.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat&logo=python&logoColor=white) ![SQLite](https://img.shields.io/badge/SQLite-3.35+-003B57?style=flat&logo=sqlite&logoColor=white) ![License](https://img.shields.io/badge/license-MIT-blue?style=flat)

## Highlights

- **38 lines of Python** implement the queue and a standalone token-bucket rate limiter.
- **0 third-party Python dependencies.** The queue uses the standard library's `sqlite3` module.
- **5 passing tests** cover retry backoff and dead-lettering, lease expiry, duplicate claims during an active lease, delayed jobs, and token-bucket refill.

## Gallery

<table>
  <tr>
    <td width="50%"><img src="docs/images/gallery-1.png" alt="Terminal output of demo.py showing resize-image failing three times with 2s and 4s backoff and then dead-lettering while send-email completes" /><br /><sub>The demo retries a failing job while a healthy job completes.</sub></td>
    <td width="50%"><img src="docs/images/gallery-2.png" alt="Terminal output of python3 -m unittest -v showing five passing tests and OK" /><br /><sub>The test suite checks queue and rate-limiter behavior.</sub></td>
  </tr>
</table>

## How it works

`put()` schedules a job, optionally with a delay. A worker calls `take()` to claim a due job or reclaim one with an expired lease. A single SQLite `UPDATE ... RETURNING` makes the claim atomic.

The worker calls `done()` on success or `fail()` on failure. By default, failures retry after 2 and 4 seconds, and the third failure moves the job to `dead`. `counts()` reports totals by state. The queue and token bucket both accept an injected clock.

## Run it

From the repo root, use Python 3.10+ with SQLite 3.35+.

```bash
python3 demo.py
python3 -m unittest -v
```

The Makefile also provides `make run` for the demo, `make test` for the tests, and `make lint` to compile-check the Python files.

## Stack

| Layer | Technology |
| --- | --- |
| Queue and rate limiter | Python standard library |
| Storage | SQLite 3.35+ for `RETURNING` |
| Tests and local commands | `unittest` and `make` |

## Notes

- The queue defaults to in-memory storage. Pass a file path to `Queue` to retain jobs across restarts.
- An expired lease can cause a job to run again. Handlers should be safe to retry.
- Applications supply their own worker loop and apply the token bucket separately.

## Author

**Alaap Joshi** · [GitHub](https://github.com/alaapjoshi) · [LinkedIn](https://linkedin.com/in/alaapjoshi)

## License

[MIT](LICENSE)
