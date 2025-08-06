
document.addEventListener('DOMContentLoaded', () => {
    const loginForm = document.getElementById('login-form');
    const loginError = document.getElementById('login-error');
    const loginContainer = document.getElementById('login-container');
    const dashboard = document.getElementById('dashboard');
    const welcome = document.getElementById('welcome');
    const menus = document.getElementById('menus');
    const logoutBtn = document.getElementById('logout');

    const API_URL = 'http://127.0.0.1:8050';

    function showError(msg) {
        loginError.textContent = msg;
    }

    function clearError() {
        loginError.textContent = '';
    }

    function showDashboard(user) {
        loginContainer.classList.add('hidden');
        dashboard.classList.remove('hidden');
        welcome.textContent = `Welcome, ${user.username} (${user.role})`;
        renderMenus(user.role);
    }

    function renderMenus(role) {
        menus.innerHTML = '';
        const menuList = [
            {
                title: 'ENTER DATACENTER INFORMATION',
                actions: [
                    { label: 'SEARCH', roles: ['guest', 'admin', 'root'], api: '/datacenters', type: 'GET' },
                    { label: 'ADD', roles: ['admin', 'root'], api: '/datacenters', type: 'POST', form: [
                        { name: 'name', label: 'Name', type: 'text' },
                        { name: 'location', label: 'Location', type: 'text' }
                    ] },
                ]
            },
            // Add other menus here...
        ];
        if (role === 'root') {
            menuList.push({
                title: 'ROOT ONLY MENUS',
                actions: [
                    { label: 'USER MANAGEMENT', roles: ['root'], api: '/users', type: 'GET' },
                ]
            });
        }
        menuList.forEach(menu => {
            const card = document.createElement('div');
            card.className = 'menu-card';
            card.innerHTML = `<h3>${menu.title}</h3>`;
            menu.actions.forEach(action => {
                if (action.roles.includes(role)) {
                    const btn = document.createElement('button');
                    btn.textContent = action.label;
                    btn.onclick = () => handleAction(action);
                    card.appendChild(btn);
                }
            });
            menus.appendChild(card);
        });
    }

    async function handleAction(action) {
        alert(`Action: ${action.label}\nAPI: ${action.api}\nType: ${action.type}\nNot fully implemented yet.`);
    }

    function saveToken(token) {
        localStorage.setItem('access_token', token);
    }

    function getToken() {
        return localStorage.getItem('access_token');
    }

    function clearToken() {
        localStorage.removeItem('access_token');
    }

    async function fetchUser() {
        const token = getToken();
        if (!token) return null;
        try {
            const res = await fetch(`${API_URL}/me`, {
                headers: { 'Authorization': `Bearer ${token}` }
            });
            if (!res.ok) throw new Error('Invalid token');
            return await res.json();
        } catch {
            clearToken();
            return null;
        }
    }

    loginForm.onsubmit = async (e) => {
        e.preventDefault();
        clearError();
        const username = document.getElementById('username').value.trim();
        const password = document.getElementById('password').value;
        try {
            const res = await fetch(`${API_URL}/token`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
                body: `username=${encodeURIComponent(username)}&password=${encodeURIComponent(password)}`
            });
            const data = await res.json();
            if (!res.ok) {
                showError(data.detail || 'Login failed');
                return;
            }
            saveToken(data.access_token);
            const user = await fetchUser();
            if (user) showDashboard(user);
        } catch (err) {
            showError('Network Error');
        }
    };

    logoutBtn.onclick = () => {
        clearToken();
        dashboard.classList.add('hidden');
        loginContainer.classList.remove('hidden');
        loginForm.reset();
    };

    (async () => {
        const user = await fetchUser();
        if (user) {
            showDashboard(user);
        }
    })();
});
