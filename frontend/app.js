// frontend/app.js
const API_BASE = 'http://localhost:8000/api/v1';

// ===== СОСТОЯНИЕ =====
let token = localStorage.getItem('token');
let currentUser = null;
let currentProjectId = null;

// ===== DOM-ЭЛЕМЕНТЫ =====
const loginPage = document.getElementById('loginPage');
const projectsPage = document.getElementById('projectsPage');
const loginForm = document.getElementById('loginForm');
const loginError = document.getElementById('loginError');
const logoutBtn = document.getElementById('logoutBtn');
const userName = document.getElementById('userName');
const projectsList = document.getElementById('projectsList');
const projectForm = document.getElementById('projectForm');
const createProjectForm = document.getElementById('createProjectForm');
const showCreateProject = document.getElementById('showCreateProject');
const cancelProject = document.getElementById('cancelProject');
const taskModal = document.getElementById('taskModal');
const modalProjectTitle = document.getElementById('modalProjectTitle');
const tasksList = document.getElementById('tasksList');
const taskForm = document.getElementById('taskForm');
const closeModal = document.querySelector('.close-modal');

// ===== ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ =====
function showPage(page) {
    document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
    page.classList.add('active');
}

function getHeaders() {
    return {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
    };
}

function formatDate(dateStr) {
    return new Date(dateStr).toLocaleDateString('ru-RU');
}

