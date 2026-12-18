import { useEffect, useState } from "react";
import type { Task, TaskStatus, TasksApi } from "./generated";

// Keyed by the generated TaskStatus union, so tsc fails if the spec adds a
// status that this component does not handle yet.
const STATUS_LABELS: Record<TaskStatus, string> = {
  todo: "To do",
  in_progress: "In progress",
  done: "Done",
};

type Props = { api: TasksApi; status?: TaskStatus };

export function TaskList({ api, status }: Props) {
  const [tasks, setTasks] = useState<Task[]>();
  const [error, setError] = useState<string>();

  useEffect(() => {
    api.listTasks({ status }).then(setTasks, (e: unknown) => setError(String(e)));
  }, [api, status]);

  if (error) return <p role="alert">Could not load tasks: {error}</p>;
  if (!tasks) return <p>Loading tasks...</p>;
  return (
    <ul aria-label="tasks">
      {tasks.map((task) => (
        <li key={task.id}>
          {task.title}: {STATUS_LABELS[task.status]}, created{" "}
          {task.createdAt.toISOString().slice(0, 10)}
        </li>
      ))}
    </ul>
  );
}
