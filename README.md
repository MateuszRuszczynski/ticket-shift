# ticket-shift

TicketSift is an AI-assisted support ticket triage backend. AI drafts are
reviewed by a support agent before a response is sent to a customer.

## Local setup

1. Copy `.env.example` to `.env` and `.env.test.example` to `.env.test`.
   Set local-only passwords in both files.
2. Start the API and development database:

   ```bash
   docker compose up --build
   ```

   The API is available at <http://127.0.0.1:8000>. The development database
   is published only on `127.0.0.1:5433` and persists in a Docker volume.

## Tests

Run the test suite in its dedicated image and against an isolated PostgreSQL
database:

```bash
docker compose --profile test run --build --rm tests
```

The test database is not published to the host and uses temporary storage. It
is separate from the development database and is discarded when its container
is removed. Do not configure tests to use the development database.
Pytest exits with `no tests ran` until tests have been added to `tests/`.

## Stopping services

```bash
docker compose down
```

This stops and removes containers but preserves the development database
volume. Avoid `docker compose down --volumes` unless you intentionally want
to delete that database data.