// ===== ЛОГИН =====
loginForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const email = document.getElementById('email').value;
    const password = document.getElementById('password').value;

    try {
        const response = await fetch(`${API_BASE}/auth/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email, password })
        });

        if (!response.ok) {
            throw new Error('Неверный email или пароль');
        }

        const data = await response.json();
        token = data.access_token;
        localStorage.setItem('token', token);
        await loadUser();
        showPage(projectsPage);
        loadProjects();
    } catch (err) {
        loginError.textContent = err.message;
        loginError.classList.remove('hidden');
    }
});

// ===== ВЫХОД =====
logoutBtn.addEventListener('click', () => {
    localStorage.removeItem('token');
    token = null;
    showPage(loginPage);
    loginForm.reset();
});

// ===== ЗАГРУЗКА ПОЛЬЗОВАТЕЛЯ =====
async function loadUser() {
    try {
        const response = await fetch(`${API_BASE}/users/me`, {
            headers: getHeaders()
        });
        if (response.ok) {
            currentUser = await response.json();
            userName.textContent = currentUser.username;
        }
    } catch (err) {
        console.error('Ошибка загрузки пользователя:', err);
    }
}

// ===== ЗАГРУЗКА ПРОЕКТОВ =====
async function loadProjects() {
    projectsList.innerHTML = '<p class="loading">Загрузка...</p>';
    
    try {
        const response = await fetch(`${API_BASE}/projects/`, {
            headers: getHeaders()
        });
        
        if (!response.ok) throw new Error('Ошибка загрузки проектов');
        
        const projects = await response.json();
        
        if (projects.length === 0) {
            projectsList.innerHTML = '<p style="text-align:center;color:#6c757d;">Нет проектов. Создайте первый!</p>';
            return;
        }
        
        projectsList.innerHTML = projects.map(project => `
            <div class="project-card" data-id="${project.id}">
                <h3>${project.title}</h3>
                <p>${project.description || 'Нет описания'}</p>
                <div class="meta">
                    <span>📅 ${formatDate(project.created_at)}</span>
                    <button class="delete-btn" data-id="${project.id}">🗑️</button>
                </div>
            </div>
        `).join('');
        
        // Клик по карточке — открыть задачи
        document.querySelectorAll('.project-card').forEach(card => {
            card.addEventListener('click', (e) => {
                if (e.target.classList.contains('delete-btn')) return;
                const id = parseInt(card.dataset.id);
                openTaskModal(id);
            });
        });
        
        // Удаление проекта
        document.querySelectorAll('.delete-btn').forEach(btn => {
            btn.addEventListener('click', async (e) => {
                e.stopPropagation();
                const id = parseInt(btn.dataset.id);
                if (confirm('Удалить проект?')) {
                    await deleteProject(id);
                }
            });
        });
        
    } catch (err) {
        projectsList.innerHTML = `<p class="error">${err.message}</p>`;
    }
}

// ===== СОЗДАНИЕ ПРОЕКТА =====
showCreateProject.addEventListener('click', () => {
    createProjectForm.classList.remove('hidden');
});

cancelProject.addEventListener('click', () => {
    createProjectForm.classList.add('hidden');
    projectForm.reset();
});

projectForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const title = document.getElementById('projectTitle').value;
    const description = document.getElementById('projectDescription').value;
    
    try {
        const response = await fetch(`${API_BASE}/projects/`, {
            method: 'POST',
            headers: getHeaders(),
            body: JSON.stringify({ title, description })
        });
        
        if (!response.ok) throw new Error('Ошибка создания проекта');
        
        projectForm.reset();
        createProjectForm.classList.add('hidden');
        loadProjects();
    } catch (err) {
        alert(err.message);
    }
});

// ===== УДАЛЕНИЕ ПРОЕКТА =====
async function deleteProject(id) {
    try {
        const response = await fetch(`${API_BASE}/projects/${id}`, {
            method: 'DELETE',
            headers: getHeaders()
        });
        
        if (!response.ok) throw new Error('Ошибка удаления');
        loadProjects();
    } catch (err) {
        alert(err.message);
    }
}

// ===== ОТКРЫТЬ МОДАЛЬНОЕ ОКНО ЗАДАЧ =====
async function openTaskModal(projectId) {
    currentProjectId = projectId;
    taskModal.classList.remove('hidden');
    modalProjectTitle.textContent = 'Задачи проекта';
    tasksList.innerHTML = '<p class="loading">Загрузка...</p>';
    taskForm.reset();
    await loadTasks(projectId);
}

// ===== ЗАГРУЗКА ЗАДАЧ =====
async function loadTasks(projectId) {
    try {
        const response = await fetch(`${API_BASE}/tasks/project/${projectId}`, {
            headers: getHeaders()
        });
        
        if (!response.ok) throw new Error('Ошибка загрузки задач');
        
        const tasks = await response.json();
        
        if (tasks.length === 0) {
            tasksList.innerHTML = '<p style="text-align:center;color:#6c757d;">Нет задач. Добавьте первую!</p>';
            return;
        }
        
        tasksList.innerHTML = tasks.map(task => {
            const statusClass = `status-${task.status}`;
            const priorityClass = `priority-${task.priority}`;
            const statusLabels = {
                'pending': 'Ожидает',
                'in_progress': 'В работе',
                'done': 'Выполнена'
            };
            
            return `
                <div class="task-item ${priorityClass}">
                    <div class="task-info">
                        <div class="title">${task.title}</div>
                        <div class="description">${task.description || ''}</div>
                        <div class="meta">
                            <span class="status-badge ${statusClass}">${statusLabels[task.status] || task.status}</span>
                            <span>${task.priority}</span>
                            <span>📅 ${task.due_date ? formatDate(task.due_date) : 'Без срока'}</span>
                        </div>
                    </div>
                    <div class="task-actions">
                        <button class="btn-danger" onclick="deleteTask(${task.id})">🗑️</button>
                    </div>
                </div>
            `;
        }).join('');
        
    } catch (err) {
        tasksList.innerHTML = `<p class="error">${err.message}</p>`;
    }
}

// ===== СОЗДАНИЕ ЗАДАЧИ =====
taskForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const title = document.getElementById('taskTitle').value;
    const description = document.getElementById('taskDescription').value;
    const priority = document.getElementById('taskPriority').value;
    
    try {
        const response = await fetch(`${API_BASE}/tasks/`, {
            method: 'POST',
            headers: getHeaders(),
            body: JSON.stringify({
                title,
                description,
                project_id: currentProjectId,
                status: 'pending',
                priority
            })
        });
        
        if (!response.ok) throw new Error('Ошибка создания задачи');
        
        taskForm.reset();
        await loadTasks(currentProjectId);
    } catch (err) {
        alert(err.message);
    }
});

// ===== УДАЛЕНИЕ ЗАДАЧИ =====
window.deleteTask = async function(taskId) {
    if (!confirm('Удалить задачу?')) return;
    
    try {
        const response = await fetch(`${API_BASE}/tasks/${taskId}`, {
            method: 'DELETE',
            headers: getHeaders()
        });
        
        if (!response.ok) throw new Error('Ошибка удаления');
        await loadTasks(currentProjectId);
    } catch (err) {
        alert(err.message);
    }
};

// ===== МОДАЛЬНОЕ ОКНО =====
closeModal.addEventListener('click', () => {
    taskModal.classList.add('hidden');
});

window.addEventListener('click', (e) => {
    if (e.target === taskModal) {
        taskModal.classList.add('hidden');
    }
});

// ===== ИНИЦИАЛИЗАЦИЯ =====
if (token) {
    loadUser().then(() => {
        showPage(projectsPage);
        loadProjects();
    }).catch(() => {
        showPage(loginPage);
    });
} else {
    showPage(loginPage);
}