import { Fragment, useEffect, useState } from 'react'
import './App.css'

import {
  getFailureAlerts,
  getWorkflowRuns,
  getRunTasks,
  getRunLogs,
  getWorkflows,
  createWorkflow,
  getWorkflowTasks,
  createTask,
  getTaskDependencies,
  createDependency,
  createSchedule,
  getSchedule,
  removeSchedule,
  startBackfill,
  getBackfillHistory,
} from './services/api'

function App() {
  const [activePage, setActivePage] = useState('dashboard')

  const [runs, setRuns] = useState([])
  const [workflows, setWorkflows] = useState([])
  const [failureAlerts, setFailureAlerts] = useState([])
  const [alertError, setAlertError] = useState('')

  const [loading, setLoading] = useState(true)
  const [workflowLoading, setWorkflowLoading] = useState(true)
  const [error, setError] = useState('')
  const [workflowError, setWorkflowError] = useState('')

  const [selectedRun, setSelectedRun] = useState(null)
  const [tasks, setTasks] = useState([])
  const [logs, setLogs] = useState([])
  const [detailLoading, setDetailLoading] = useState(false)
  const [detailError, setDetailError] = useState('')

  const [showCreateForm, setShowCreateForm] = useState(false)
  const [workflowName, setWorkflowName] = useState('')
  const [workflowDescription, setWorkflowDescription] = useState('')
  const [creating, setCreating] = useState(false)
  const [createError, setCreateError] = useState('')
  const [createSuccess, setCreateSuccess] = useState('')

  const [selectedWorkflow, setSelectedWorkflow] = useState(null)
  const [workflowTasks, setWorkflowTasks] = useState([])
  const [taskLoading, setTaskLoading] = useState(false)
  const [taskError, setTaskError] = useState('')
  const [showTaskForm, setShowTaskForm] = useState(false)
  const [taskId, setTaskId] = useState('')
  const [taskName, setTaskName] = useState('')
  const [creatingTask, setCreatingTask] = useState(false)
  const [taskSuccess, setTaskSuccess] = useState('')

  const [dependentTaskId, setDependentTaskId] = useState('')
  const [prerequisiteTaskId, setPrerequisiteTaskId] = useState('')
  const [taskDependencies, setTaskDependencies] = useState([])
  const [dependencyLoading, setDependencyLoading] = useState(false)
  const [dependencySaving, setDependencySaving] = useState(false)
  const [dependencyError, setDependencyError] = useState('')
  const [dependencySuccess, setDependencySuccess] = useState('')

  // Scheduler state
  const [scheduleWorkflowId, setScheduleWorkflowId] = useState('10')
  const [scheduleHour, setScheduleHour] = useState('23')
  const [scheduleMinute, setScheduleMinute] = useState('59')
  const [currentSchedule, setCurrentSchedule] = useState(null)
  const [scheduleLoading, setScheduleLoading] = useState(false)
  const [scheduleSaving, setScheduleSaving] = useState(false)
  const [scheduleRemoving, setScheduleRemoving] = useState(false)
  const [scheduleError, setScheduleError] = useState('')
  const [scheduleSuccess, setScheduleSuccess] = useState('')

  // Historical Backfill state
  const [backfillWorkflowId, setBackfillWorkflowId] = useState('10')
  const [backfillStartDate, setBackfillStartDate] = useState('')
  const [backfillEndDate, setBackfillEndDate] = useState('')
  const [backfillAllowRerun, setBackfillAllowRerun] = useState(false)
  const [backfillLoading, setBackfillLoading] = useState(false)
  const [backfillHistoryLoading, setBackfillHistoryLoading] = useState(false)
  const [backfillError, setBackfillError] = useState('')
  const [backfillSuccess, setBackfillSuccess] = useState('')
  const [backfillHistory, setBackfillHistory] = useState(null)
  const [expandedBackfillRun, setExpandedBackfillRun] = useState(null)

  useEffect(() => {
    loadDashboard()
    loadWorkflows()
    loadFailureAlerts()

    // Refresh failure alerts every 15 seconds.
    const alertInterval = setInterval(loadFailureAlerts, 15000)

    return () => clearInterval(alertInterval)
  }, [])

  async function loadDashboard() {
    try {
      setLoading(true)
      setError('')

      const data = await getWorkflowRuns()

      setRuns(Array.isArray(data) ? data : [])
    } catch (err) {
      console.error(err)
      setError(err.message || 'Could not load workflow executions.')
    } finally {
      setLoading(false)
    }
  }

  async function loadFailureAlerts() {
    try {
      setAlertError('')

      const data = await getFailureAlerts()
      setFailureAlerts(Array.isArray(data) ? data : [])
    } catch (err) {
      setAlertError(err.message || 'Could not load failure alerts.')
      console.error(err)
    }
  }

  async function loadWorkflows() {
    try {
      setWorkflowLoading(true)
      setWorkflowError('')

      const data = await getWorkflows()
      setWorkflows(Array.isArray(data) ? data : [])
    } catch (err) {
      setWorkflowError(
        'Could not load workflows. Please check the backend.'
      )
      console.error(err)
    } finally {
      setWorkflowLoading(false)
    }
  }

  // Load the existing schedule for a workflow
  async function handleLoadSchedule() {
    if (!scheduleWorkflowId) {
      setScheduleError('Please select a workflow.')
      return
    }

    try {
      setScheduleLoading(true)
      setScheduleError('')
      setScheduleSuccess('')

      const data = await getSchedule(Number(scheduleWorkflowId))
      setCurrentSchedule(data)
    } catch (err) {
      setCurrentSchedule(null)
      const message = err.message || ''

      if (
        message.toLowerCase().includes('schedule not found') ||
        message.includes('404')
      ) {
        setScheduleError('No active schedule found for this workflow.')
      } else {
        setScheduleError(message || 'Could not load schedule.')
      }
    } finally {
      setScheduleLoading(false)
    }
  }

  // Create a daily workflow schedule
  async function handleCreateSchedule(event) {
    event.preventDefault()

    if (!scheduleWorkflowId) {
      setScheduleError('Please select a workflow.')
      return
    }

    const hour = Number(scheduleHour)
    const minute = Number(scheduleMinute)

    if (
      !Number.isInteger(hour) ||
      hour < 0 ||
      hour > 23 ||
      !Number.isInteger(minute) ||
      minute < 0 ||
      minute > 59
    ) {
      setScheduleError('Enter a valid hour (0–23) and minute (0–59).')
      return
    }

    try {
      setScheduleSaving(true)
      setScheduleError('')
      setScheduleSuccess('')

      const result = await createSchedule(
        Number(scheduleWorkflowId),
        hour,
        minute
      )

      const data = await getSchedule(Number(scheduleWorkflowId))
      setCurrentSchedule(data)
      setScheduleSuccess(
        result.message || 'Schedule created successfully.'
      )
    } catch (err) {
      setScheduleError(err.message || 'Could not create schedule.')
    } finally {
      setScheduleSaving(false)
    }
  }

  // Remove an existing workflow schedule
  async function handleRemoveSchedule() {
    if (!scheduleWorkflowId) return

    try {
      setScheduleRemoving(true)
      setScheduleError('')
      setScheduleSuccess('')

      await removeSchedule(Number(scheduleWorkflowId))

      setCurrentSchedule(null)
      setScheduleSuccess('Schedule removed successfully.')
    } catch (err) {
      setScheduleError(err.message || 'Could not remove schedule.')
    } finally {
      setScheduleRemoving(false)
    }
  }

  // Start a historical backfill
  async function handleStartBackfill(event) {
    event.preventDefault()

    if (!backfillWorkflowId || !backfillStartDate || !backfillEndDate) {
      setBackfillError(
        'Please select a workflow, start date, and end date.'
      )
      return
    }

    if (backfillStartDate > backfillEndDate) {
      setBackfillError('Start date cannot be later than end date.')
      return
    }

    try {
      setBackfillLoading(true)
      setBackfillError('')
      setBackfillSuccess('')
      setBackfillHistory(null)
      setExpandedBackfillRun(null)

      const result = await startBackfill(
        Number(backfillWorkflowId),
        backfillStartDate,
        backfillEndDate,
        backfillAllowRerun
      )

      setBackfillSuccess(
        typeof result === 'string'
          ? result
          : result?.message || JSON.stringify(result, null, 2)
      )

      await loadBackfillHistory()
      await loadDashboard()
    } catch (err) {
      setBackfillError(
        err.message || 'Could not start historical backfill.'
      )
    } finally {
      setBackfillLoading(false)
    }
  }

  // Load backfill history
  async function loadBackfillHistory() {
    if (!backfillWorkflowId) {
      setBackfillError('Please select a workflow.')
      return
    }

    try {
      setBackfillHistoryLoading(true)
      setBackfillError('')

      const data = await getBackfillHistory(
        Number(backfillWorkflowId)
      )

      setBackfillHistory(data)
      setExpandedBackfillRun(null)
    } catch (err) {
      setBackfillHistory(null)
      setBackfillError(
        err.message || 'Could not load backfill history.'
      )
    } finally {
      setBackfillHistoryLoading(false)
    }
  }

  async function handleCreateWorkflow(event) {
    event.preventDefault()

    if (!workflowName.trim()) {
      setCreateError('Please enter a workflow name.')
      return
    }

    try {
      setCreating(true)
      setCreateError('')
      setCreateSuccess('')

      const newWorkflow = await createWorkflow({
        name: workflowName.trim(),
        description: workflowDescription.trim() || null,
      })

      setWorkflows(previous => [newWorkflow, ...previous])
      setWorkflowName('')
      setWorkflowDescription('')
      setShowCreateForm(false)
      setCreateSuccess(`Workflow "${newWorkflow.name}" created successfully.`)
    } catch (err) {
      setCreateError(err.message || 'Could not create workflow.')
    } finally {
      setCreating(false)
    }
  }
    async function openWorkflowTasks(workflow) {
    setSelectedWorkflow(workflow)
    setWorkflowTasks([])
    setTaskError('')
    setTaskSuccess('')
    setShowTaskForm(false)
    setTaskId('')
    setTaskName('')
    setDependentTaskId('')
    setPrerequisiteTaskId('')
    setTaskDependencies([])
    setDependencyError('')
    setDependencySuccess('')
    setTaskLoading(true)

    try {
      const data = await getWorkflowTasks(workflow.id)
      const loadedTasks = Array.isArray(data) ? data : []

      setWorkflowTasks(loadedTasks)

      if (loadedTasks.length > 0) {
        setDependentTaskId(String(loadedTasks[0].id))
        await loadTaskDependencies(loadedTasks[0].id)
      }
    } catch (err) {
      console.error(err)
      setTaskError(err.message || 'Could not load workflow tasks.')
    } finally {
      setTaskLoading(false)
    }
  }

  async function loadTaskDependencies(taskDatabaseId) {
    if (!taskDatabaseId) {
      setTaskDependencies([])
      return
    }

    try {
      setDependencyLoading(true)
      setDependencyError('')

      const data = await getTaskDependencies(taskDatabaseId)
      setTaskDependencies(Array.isArray(data) ? data : [])
    } catch (err) {
      console.error(err)
      setDependencyError(
        err.message || 'Could not load task dependencies.'
      )
      setTaskDependencies([])
    } finally {
      setDependencyLoading(false)
    }
  }

  async function handleCreateDependency(event) {
    event.preventDefault()

    if (!dependentTaskId || !prerequisiteTaskId) {
      setDependencyError('Please select both tasks.')
      return
    }

    if (Number(dependentTaskId) === Number(prerequisiteTaskId)) {
      setDependencyError('A task cannot depend on itself.')
      return
    }

    try {
      setDependencySaving(true)
      setDependencyError('')
      setDependencySuccess('')

      await createDependency(
        Number(dependentTaskId),
        Number(prerequisiteTaskId)
      )

      await loadTaskDependencies(dependentTaskId)

      const prerequisite = workflowTasks.find(
        task => task.id === Number(prerequisiteTaskId)
      )

      setDependencySuccess(
        `Dependency saved. "${prerequisite?.name || 'Selected task'}" must run first.`
      )
    } catch (err) {
      setDependencyError(err.message || 'Could not save dependency.')
    } finally {
      setDependencySaving(false)
    }
  }

  async function handleCreateTask(event) {
    event.preventDefault()

    if (!selectedWorkflow) return

    if (!taskId.trim() || !taskName.trim()) {
      setTaskError('Please enter both Task ID and Task Name.')
      return
    }

    try {
      setCreatingTask(true)
      setTaskError('')
      setTaskSuccess('')

      const newTask = await createTask(selectedWorkflow.id, {
        task_id: taskId.trim(),
        name: taskName.trim(),
      })

      setWorkflowTasks(previous => [...previous, newTask])
      setTaskId('')
      setTaskName('')
      setShowTaskForm(false)
      setTaskSuccess('Task created successfully.')
    } catch (err) {
      setTaskError(err.message || 'Could not create task.')
    } finally {
      setCreatingTask(false)
    }
  }

  async function openRun(run, view = 'tasks') {
    setSelectedRun(run)
    setDetailLoading(true)
    setDetailError('')
    setTasks([])
    setLogs([])

    if (view === 'logs') {
      setActivePage('logs')
    } else {
      setActivePage('executions')
    }

    try {
      const [taskData, logData] = await Promise.all([
        getRunTasks(run.workflow_id, run.id),
        getRunLogs(run.workflow_id, run.id),
      ])

      setTasks(Array.isArray(taskData) ? taskData : [])
      setLogs(Array.isArray(logData) ? logData : [])
    } catch (err) {
      console.error(err)
      setDetailError(
        err.message || 'Could not load execution details.'
      )
    } finally {
      setDetailLoading(false)
    }
  }

  function navigate(page) {
    setActivePage(page)
    setSelectedRun(null)
    setDetailError('')
  }

  function formatDate(value) {
    if (!value) return '—'

    const date = new Date(value)

    if (Number.isNaN(date.getTime())) {
      return String(value)
    }

    return date.toLocaleString()
  }

  function getStatusClass(status) {
    const value = String(status || '').toLowerCase()

    if (value === 'success' || value === 'completed') {
      return 'status-success'
    }

    if (value === 'failed' || value === 'failure') {
      return 'status-failed'
    }

    if (value === 'running') {
      return 'status-running'
    }

    return 'status-pending'
  }

  // Gantt chart for the selected workflow execution
  function renderTaskGantt() {
    const timelineTasks = tasks
      .map(task => {
        const start = task.started_at
          ? new Date(task.started_at).getTime()
          : NaN

        const finish = task.finished_at
          ? new Date(task.finished_at).getTime()
          : NaN

        return {
          ...task,
          timelineStart: start,
          timelineFinish: finish,
        }
      })
      .filter(
        task =>
          Number.isFinite(task.timelineStart) &&
          Number.isFinite(task.timelineFinish) &&
          task.timelineFinish >= task.timelineStart
      )

    if (timelineTasks.length === 0) {
      return (
        <div className="gantt-section">
          <h3>Task Execution Timeline (Gantt Chart)</h3>
          <p>
            Timeline is unavailable because task start and finish
            timestamps are missing.
          </p>
        </div>
      )
    }

    const timelineStart = Math.min(
      ...timelineTasks.map(task => task.timelineStart)
    )

    const timelineEnd = Math.max(
      ...timelineTasks.map(task => task.timelineFinish)
    )

    const totalDuration = Math.max(timelineEnd - timelineStart, 1)

    return (
      <div className="gantt-section">
        <h3>Task Execution Timeline (Gantt Chart)</h3>

        <p>
          Visual timeline of task execution for this workflow run.
        </p>

        <div className="gantt-axis">
          <span>
            {new Date(timelineStart).toLocaleTimeString()}
          </span>
          <span>
            {new Date(timelineEnd).toLocaleTimeString()}
          </span>
        </div>

        {timelineTasks.map((task, index) => {
          const left =
            ((task.timelineStart - timelineStart) / totalDuration) * 100

          const width = Math.max(
            ((task.timelineFinish - task.timelineStart) / totalDuration) * 100,
            2
          )

          const status = String(task.status || '').toLowerCase()

          const barColor =
            status === 'success'
              ? '#16a34a'
              : status === 'failed'
                ? '#ef4444'
                : status === 'running'
                  ? '#3b82f6'
                  : '#8b5cf6'

          const durationSeconds =
            (task.timelineFinish - task.timelineStart) / 1000

          return (
            <div
              className="gantt-row"
              key={task.id || task.task_id || index}
            >
              <div className="gantt-task-name">
                {task.task_name || task.task_id || `Task ${index + 1}`}
              </div>

              <div className="gantt-track">
                <div
                  className="gantt-bar"
                  title={`${task.status || 'Unknown'} | ${durationSeconds.toFixed(2)} seconds`}
                  style={{
                    left: `${left}%`,
                    width: `${width}%`,
                    backgroundColor: barColor,
                  }}
                />
              </div>

              <div className="gantt-duration">
                {durationSeconds.toFixed(2)} sec
              </div>
            </div>
          )
        })}

        <div className="gantt-legend">
          <span>
            <i style={{ backgroundColor: '#16a34a' }} />
            Success
          </span>
          <span>
            <i style={{ backgroundColor: '#ef4444' }} />
            Failed
          </span>
          <span>
            <i style={{ backgroundColor: '#3b82f6' }} />
            Running
          </span>
          <span>
            <i style={{ backgroundColor: '#8b5cf6' }} />
            Other
          </span>
        </div>
      </div>
    )
  }

  function renderRunTable(actionLabel, view) {
    return (
      <div className="table-container">
        <table>
          <thead>
            <tr>
              <th>RUN ID</th>
              <th>WORKFLOW</th>
              <th>TRIGGER</th>
              <th>STATUS</th>
              <th>STARTED AT</th>
              <th>ACTION</th>
            </tr>
          </thead>

          <tbody>
            {runs.map(run => (
              <tr key={run.id}>
                <td>#{run.id}</td>
                <td>
                  {run.workflow_name || `Workflow #${run.workflow_id}`}
                </td>
                <td>{run.trigger_type || 'MANUAL'}</td>
                <td>
                  <span className={getStatusClass(run.status)}>
                    {run.status}
                  </span>
                </td>
                <td>{formatDate(run.started_at)}</td>
                <td>
                  <button
                    className="primary-button"
                    type="button"
                    onClick={() => openRun(run, view)}
                  >
                    {actionLabel}
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    )
  }
    function renderDashboard() {
    const successfulRuns = runs.filter(
      run => String(run.status).toLowerCase() === 'success'
    ).length

    const failedRuns = runs.filter(
      run => String(run.status).toLowerCase() === 'failed'
    ).length

    return (
      <section className="page-content">
        <div className="welcome-banner">
          <div>
            <p className="banner-label">
              WORKFLOW ORCHESTRATION PLATFORM
            </p>
            <h2>Welcome to PyFlow Orchestrator</h2>
            <p>
              Create, schedule and monitor your workflows from one place.
            </p>
          </div>
        </div>

        <div className="stats-grid">
          <div className="stat-card">
            <p>Total Workflows</p>
            <h2>{workflows.length}</h2>
          </div>

          <div className="stat-card">
            <p>Total Executions</p>
            <h2>{runs.length}</h2>
          </div>

          <div className="stat-card">
            <p>Successful Runs</p>
            <h2>{successfulRuns}</h2>
          </div>

          <div className="stat-card">
            <p>Failed Runs</p>
            <h2>{failedRuns}</h2>
          </div>
        </div>

        {/* Recent Failure Alerts */}
        <div className="content-card">
          <div className="section-heading">
            <div>
              <h2>Recent Failure Alerts</h2>
              <p>
                Latest failed workflow executions. Automatically refreshes
                every 15 seconds.
              </p>
            </div>

            <button
              className="secondary-button"
              type="button"
              onClick={loadFailureAlerts}
            >
              Refresh Alerts
            </button>
          </div>

          {alertError ? (
            <p className="error-message">{alertError}</p>
          ) : failureAlerts.length === 0 ? (
            <p>No failed workflow executions found.</p>
          ) : (
            <div className="table-container">
              <table>
                <thead>
                  <tr>
                    <th>WORKFLOW</th>
                    <th>RUN ID</th>
                    <th>STATUS</th>
                    <th>ERROR MESSAGE</th>
                    <th>STARTED AT</th>
                  </tr>
                </thead>

                <tbody>
                  {failureAlerts.map((alert, index) => (
                    <tr key={alert.run_id || index}>
                      <td>
                        {alert.workflow_name ||
                          `Workflow #${alert.workflow_id}`}
                      </td>

                      <td title={alert.run_id}>
                        {alert.run_id
                          ? `${alert.run_id.slice(0, 8)}...`
                          : '—'}
                      </td>

                      <td>
                        <span className={getStatusClass(alert.status)}>
                          {alert.status}
                        </span>
                      </td>

                      <td>
                        {alert.error_message ||
                          'No error details available'}
                      </td>

                      <td>{formatDate(alert.started_at)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>

        {/* Recent Executions */}
        <div className="content-card">
          <div className="section-heading">
            <div>
              <h2>Recent Executions</h2>
              <p>Latest workflow execution records</p>
            </div>

            <button
              className="primary-button"
              type="button"
              onClick={loadDashboard}
            >
              Refresh
            </button>
          </div>

          {loading ? (
            <p>Loading executions...</p>
          ) : error ? (
            <p className="error-message">{error}</p>
          ) : runs.length === 0 ? (
            <p>No executions found yet.</p>
          ) : (
            renderRunTable('View Details', 'tasks')
          )}
        </div>
      </section>
    )
  }

  function renderExecutions() {
    return (
      <section className="page-content">
        <div className="content-card">
          <div className="section-heading">
            <div>
              <h2>Execution History</h2>
              <p>Monitor your workflow runs and their status.</p>
            </div>

            <button
              className="primary-button"
              type="button"
              onClick={loadDashboard}
            >
              Refresh
            </button>
          </div>

          {loading ? (
            <p>Loading executions...</p>
          ) : error ? (
            <p className="error-message">{error}</p>
          ) : runs.length === 0 ? (
            <p>No executions found yet.</p>
          ) : (
            renderRunTable('View Tasks', 'tasks')
          )}
        </div>

        {selectedRun && (
          <div className="content-card">
            <div className="section-heading">
              <div>
                <h2>Run #{selectedRun.id} Details</h2>
                <p>
                  {selectedRun.workflow_name ||
                    `Workflow #${selectedRun.workflow_id}`}
                </p>
              </div>

              <button
                className="secondary-button"
                type="button"
                onClick={() => setSelectedRun(null)}
              >
                Close Details
              </button>
            </div>

            {detailLoading ? (
              <p>Loading task details...</p>
            ) : detailError ? (
              <p className="error-message">{detailError}</p>
            ) : tasks.length === 0 ? (
              <p>No task execution records found.</p>
            ) : (
              <div className="table-container">
                <table>
                  <thead>
                    <tr>
                      <th>TASK</th>
                      <th>STATUS</th>
                      <th>ATTEMPTS</th>
                      <th>STARTED AT</th>
                      <th>FINISHED AT</th>
                    </tr>
                  </thead>

                  <tbody>
                    {tasks.map((task, index) => (
                      <tr key={task.id || index}>
                        <td>
                          {task.task_name || task.task_id || '—'}
                        </td>

                        <td>
                          <span className={getStatusClass(task.status)}>
                            {task.status}
                          </span>
                        </td>

                        <td>
                          {task.attempts ?? task.retry_count ?? 0}
                        </td>

                        <td>{formatDate(task.started_at)}</td>
                        <td>{formatDate(task.finished_at)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}

            {/* Gantt Chart */}
            {!detailLoading && !detailError && tasks.length > 0 && (
              <div className="content-card">
                {renderTaskGantt()}
              </div>
            )}
          </div>
        )}
      </section>
    )
  }
    function renderWorkflows() {
    return (
      <section className="page-content">
        <div className="content-card">
          <div className="section-heading">
            <div>
              <h2>Workflow Management</h2>
              <p>Create and manage your workflows.</p>
            </div>

            <button
              className="primary-button"
              type="button"
              onClick={() => {
                setShowCreateForm(!showCreateForm)
                setCreateError('')
                setCreateSuccess('')
              }}
            >
              {showCreateForm ? 'Close Form' : '+ Create Workflow'}
            </button>
          </div>

          {createSuccess && (
            <p className="success-text">{createSuccess}</p>
          )}

          {createError && (
            <p className="red-text">{createError}</p>
          )}

          {showCreateForm && (
            <form onSubmit={handleCreateWorkflow} className="create-form">
              <label>Workflow Name</label>
              <input
                type="text"
                value={workflowName}
                onChange={event => setWorkflowName(event.target.value)}
                placeholder="Enter workflow name"
                required
              />

              <label>Description</label>
              <textarea
                value={workflowDescription}
                onChange={event => setWorkflowDescription(event.target.value)}
                placeholder="Enter workflow description"
              />

              <button
                className="primary-button"
                type="submit"
                disabled={creating}
              >
                {creating ? 'Creating...' : 'Save Workflow'}
              </button>
            </form>
          )}

          {workflowError && (
            <p className="red-text">{workflowError}</p>
          )}

          {workflowLoading ? (
            <p>Loading workflows...</p>
          ) : workflows.length === 0 ? (
            <p>No workflows found. Create your first workflow.</p>
          ) : (
            <div className="workflow-grid">
              {workflows.map(workflow => (
                <div className="workflow-card" key={workflow.id}>
                  <div className="workflow-card-heading">
                    <h3>{workflow.name}</h3>
                    <span>#{workflow.id}</span>
                  </div>

                  <p>
                    {workflow.description || 'No description available.'}
                  </p>

                  <button
                    className="primary-button"
                    type="button"
                    onClick={() => openWorkflowTasks(workflow)}
                  >
                    Manage Tasks
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>

        {selectedWorkflow && (
          <div className="content-card">
            <div className="section-heading">
              <div>
                <h2>{selectedWorkflow.name}</h2>
                <p>Manage tasks and their dependencies.</p>
              </div>

              <button
                className="secondary-button"
                type="button"
                onClick={() => {
                  setSelectedWorkflow(null)
                  setWorkflowTasks([])
                  setTaskDependencies([])
                }}
              >
                Close
              </button>
            </div>

            {taskError && (
              <p className="red-text">{taskError}</p>
            )}

            {taskSuccess && (
              <p className="success-text">{taskSuccess}</p>
            )}

            {taskLoading ? (
              <p>Loading tasks...</p>
            ) : (
              <>
                <div className="section-heading">
                  <h3>Workflow Tasks</h3>

                  <button
                    className="primary-button"
                    type="button"
                    onClick={() => {
                      setShowTaskForm(!showTaskForm)
                      setTaskError('')
                      setTaskSuccess('')
                    }}
                  >
                    {showTaskForm ? 'Close Form' : '+ Add Task'}
                  </button>
                </div>

                {showTaskForm && (
                  <form
                    onSubmit={handleCreateTask}
                    className="create-form"
                  >
                    <label>Task ID</label>
                    <input
                      type="text"
                      value={taskId}
                      onChange={event => setTaskId(event.target.value)}
                      placeholder="Example: collect_data"
                      required
                    />

                    <label>Task Name</label>
                    <input
                      type="text"
                      value={taskName}
                      onChange={event => setTaskName(event.target.value)}
                      placeholder="Example: Collect Data"
                      required
                    />

                    <button
                      className="primary-button"
                      type="submit"
                      disabled={creatingTask}
                    >
                      {creatingTask ? 'Creating...' : 'Save Task'}
                    </button>
                  </form>
                )}

                {workflowTasks.length === 0 ? (
                  <p>No tasks added to this workflow yet.</p>
                ) : (
                  <div className="table-container">
                    <table>
                      <thead>
                        <tr>
                          <th>DATABASE ID</th>
                          <th>TASK ID</th>
                          <th>TASK NAME</th>
                        </tr>
                      </thead>

                      <tbody>
                        {workflowTasks.map(task => (
                          <tr key={task.id}>
                            <td>{task.id}</td>
                            <td>{task.task_id}</td>
                            <td>{task.name}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                )}

                <div className="dependency-section">
                  <h3>Task Dependencies</h3>
                  <p>
                    Select a task and specify which task must finish before
                    it can run.
                  </p>

                  {workflowTasks.length < 2 ? (
                    <p>
                      Add at least two tasks to create a dependency.
                    </p>
                  ) : (
                    <form
                      onSubmit={handleCreateDependency}
                      className="create-form"
                    >
                      <label>Task that depends on another task</label>

                      <select
                        value={dependentTaskId}
                        onChange={event => {
                          const value = event.target.value
                          setDependentTaskId(value)
                          setDependencySuccess('')
                          loadTaskDependencies(value)
                        }}
                      >
                        <option value="">Select dependent task</option>

                        {workflowTasks.map(task => (
                          <option key={task.id} value={task.id}>
                            {task.name} ({task.task_id})
                          </option>
                        ))}
                      </select>

                      <label>Task that must run first</label>

                      <select
                        value={prerequisiteTaskId}
                        onChange={event =>
                          setPrerequisiteTaskId(event.target.value)
                        }
                      >
                        <option value="">Select prerequisite task</option>

                        {workflowTasks
                          .filter(
                            task =>
                              String(task.id) !== String(dependentTaskId)
                          )
                          .map(task => (
                            <option key={task.id} value={task.id}>
                              {task.name} ({task.task_id})
                            </option>
                          ))}
                      </select>

                      <button
                        className="primary-button"
                        type="submit"
                        disabled={dependencySaving || dependencyLoading}
                      >
                        {dependencySaving
                          ? 'Saving...'
                          : 'Add Dependency'}
                      </button>
                    </form>
                  )}

                  {dependencyError && (
                    <p className="red-text">{dependencyError}</p>
                  )}

                  {dependencySuccess && (
                    <p className="success-text">{dependencySuccess}</p>
                  )}

                  <h4>Existing Dependencies</h4>

                  {dependencyLoading ? (
                    <p>Loading dependencies...</p>
                  ) : taskDependencies.length === 0 ? (
                    <p>No dependencies configured for this task.</p>
                  ) : (
                    <ul className="dependency-list">
                      {taskDependencies.map(dependency => {
                        const prerequisite = workflowTasks.find(
                          task =>
                            task.id === dependency.depends_on_task_id
                        )

                        return (
                          <li key={dependency.id}>
                            {prerequisite
                              ? prerequisite.name
                              : `Task #${dependency.depends_on_task_id}`}
                            {' must run before '}
                            {workflowTasks.find(
                              task => task.id === dependency.task_id
                            )?.name || `Task #${dependency.task_id}`}
                          </li>
                        )
                      })}
                    </ul>
                  )}
                </div>
              </>
            )}
          </div>
        )}
      </section>
    )
  }

  function renderScheduler() {
    return (
      <section className="page-content">
        <div className="content-card">
          <div className="section-heading">
            <div>
              <h2>Workflow Scheduler</h2>
              <p>Schedule workflows to execute automatically every day.</p>
            </div>
          </div>

          <div className="scheduler-info">
            <h3>Create Daily Schedule</h3>
            <p>
              Select a workflow and choose the time for automatic execution.
            </p>

            <form onSubmit={handleCreateSchedule} className="create-form">
              <div className="form-group">
                <label>Select Workflow</label>
                <select
                  value={scheduleWorkflowId}
                  onChange={event => {
                    setScheduleWorkflowId(event.target.value)
                    setCurrentSchedule(null)
                    setScheduleError('')
                    setScheduleSuccess('')
                  }}
                  required
                >
                  <option value="">Choose a workflow</option>
                  {workflows.map(workflow => (
                    <option key={workflow.id} value={workflow.id}>
                      #{workflow.id} - {workflow.name}
                    </option>
                  ))}
                </select>
              </div>

              <div className="form-group">
                <label>Hour (0–23)</label>
                <input
                  type="number"
                  min="0"
                  max="23"
                  value={scheduleHour}
                  onChange={event => setScheduleHour(event.target.value)}
                  required
                />
              </div>

              <div className="form-group">
                <label>Minute (0–59)</label>
                <input
                  type="number"
                  min="0"
                  max="59"
                  value={scheduleMinute}
                  onChange={event => setScheduleMinute(event.target.value)}
                  required
                />
              </div>

              <button
                type="submit"
                className="primary-button"
                disabled={scheduleSaving}
              >
                {scheduleSaving ? 'Creating...' : 'Create Schedule'}
              </button>
            </form>

            <div className="scheduler-actions">
              <button
                type="button"
                className="secondary-button"
                onClick={handleLoadSchedule}
                disabled={scheduleLoading || !scheduleWorkflowId}
              >
                {scheduleLoading ? 'Loading...' : 'View Active Schedule'}
              </button>
            </div>

            {scheduleError && (
              <p className="red-text">{scheduleError}</p>
            )}

            {scheduleSuccess && (
              <p className="success-text">{scheduleSuccess}</p>
            )}

            {currentSchedule && (
              <div className="content-card">
                <h3>Schedule Details</h3>

                <p>
                  <strong>Workflow ID:</strong> {currentSchedule.workflow_id}
                </p>

                <p>
                  <strong>Scheduled Time:</strong>{' '}
                  {String(currentSchedule.hour).padStart(2, '0')}:
                  {String(currentSchedule.minute).padStart(2, '0')}
                </p>

                <p>
                  <strong>Status:</strong>{' '}
                  {currentSchedule.is_active ? 'Active' : 'Inactive'}
                </p>

                <p>
                  <strong>Next Execution:</strong>{' '}
                  {currentSchedule.next_run_time
                    ? formatDate(currentSchedule.next_run_time)
                    : 'Not available'}
                </p>

                <button
                  type="button"
                  className="secondary-button"
                  onClick={handleRemoveSchedule}
                  disabled={scheduleRemoving}
                >
                  {scheduleRemoving ? 'Removing...' : 'Remove Schedule'}
                </button>
              </div>
            )}
          </div>
        </div>
      </section>
    )
  }
    function renderBackfill() {
    const history = Array.isArray(backfillHistory?.history)
      ? backfillHistory.history
      : []

    return (
      <section className="page-content">
        <div className="content-card">
          <div className="section-heading">
            <div>
              <h2>Historical Backfill</h2>
              <p>Re-run a workflow for a selected historical date range.</p>
            </div>
          </div>

          <form onSubmit={handleStartBackfill} className="create-form">
            <div className="form-group">
              <label>Select Workflow</label>
              <select
                value={backfillWorkflowId}
                onChange={event => {
                  setBackfillWorkflowId(event.target.value)
                  setBackfillHistory(null)
                  setExpandedBackfillRun(null)
                  setBackfillError('')
                  setBackfillSuccess('')
                }}
                required
              >
                <option value="">Choose a workflow</option>
                {workflows.map(workflow => (
                  <option key={workflow.id} value={workflow.id}>
                    #{workflow.id} - {workflow.name}
                  </option>
                ))}
              </select>
            </div>

            <div className="form-group">
              <label>Start Date</label>
              <input
                type="date"
                value={backfillStartDate}
                onChange={event => setBackfillStartDate(event.target.value)}
                required
              />
            </div>

            <div className="form-group">
              <label>End Date</label>
              <input
                type="date"
                value={backfillEndDate}
                min={backfillStartDate || undefined}
                onChange={event => setBackfillEndDate(event.target.value)}
                required
              />
            </div>

            <label className="checkbox-label">
              <input
                type="checkbox"
                checked={backfillAllowRerun}
                onChange={event =>
                  setBackfillAllowRerun(event.target.checked)
                }
              />
              Allow rerun if a backfill already exists for these dates
            </label>

            <button
              type="submit"
              className="primary-button"
              disabled={backfillLoading}
            >
              {backfillLoading ? 'Starting Backfill...' : 'Start Backfill'}
            </button>
          </form>

          {backfillError && (
            <p className="red-text">{backfillError}</p>
          )}

          {backfillSuccess && (
            <div className="success-panel">
              <h3>Backfill Response</h3>
              <pre className="json-display">{backfillSuccess}</pre>
            </div>
          )}
        </div>

        <div className="content-card">
          <div className="section-heading">
            <div>
              <h2>Backfill History</h2>
              <p>
                Review historical backfill records for the selected workflow.
              </p>
            </div>

            <button
              type="button"
              className="secondary-button"
              onClick={loadBackfillHistory}
              disabled={backfillHistoryLoading || !backfillWorkflowId}
            >
              {backfillHistoryLoading ? 'Loading...' : 'Refresh History'}
            </button>
          </div>

          {backfillHistoryLoading ? (
            <p>Loading backfill history...</p>
          ) : backfillHistory === null ? (
            <p>
              Select a workflow and click Refresh History to view its records.
            </p>
          ) : history.length === 0 ? (
            <p>No backfill executions found for this workflow.</p>
          ) : (
            <>
              <div className="stats-grid backfill-stats-grid">
                <div className="stat-card">
                  <p>Total Backfill Runs</p>
                  <h2>
                    {backfillHistory.total_backfill_runs ?? history.length}
                  </h2>
                </div>

                <div className="stat-card">
                  <p>Successful Runs</p>
                  <h2>
                    {history.filter(run => run.status === 'SUCCESS').length}
                  </h2>
                </div>

                <div className="stat-card">
                  <p>Failed Runs</p>
                  <h2>
                    {history.filter(run => run.status === 'FAILED').length}
                  </h2>
                </div>

                <div className="stat-card">
                  <p>Displayed Records</p>
                  <h2>{history.length}</h2>
                </div>
              </div>

              <div className="table-container">
                <table>
                  <thead>
                    <tr>
                      <th>EXECUTION DATE</th>
                      <th>RUN ID</th>
                      <th>STATUS</th>
                      <th>TASKS</th>
                      <th>STARTED AT</th>
                      <th>DURATION</th>
                      <th>ACTION</th>
                    </tr>
                  </thead>

                  <tbody>
                    {history.map((run, index) => {
                      const taskList = Array.isArray(run.tasks)
                        ? run.tasks
                        : []

                      const started = run.started_at
                        ? new Date(run.started_at).getTime()
                        : null

                      const finished = run.finished_at
                        ? new Date(run.finished_at).getTime()
                        : null

                      const duration =
                        started !== null &&
                        finished !== null &&
                        Number.isFinite(started) &&
                        Number.isFinite(finished)
                          ? `${((finished - started) / 1000).toFixed(2)} sec`
                          : '—'

                      const isExpanded =
                        expandedBackfillRun === run.run_id

                      return (
                        <Fragment key={run.run_id || index}>
                          <tr>
                            <td>{run.execution_date || '—'}</td>
                            <td title={run.run_id || ''}>
                              {run.run_id
                                ? `${run.run_id.slice(0, 8)}...`
                                : '—'}
                            </td>
                            <td>
                              <span className={getStatusClass(run.status)}>
                                {run.status || 'UNKNOWN'}
                              </span>
                            </td>
                            <td>{taskList.length}</td>
                            <td>{formatDate(run.started_at)}</td>
                            <td>{duration}</td>
                            <td>
                              <button
                                type="button"
                                className="primary-button"
                                onClick={() =>
                                  setExpandedBackfillRun(
                                    isExpanded ? null : run.run_id
                                  )
                                }
                              >
                                {isExpanded ? 'Hide Details' : 'View Details'}
                              </button>
                            </td>
                          </tr>

                          {isExpanded && (
                            <tr>
                              <td colSpan="7">
                                <div className="content-card">
                                  <h3>Task Execution Details</h3>
                                  <p>
                                    <strong>Execution Date:</strong>{' '}
                                    {run.execution_date}
                                  </p>
                                  <p>
                                    <strong>Full Run ID:</strong>{' '}
                                    {run.run_id}
                                  </p>

                                  {run.error_message && (
                                    <p className="red-text">
                                      <strong>Error:</strong>{' '}
                                      {run.error_message}
                                    </p>
                                  )}

                                  {taskList.length === 0 ? (
                                    <p>No task details available.</p>
                                  ) : (
                                    <div className="table-container">
                                      <table>
                                        <thead>
                                          <tr>
                                            <th>TASK NAME</th>
                                            <th>STATUS</th>
                                            <th>ATTEMPTS</th>
                                            <th>STARTED AT</th>
                                            <th>FINISHED AT</th>
                                            <th>ERROR</th>
                                          </tr>
                                        </thead>

                                        <tbody>
                                          {taskList.map((task, taskIndex) => (
                                            <tr key={task.task_id || taskIndex}>
                                              <td>{task.task_id || '—'}</td>
                                              <td>
                                                <span
                                                  className={getStatusClass(
                                                    task.status
                                                  )}
                                                >
                                                  {task.status || 'UNKNOWN'}
                                                </span>
                                              </td>
                                              <td>{task.attempts ?? 0}</td>
                                              <td>
                                                {formatDate(task.started_at)}
                                              </td>
                                              <td>
                                                {formatDate(task.finished_at)}
                                              </td>
                                              <td>
                                                {task.error_message || '—'}
                                              </td>
                                            </tr>
                                          ))}
                                        </tbody>
                                      </table>
                                    </div>
                                  )}
                                </div>
                              </td>
                            </tr>
                          )}
                        </Fragment>
                      )
                    })}
                  </tbody>
                </table>
              </div>
            </>
          )}
        </div>
      </section>
    )
  }

  function renderLogs() {
    return (
      <section className="page-content">
        <div className="content-card">
          <div className="section-heading">
            <div>
              <h2>Execution Logs</h2>
              <p>View logs generated during workflow execution.</p>
            </div>

            {selectedRun && (
              <span>Run #{selectedRun.id}</span>
            )}
          </div>

          {detailError && (
            <p className="red-text">{detailError}</p>
          )}

          {detailLoading ? (
            <p>Loading execution logs...</p>
          ) : !selectedRun ? (
            <div>
              <p>Select an execution to view its logs.</p>

              {runs.length === 0 ? (
                <p>No executions available.</p>
              ) : (
                renderRunTable('View Logs', 'logs')
              )}
            </div>
          ) : logs.length === 0 ? (
            <p>No logs available for this execution.</p>
          ) : (
            <div className="table-container">
              <table>
                <thead>
                  <tr>
                    <th>TIME</th>
                    <th>TASK RUN ID</th>
                    <th>LEVEL</th>
                    <th>MESSAGE</th>
                  </tr>
                </thead>

                <tbody>
                  {logs.map((log, index) => (
                    <tr key={log.id || index}>
                      <td>
                        {formatDate(log.created_at || log.timestamp)}
                      </td>
                      <td>{log.task_run_id ?? '—'}</td>
                      <td>{log.level || 'INFO'}</td>
                      <td>{log.message || log.description || '—'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {selectedRun && (
            <button
              className="secondary-button"
              type="button"
              onClick={() => {
                setSelectedRun(null)
                setLogs([])
                setDetailError('')
              }}
            >
              Back to Executions
            </button>
          )}
        </div>
      </section>
    )
  }

  const pageTitles = {
    dashboard: 'Dashboard',
    workflows: 'Workflows',
    executions: 'Executions',
    scheduler: 'Scheduler',
    backfill: 'Backfill',
    logs: 'Execution Logs',
  }

  return (
    <div className="app-layout">
      <aside className="sidebar">
        <div className="brand">
          <span className="brand-icon">P</span>
          <h2>PyFlow</h2>
        </div>

        <p className="nav-heading">WORKSPACE</p>

        <nav className="sidebar-nav">
          {[
            ['dashboard', '▦', 'Dashboard'],
            ['workflows', '◇', 'Workflows'],
            ['executions', '↗', 'Executions'],
            ['scheduler', '◷', 'Scheduler'],
            ['backfill', '↻', 'Backfill'],
            ['logs', '≡', 'Execution Logs'],
          ].map(([page, icon, label]) => (
            <button
              key={page}
              type="button"
              className={`nav-item ${
                activePage === page ? 'active' : ''
              }`}
              onClick={() => navigate(page)}
            >
              <span>{icon}</span>
              {label}
            </button>
          ))}
        </nav>

        <div className="sidebar-footer">
          <div className="user-avatar">SP</div>
          <div>
            <strong>Administrator</strong>
            <small>Project Workspace</small>
          </div>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <p className="breadcrumb">
              Workspace / {pageTitles[activePage]}
            </p>
            <h2>{pageTitles[activePage]}</h2>
          </div>

          <div className="topbar-right">
            <span className="system-status">
              <span className="status-dot"></span>
              System Online
            </span>
            <div className="profile-avatar">SP</div>
          </div>
        </header>

        {loading && activePage !== 'workflows' && (
          <div className="content-card">
            Loading dashboard...
          </div>
        )}

        {error && activePage !== 'workflows' && (
          <div className="content-card red-text">
            {error}
          </div>
        )}

        {!loading && !error && activePage === 'dashboard' &&
          renderDashboard()}

        {activePage === 'workflows' && renderWorkflows()}

        {!loading && !error && activePage === 'executions' &&
          renderExecutions()}

        {!loading && !error && activePage === 'scheduler' &&
          renderScheduler()}

        {!loading && !error && activePage === 'backfill' &&
          renderBackfill()}

        {!loading && !error && activePage === 'logs' &&
          renderLogs()}

        <footer className="sidebar-footer">
          PyFlow Orchestrator © 2026 | Workflow Monitoring Platform
        </footer>
      </main>
    </div>
  )
}

export default App