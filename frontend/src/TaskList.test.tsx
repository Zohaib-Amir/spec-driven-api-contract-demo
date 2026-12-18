import { cleanup, render, screen } from "@testing-library/react";
import { http, HttpResponse } from "msw/http";
import { setupServer } from "msw/node";
import { afterAll, afterEach, beforeAll, expect, test } from "vitest";
import fixture from "../../fixtures/tasks.simulated.json";
import { Configuration, TasksApi } from "./generated";
import { TaskList } from "./TaskList";

// Mock server for the paths in spec.yaml. It serves the same simulated fixture
// that the backend tests validate against the spec.
const BASE_URL = "http://localhost:8000";
let lastRequest: { url: URL; body?: unknown } | undefined;

const server = setupServer(
  http.get(`${BASE_URL}/tasks`, ({ request }) => {
    const url = new URL(request.url);
    lastRequest = { url };
    const status = url.searchParams.get("status");
    return HttpResponse.json(fixture.tasks.filter((t) => !status || t.status === status));
  }),
  http.post(`${BASE_URL}/tasks`, async ({ request }) => {
    const body = (await request.json()) as { title: string; status?: string };
    lastRequest = { url: new URL(request.url), body };
    const task = { id: 4, title: body.title, status: body.status ?? "todo", createdAt: "2026-01-08T10:00:00Z" };
    return HttpResponse.json(task, { status: 201 });
  }),
);

const api = new TasksApi(new Configuration({ basePath: BASE_URL }));

beforeAll(() => server.listen({ onUnhandledFrame: "error" }));
afterEach(() => {
  cleanup();
  server.resetHandlers();
});
afterAll(() => server.close());

test("renders the simulated tasks fetched through the generated client", async () => {
  render(<TaskList api={api} />);
  const items = await screen.findAllByRole("listitem");
  expect(items.map((li) => li.textContent)).toEqual([
    "Draft the data export checklist: Done, created 2026-01-05",
    "Review the nightly import script: In progress, created 2026-01-06",
    "Write setup notes for new contributors: To do, created 2026-01-07",
  ]);
});

test("sends the status filter as the query parameter the spec defines", async () => {
  render(<TaskList api={api} status="in_progress" />);
  expect(await screen.findAllByRole("listitem")).toHaveLength(1);
  expect(lastRequest?.url.searchParams.get("status")).toBe("in_progress");
});

test("createTask posts a NewTask body and parses the 201 Task", async () => {
  const created = await api.createTask({ newTask: { title: "Write the README" } });
  expect(lastRequest?.body).toEqual({ title: "Write the README" });
  expect(created.status).toBe("todo");
  expect(created.createdAt).toBeInstanceOf(Date);
});
