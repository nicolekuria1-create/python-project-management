const statusText = document.getElementById("statusText");
const refreshBtn = document.getElementById("refreshBtn");

const userCount = document.getElementById("userCount");
const projectCount = document.getElementById("projectCount");
const taskCount = document.getElementById("taskCount");
const completedCount = document.getElementById("completedCount");

const projectsBody = document.getElementById("projectsBody");
const tasksBody = document.getElementById("tasksBody");

function setStatus(message) {
    statusText.textContent = message;
}

function findUserName(users, ownerId) {
    const match = users.find((user) => user.id === ownerId);
    return match ? match.name : "Unknown";
}

function renderProjects(users, projects) {
    projectsBody.innerHTML = "";

    if (!projects.length) {
        projectsBody.innerHTML = '<tr><td colspan="5">No projects found.</td></tr>';
        return;
    }

    projects.forEach((project) => {
        const row = document.createElement("tr");
        row.innerHTML = `
      <td>${project.id}</td>
      <td>${project.title}</td>
      <td>${findUserName(users, project.owner_id)}</td>
      <td>${project.due_date}</td>
      <td>${project.task_ids.length ? project.task_ids.join(", ") : "-"}</td>
    `;
        projectsBody.appendChild(row);
    });
}

function renderTasks(tasks) {
    tasksBody.innerHTML = "";

    if (!tasks.length) {
        tasksBody.innerHTML = '<tr><td colspan="4">No tasks found.</td></tr>';
        return;
    }

    tasks.forEach((task) => {
        const row = document.createElement("tr");
        const assigned = task.assigned_to.length ? task.assigned_to.join(", ") : "-";
        row.innerHTML = `
      <td>${task.id}</td>
      <td>${task.title}</td>
      <td><span class="badge ${task.status}">${task.status}</span></td>
      <td>${assigned}</td>
    `;
        tasksBody.appendChild(row);
    });
}

function renderCounts(users, projects, tasks) {
    userCount.textContent = String(users.length);
    projectCount.textContent = String(projects.length);
    taskCount.textContent = String(tasks.length);
    completedCount.textContent = String(tasks.filter((task) => task.status === "complete").length);
}

async function loadData() {
    setStatus("Refreshing...");
    const cacheBypass = `?t=${Date.now()}`;

    try {
        const response = await fetch(`data/tracker_data.json${cacheBypass}`);
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}`);
        }

        const data = await response.json();
        const users = data.users || [];
        const projects = data.projects || [];
        const tasks = data.tasks || [];

        renderCounts(users, projects, tasks);
        renderProjects(users, projects);
        renderTasks(tasks);
        setStatus(`Updated at ${new Date().toLocaleTimeString()}`);
    } catch (error) {
        setStatus(`Failed to load data: ${error.message}`);
    }
}

refreshBtn.addEventListener("click", loadData);
loadData();
setInterval(loadData, 5000);
