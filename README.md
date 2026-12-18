# spec-driven-api-contract-demo

One OpenAPI file, `spec.yaml`, drives both ends of a small sample tasks API.
openapi-generator 7.28.0 turns it into FastAPI route stubs and a TypeScript client;
tests on each side check the code still matches the spec.
Sample data is simulated. No API keys needed.

Needs Node 22.22+, Python 3.10+ and Java 11+ (the first generate downloads the generator jar).

## Run

```sh
npm install
pip install -r requirements.txt
npm run generate
pytest             # 13 passed
cd frontend
npm run test       # tsc, then vitest: 3 passed
```

Optional: `uvicorn server:app --app-dir backend` serves the API on port 8000.

## What the tests check

- `backend/tests/test_contract.py`: routes match the spec, status codes and bodies validate
  against it, and the generated models reject input it forbids.
- `frontend/src/TaskList.test.tsx`: a React component using the generated types renders what
  the generated client fetches from a mock server (MSW) serving `fixtures/tasks.simulated.json`,
  which pytest validates against the spec.

## Before and after a spec change

Add `blocked` to the `TaskStatus` enum and regenerate. `pytest` still passes; the frontend
type check fails until the UI handles it:

```
error TS2741: Property 'blocked' is missing in type
'{ todo: string; in_progress: string; done: string; }' but required in type 'Record<TaskStatus, string>'.
```

The stock `python-fastapi` template ignores the spec's `201` for `POST /tasks`. Remove
`templateDir` from `openapitools.json`, regenerate, and `pytest` reports
`POST /tasks returned 200, spec.yaml documents ['201']`.
`templates/python-fastapi/api.mustache` fixes it.

## Rough edges

- `python-fastapi` is a beta generator; the template fix assumes one 2xx response per operation.
- FastAPI's automatic 422 responses are not in the spec.
- Tasks live in memory. Next: a PostgreSQL store and CI.
