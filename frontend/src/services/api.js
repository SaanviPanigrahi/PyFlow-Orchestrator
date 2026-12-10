
const API_BASE_URL = 'http://127.0.0.1:8000'

async function apiRequest(endpoint, options = {}) {
  try {
    const response = await fetch(`${API_BASE_URL}${endpoint}`, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
    })

    const data = await response.json().catch(() => null)

    if (!response.ok) {
      throw new Error(
        data?.detail || `API Error: ${response.status}`
      )
    }

    return data
  } catch (error) {
    console.error('Backend connection failed:', error.message)
    throw error
  }
}

// Get all workflows
export function getWorkflows() {
  return apiRequest('/workflows/')
}

// Create a workflow
export function createWorkflow(workflowData) {
  return apiRequest('/workflows/', {
    method: 'POST',
    body: JSON.stringify(workflowData),
  })
}

// Get execution history for ALL workflows
export function getWorkflowRuns() {
  return apiRequest('/workflows/runs/')
}

// Get tasks for a particular execution
export function getRunTasks(workflowId, runId) {
  return apiRequest(`/workflows/${workflowId}/runs/${runId}/tasks/`)
}

// Get execution logs
export function getRunLogs(workflowId, runId) {
  return apiRequest(`/workflows/${workflowId}/runs/${runId}/logs/`)
}

// Get one workflow
export function getWorkflow(workflowId) {
  return apiRequest(`/workflows/${workflowId}`)
}

// Get all tasks belonging to a workflow
export function getWorkflowTasks(workflowId) {
  return apiRequest(`/workflows/${workflowId}/tasks/`)
}

// Create a task inside a workflow
export function createTask(workflowId, taskData) {
  return apiRequest(`/workflows/${workflowId}/tasks/`, {
    method: 'POST',
    body: JSON.stringify(taskData),
  })
}

// Get dependencies of a task
export function getTaskDependencies(taskDatabaseId) {
  return apiRequest(`/tasks/${taskDatabaseId}/dependencies/`)
}

// Add a prerequisite to a task
export function createDependency(taskDatabaseId, prerequisiteTaskDatabaseId) {
  return apiRequest(`/tasks/${taskDatabaseId}/dependencies/`, {
    method: 'POST',
    body: JSON.stringify({
      depends_on_task_id: Number(prerequisiteTaskDatabaseId),
    }),
  })
}

// Create a daily workflow schedule
export function createSchedule(workflowId, hour, minute) {
  return apiRequest(`/workflows/${workflowId}/schedule/`, {
    method: 'POST',
    body: JSON.stringify({
      hour: Number(hour),
      minute: Number(minute),
    }),
  })
}

// Get the schedule of a workflow
export function getSchedule(workflowId) {
  return apiRequest(`/workflows/${workflowId}/schedule/`)
}

// Remove a workflow schedule
export function removeSchedule(workflowId) {
  return apiRequest(`/workflows/${workflowId}/schedule/`, {
    method: 'DELETE',
  })
}
// Start a historical workflow backfill
export function startBackfill(workflowId, startDate, endDate, allowRerun = false) {
  return apiRequest(`/workflows/${workflowId}/backfill`, {
    method: 'POST',
    body: JSON.stringify({
      start_date: startDate,
      end_date: endDate,
      allow_rerun: allowRerun,
    }),
  })
}

// Get historical backfill execution history
export function getBackfillHistory(workflowId) {
  return apiRequest(`/workflows/${workflowId}/backfill/history`)
}
// Get recent workflow failure alerts
export function getFailureAlerts() {
  return apiRequest('/workflows/alerts/failures/')
}