// State Management
let currentUser = null;
let charts = {}; // Holds Chart.js instances to prevent redrawing bugs

// Initialize Application on DOM Load
document.addEventListener('DOMContentLoaded', () => {
    initTheme();
    checkAuthSession();
    setupNavigation();
    setupEventListeners();
    
    // Default Tab
    switchTab('dashboard');
});

// Toast Notifications Helper
function showToast(message, type = 'success') {
    const container = document.getElementById('toastContainer');
    const toast = document.createElement('div');
    toast.className = `toast ${type === 'danger' ? 'border-danger' : 'border-success'}`;
    
    let icon = 'fa-check-circle text-success';
    if (type === 'danger') icon = 'fa-exclamation-circle text-danger';
    if (type === 'warning') icon = 'fa-exclamation-triangle text-warning';
    
    toast.innerHTML = `
        <i class="fas ${icon}"></i>
        <span>${message}</span>
    `;
    
    container.appendChild(toast);
    
    // Auto remove toast
    setTimeout(() => {
        toast.style.animation = 'slideOut 0.3s forwards';
        setTimeout(() => toast.remove(), 300);
    }, 4000);
}

// Theme Management (Dark/Light)
function initTheme() {
    const savedTheme = localStorage.getItem('theme') || 'light';
    document.documentElement.setAttribute('data-theme', savedTheme);
    updateThemeIcon(savedTheme);
}

function toggleTheme() {
    const currentTheme = document.documentElement.getAttribute('data-theme');
    const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', newTheme);
    localStorage.setItem('theme', newTheme);
    updateThemeIcon(newTheme);
    showToast(`Switched to ${newTheme} theme`);
    
    // Re-draw charts to adapt to new theme colors if active
    refreshActiveTabCharts();
}

function updateThemeIcon(theme) {
    const icon = document.querySelector('.theme-toggle-btn i');
    if (icon) {
        icon.className = theme === 'dark' ? 'fas fa-sun' : 'fas fa-moon';
    }
}

// Auth Session Management
async function checkAuthSession() {
    try {
        const res = await fetch('/api/auth/me');
        if (res.ok) {
            const data = await res.json();
            if (data.logged_in) {
                currentUser = { username: data.username, role: data.role };
                updateUIForLoggedInUser();
                return;
            }
        }
    } catch (e) {
        console.error("Auth session check failed:", e);
    }
    updateUIForLoggedOutUser();
}

function updateUIForLoggedInUser() {
    document.getElementById('authBtn').style.display = 'none';
    document.getElementById('logoutBtn').style.display = 'flex';
    document.getElementById('sidebarProfile').style.display = 'flex';
    
    // Update name/avatar
    document.getElementById('profileName').textContent = currentUser.username;
    document.getElementById('profileRole').textContent = currentUser.role === 'admin' ? 'Administrator' : 'Farmer';
    document.getElementById('profileAvatar').textContent = currentUser.username.charAt(0).toUpperCase();
    
    // Show/hide admin link based on role
    const adminLink = document.getElementById('navAdmin');
    if (currentUser.role === 'admin') {
        adminLink.style.display = 'block';
    } else {
        adminLink.style.display = 'none';
    }
    
    // Load dashboard content
    loadDashboardData();
}

function updateUIForLoggedOutUser() {
    currentUser = null;
    document.getElementById('authBtn').style.display = 'flex';
    document.getElementById('logoutBtn').style.display = 'none';
    document.getElementById('sidebarProfile').style.display = 'none';
    document.getElementById('navAdmin').style.display = 'none';
    
    // Reset dashboard visuals
    document.getElementById('recentActivityList').innerHTML = `
        <li style="padding: 1rem; text-align: center; color: var(--text-secondary); font-size: 0.85rem;">
            Please login to view recent recommendations.
        </li>
    `;
    
    // Clear soil chart
    destroyChart('soilHistoryChart');
}

// Navigation & Tabs Setup
function setupNavigation() {
    const navLinks = document.querySelectorAll('.nav-links .nav-item a');
    navLinks.forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            const tabId = link.getAttribute('data-tab');
            
            // Switch navigation highlighting
            document.querySelectorAll('.nav-links .nav-item').forEach(item => item.classList.remove('active'));
            link.parentElement.classList.add('active');
            
            switchTab(tabId);
        });
    });
}

function switchTab(tabId) {
    // Hide all panels, show the selected one
    document.querySelectorAll('.view-panel').forEach(panel => panel.classList.remove('active'));
    
    const activePanel = document.getElementById(tabId);
    if (activePanel) {
        activePanel.classList.add('active');
    }
    
    // Update topbar header title
    const titles = {
        'dashboard': 'Farm Analytics Dashboard',
        'crop-recommendation': 'Smart Crop Recommendation',
        'fertilizer-recommendation': 'Fertilizer Prescriber',
        'yield-prediction': 'Crop Yield Predictor',
        'soil-analysis': 'Soil Health Analyzer',
        'profit-estimator': 'Profitability Estimator',
        'weather-dashboard': 'Weather & Crop Suitability',
        'assistant': 'AI Farming Assistant',
        'admin-portal': 'Platform Management Console'
    };
    
    document.getElementById('currentViewTitle').textContent = titles[tabId] || 'Agri-Intelligence';
    
    // Action triggers for specific tabs
    if (tabId === 'dashboard') {
        loadDashboardData();
    } else if (tabId === 'weather-dashboard') {
        loadWeatherData();
    } else if (tabId === 'admin-portal') {
        loadAdminStats();
    }
}

// Refresh Charts upon theme toggle
function refreshActiveTabCharts() {
    const activePanel = document.querySelector('.view-panel.active');
    if (!activePanel) return;
    
    if (activePanel.id === 'dashboard' && currentUser) {
        loadDashboardData();
    }
}

// Event Listeners Setup
function setupEventListeners() {
    // Theme toggle click
    document.querySelector('.theme-toggle-btn').addEventListener('click', toggleTheme);
    
    // Authentication Modal Controls
    const authModal = document.getElementById('authModal');
    document.getElementById('authBtn').addEventListener('click', () => showAuthModal('login'));
    document.getElementById('closeAuthModal').addEventListener('click', () => authModal.style.display = 'none');
    
    // Close modal when clicking backdrop
    authModal.addEventListener('click', (e) => {
        if (e.target === authModal) authModal.style.display = 'none';
    });
    
    // Switch between login & register
    document.getElementById('switchToRegister').addEventListener('click', (e) => {
        e.preventDefault();
        showAuthModal('register');
    });
    document.getElementById('switchToLogin').addEventListener('click', (e) => {
        e.preventDefault();
        showAuthModal('login');
    });
    
    // Submit Auth forms
    document.getElementById('authForm').addEventListener('submit', handleAuthSubmit);
    document.getElementById('logoutBtn').addEventListener('click', handleLogout);
    
    // Range inputs value updates
    setupRangeInputs();
    
    // Module Forms Submissions
    document.getElementById('cropForm').addEventListener('submit', handleCropSubmit);
    document.getElementById('fertilizerForm').addEventListener('submit', handleFertilizerSubmit);
    document.getElementById('yieldForm').addEventListener('submit', handleYieldSubmit);
    document.getElementById('soilForm').addEventListener('submit', handleSoilSubmit);
    document.getElementById('profitForm').addEventListener('submit', handleProfitSubmit);
    
    // Chatbot Submit
    document.getElementById('chatForm').addEventListener('submit', handleChatSubmit);
}

// Setup range sliders label updates
function setupRangeInputs() {
    const ranges = document.querySelectorAll('.form-control-range input[type="range"]');
    ranges.forEach(range => {
        const valueDisplay = range.nextElementSibling;
        range.addEventListener('input', () => {
            valueDisplay.textContent = range.value;
        });
    });
}

// Show Login / Register Modal
function showAuthModal(mode = 'login') {
    const authModal = document.getElementById('authModal');
    const title = document.getElementById('authModalTitle');
    const submitBtn = document.getElementById('authSubmitBtn');
    const toggleText = document.getElementById('authToggleText');
    const emailGroup = document.getElementById('emailGroup');
    
    authModal.style.display = 'flex';
    document.getElementById('authForm').reset();
    
    if (mode === 'login') {
        title.textContent = 'Sign In to Agri-Intelligence';
        submitBtn.innerHTML = '<i class="fas fa-sign-in-alt"></i> Sign In';
        emailGroup.style.display = 'none';
        document.getElementById('authEmail').removeAttribute('required');
        toggleText.innerHTML = `Don't have an account? <a href="#" id="switchToRegister">Register here</a>`;
        document.getElementById('switchToRegister').addEventListener('click', (e) => {
            e.preventDefault();
            showAuthModal('register');
        });
    } else {
        title.textContent = 'Create Farmer Account';
        submitBtn.innerHTML = '<i class="fas fa-user-plus"></i> Register';
        emailGroup.style.display = 'flex';
        document.getElementById('authEmail').setAttribute('required', 'true');
        toggleText.innerHTML = `Already have an account? <a href="#" id="switchToLogin">Sign In here</a>`;
        document.getElementById('switchToLogin').addEventListener('click', (e) => {
            e.preventDefault();
            showAuthModal('login');
        });
    }
    
    authModal.setAttribute('data-mode', mode);
}

// Authentication Actions
async function handleAuthSubmit(e) {
    e.preventDefault();
    const mode = document.getElementById('authModal').getAttribute('data-mode');
    const username = document.getElementById('authUsername').value;
    const password = document.getElementById('authPassword').value;
    
    let url = '/api/auth/login';
    let payload = { username, password };
    
    if (mode === 'register') {
        url = '/api/auth/register';
        payload.email = document.getElementById('authEmail').value;
    }
    
    try {
        const res = await fetch(url, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        const data = await res.json();
        
        if (res.ok) {
            showToast(data.message || 'Action completed successfully');
            document.getElementById('authModal').style.display = 'none';
            checkAuthSession();
        } else {
            showToast(data.error || 'Authentication error', 'danger');
        }
    } catch (err) {
        console.error("Auth error:", err);
        showToast('Server connection failed.', 'danger');
    }
}

async function handleLogout() {
    try {
        const res = await fetch('/api/auth/logout', { method: 'POST' });
        if (res.ok) {
            showToast('Logged out successfully');
            checkAuthSession();
            switchTab('dashboard');
        }
    } catch (e) {
        console.error(e);
    }
}

// Chart.js Manager Helpers
function destroyChart(chartId) {
    if (charts[chartId]) {
        charts[chartId].destroy();
        delete charts[chartId];
    }
}

function getThemeTextColors() {
    const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
    return {
        text: isDark ? '#94a3b8' : '#475569',
        border: isDark ? '#1e293b' : '#e2e8f0'
    };
}

// Load User Dashboard Data
async function loadDashboardData() {
    if (!currentUser) return;
    
    try {
        const res = await fetch('/api/dashboard/stats');
        if (!res.ok) return;
        
        const data = await res.json();
        
        // Populate stats cards
        const reportsCount = data.saved_reports.length;
        document.getElementById('dashReportsCount').textContent = reportsCount;
        
        if (data.soil_history.length > 0) {
            const latestSoil = data.soil_history[data.soil_history.length - 1];
            document.getElementById('dashSoilScore').textContent = `${latestSoil.score}/100`;
            document.getElementById('dashSoilStatus').textContent = latestSoil.score >= 80 ? 'Optimal' : (latestSoil.score >= 50 ? 'Moderate' : 'Deficient');
        } else {
            document.getElementById('dashSoilScore').textContent = 'N/A';
            document.getElementById('dashSoilStatus').textContent = 'No records';
        }
        
        // Populate recent activities list
        const activityList = document.getElementById('recentActivityList');
        activityList.innerHTML = '';
        
        if (data.recent_logs.length === 0) {
            activityList.innerHTML = `
                <li style="padding: 1rem; text-align: center; color: var(--text-secondary); font-size: 0.85rem;">
                    No recent predictions found. Use forms to generate predictions!
                </li>
            `;
        } else {
            data.recent_logs.forEach(log => {
                let details = '';
                if (log.module === 'Crop') {
                    details = `Recommended Crop: <strong>${log.outputs.crop_display}</strong> (Confidence: ${log.outputs.confidence})`;
                } else if (log.module === 'Fertilizer') {
                    details = `Recommended Fertilizer: <strong>${log.outputs.fertilizer}</strong> (${log.outputs.quantity})`;
                } else if (log.module === 'Yield') {
                    details = `Predicted Production: <strong>${log.outputs.estimated_yield}</strong> (Yield: ${log.outputs.yield_per_hectare})`;
                } else if (log.module === 'Soil') {
                    details = `Analyzed Soil Health Score: <strong>${log.outputs.score}/100</strong> (${log.outputs.alert_status})`;
                }
                
                const date = new Date(log.timestamp).toLocaleDateString(undefined, {month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit'});
                
                const li = document.createElement('li');
                li.style.padding = '0.75rem 1rem';
                li.style.borderBottom = '1px solid var(--border-color)';
                li.style.display = 'flex';
                li.style.justifyContent = 'space-between';
                li.style.alignItems = 'center';
                li.style.fontSize = '0.85rem';
                
                li.innerHTML = `
                    <div>
                        <span class="badge bg-success" style="margin-right: 0.5rem; font-size: 0.65rem;">${log.module}</span>
                        <span>${details}</span>
                    </div>
                    <span style="color: var(--text-secondary); font-size: 0.75rem;">${date}</span>
                `;
                activityList.appendChild(li);
            });
        }
        
        // Populate saved reports list
        const reportsList = document.getElementById('dashboardReportsList');
        reportsList.innerHTML = '';
        if (data.saved_reports.length === 0) {
            reportsList.innerHTML = `
                <li style="padding: 1rem; text-align: center; color: var(--text-secondary); font-size: 0.85rem;">
                    No saved reports yet. Submit modules and save results to generate reports.
                </li>
            `;
        } else {
            data.saved_reports.forEach(report => {
                const li = document.createElement('li');
                li.style.padding = '0.75rem 1rem';
                li.style.borderBottom = '1px solid var(--border-color)';
                li.style.display = 'flex';
                li.style.justifyContent = 'space-between';
                li.style.alignItems = 'center';
                li.style.fontSize = '0.85rem';
                
                const date = new Date(report.timestamp).toLocaleDateString();
                
                li.innerHTML = `
                    <div>
                        <i class="far fa-file-alt text-success" style="margin-right: 0.5rem;"></i>
                        <strong>${report.title}</strong> - <span style="color: var(--text-secondary);">${report.description}</span>
                    </div>
                    <span style="color: var(--text-secondary); font-size: 0.75rem;">${date}</span>
                `;
                reportsList.appendChild(li);
            });
        }
        
        // Draw soil history chart
        drawSoilHistoryChart(data.soil_history);
        
    } catch (e) {
        console.error("Dashboard statistics loading failed:", e);
    }
}

function drawSoilHistoryChart(history) {
    destroyChart('soilHistoryChart');
    if (history.length === 0) return;
    
    const ctx = document.getElementById('soilHistoryChart').getContext('2d');
    const colors = getThemeTextColors();
    
    const labels = history.map(h => h.timestamp);
    const scores = history.map(h => h.score);
    
    charts['soilHistoryChart'] = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Soil Health Score',
                data: scores,
                borderColor: '#10b981',
                backgroundColor: 'rgba(16, 185, 129, 0.1)',
                fill: true,
                tension: 0.3,
                borderWidth: 2,
                pointBackgroundColor: '#10b981'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false }
            },
            scales: {
                x: {
                    grid: { color: colors.border },
                    ticks: { color: colors.text }
                },
                y: {
                    min: 0,
                    max: 100,
                    grid: { color: colors.border },
                    ticks: { color: colors.text }
                }
            }
        }
    });
}

// Module 1: Crop Recommendation Submit
async function handleCropSubmit(e) {
    e.preventDefault();
    
    const payload = {
        N: document.getElementById('cropN').value,
        P: document.getElementById('cropP').value,
        K: document.getElementById('cropK').value,
        ph: document.getElementById('cropPh').value,
        temperature: document.getElementById('cropTemp').value,
        humidity: document.getElementById('cropHum').value,
        rainfall: document.getElementById('cropRain').value
    };
    
    const resultBox = document.getElementById('cropResultBox');
    resultBox.style.display = 'none';
    
    try {
        const res = await fetch('/api/crop/recommend', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        const data = await res.json();
        
        if (res.ok) {
            resultBox.style.display = 'block';
            
            // Populate content
            document.getElementById('resCropName').textContent = data.crop_display;
            document.getElementById('resCropConfidence').textContent = data.confidence;
            document.getElementById('resCropYield').textContent = data.expected_yield;
            document.getElementById('resCropDuration').textContent = data.growing_duration;
            document.getElementById('resCropDemand').textContent = data.market_demand;
            document.getElementById('resCropDesc').textContent = data.description;
            
            // Alternatives list
            const altContainer = document.getElementById('resCropAlternatives');
            altContainer.innerHTML = '';
            data.alternatives.forEach(alt => {
                const badge = document.createElement('span');
                badge.className = 'badge bg-success';
                badge.style.marginRight = '0.5rem';
                badge.style.marginBottom = '0.5rem';
                badge.textContent = alt;
                altContainer.appendChild(badge);
            });
            
            // Set image or default
            const imgIcon = document.getElementById('resCropImgIcon');
            imgIcon.innerHTML = `<i class="fas fa-seedling"></i>`; // Standard fallback icon
            
            showToast('Crop recommendation computed!');
            
            // Show save report button if logged in
            setupSaveReportButton('saveCropReportBtn', 'Crop Recommendation Report', `AI advised growing ${data.crop_display}`, data);
            
        } else {
            showToast(data.error || 'Failed to analyze crops.', 'danger');
        }
    } catch (err) {
        console.error(err);
        showToast('Server connection error.', 'danger');
    }
}

// Module 2: Fertilizer Recommendation Submit
async function handleFertilizerSubmit(e) {
    e.preventDefault();
    
    const payload = {
        Nitrogen: document.getElementById('fertN').value,
        Phosphorus: document.getElementById('fertP').value,
        Potassium: document.getElementById('fertK').value,
        Crop_Type: document.getElementById('fertCrop').value,
        Soil_Type: document.getElementById('fertSoil').value,
        Moisture: document.getElementById('fertMoisture').value,
        Temperature: document.getElementById('fertTemp').value,
        Humidity: document.getElementById('fertHum').value
    };
    
    const resultBox = document.getElementById('fertResultBox');
    resultBox.style.display = 'none';
    
    try {
        const res = await fetch('/api/fertilizer/recommend', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        const data = await res.json();
        
        if (res.ok) {
            resultBox.style.display = 'block';
            
            document.getElementById('resFertName').textContent = data.fertilizer;
            document.getElementById('resFertQty').textContent = data.quantity;
            document.getElementById('resFertInstruct').textContent = data.instructions;
            
            // Deficiencies lists
            const defContainer = document.getElementById('resFertDeficiencies');
            defContainer.innerHTML = '';
            data.deficiencies.forEach(def => {
                const li = document.createElement('li');
                li.style.fontSize = '0.85rem';
                li.style.marginBottom = '0.25rem';
                li.innerHTML = `<i class="fas fa-exclamation-circle text-warning" style="margin-right: 0.5rem;"></i> ${def}`;
                defContainer.appendChild(li);
            });
            
            // Draw NPK comparison Chart
            drawNPKChart(data.current_npk, data.target_npk);
            
            showToast('Fertilizer recommendations calculated!');
            setupSaveReportButton('saveFertReportBtn', 'Fertilizer Prescriber Report', `Calculated ${data.fertilizer} requirements`, data);
        } else {
            showToast(data.error || 'Failed to prescribe fertilizer', 'danger');
        }
    } catch (e) {
        console.error(e);
        showToast('Connection failed.', 'danger');
    }
}

function drawNPKChart(current, target) {
    destroyChart('fertNPKChart');
    const ctx = document.getElementById('fertNPKChart').getContext('2d');
    const colors = getThemeTextColors();
    
    charts['fertNPKChart'] = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['Nitrogen (N)', 'Phosphorus (P)', 'Potassium (K)'],
            datasets: [
                {
                    label: 'Current Soil NPK',
                    data: current,
                    backgroundColor: 'rgba(245, 158, 11, 0.7)',
                    borderColor: '#f59e0b',
                    borderWidth: 1
                },
                {
                    label: 'Target Requirement',
                    data: target,
                    backgroundColor: 'rgba(16, 185, 129, 0.7)',
                    borderColor: '#10b981',
                    borderWidth: 1
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: {
                    grid: { color: colors.border },
                    ticks: { color: colors.text }
                },
                y: {
                    grid: { color: colors.border },
                    ticks: { color: colors.text }
                }
            }
        }
    });
}

// Module 3: Crop Yield Predictor Submit
async function handleYieldSubmit(e) {
    e.preventDefault();
    
    const payload = {
        Crop: document.getElementById('yieldCrop').value,
        Area: document.getElementById('yieldArea').value,
        Temperature: document.getElementById('yieldTemp').value,
        Rainfall: document.getElementById('yieldRain').value,
        Nitrogen: document.getElementById('yieldN').value,
        Phosphorus: document.getElementById('yieldP').value,
        Potassium: document.getElementById('yieldK').value
    };
    
    const resultBox = document.getElementById('yieldResultBox');
    resultBox.style.display = 'none';
    
    try {
        const res = await fetch('/api/yield/predict', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        const data = await res.json();
        
        if (res.ok) {
            resultBox.style.display = 'block';
            
            document.getElementById('resYieldValue').textContent = data.estimated_yield;
            document.getElementById('resYieldPerHa').textContent = data.yield_per_hectare;
            document.getElementById('resYieldConfidence').textContent = data.yield_confidence;
            
            // Risk checklist
            const riskContainer = document.getElementById('resYieldRisks');
            riskContainer.innerHTML = '';
            data.risk_assessment.forEach(risk => {
                const li = document.createElement('li');
                li.style.fontSize = '0.85rem';
                li.style.marginBottom = '0.25rem';
                
                let isGood = risk.includes("within optimal");
                let iconClass = isGood ? 'fa-check-circle text-success' : 'fa-exclamation-triangle text-danger';
                
                li.innerHTML = `<i class="fas ${iconClass}" style="margin-right: 0.5rem;"></i> ${risk}`;
                riskContainer.appendChild(li);
            });
            
            // Draw Yield visual helper chart
            drawYieldBarChart(data.raw_yield, payload.Area);
            
            showToast('Yield predictions generated successfully!');
            setupSaveReportButton('saveYieldReportBtn', 'Yield Prediction Report', `Estimated total harvest of ${data.estimated_yield}`, data);
        } else {
            showToast(data.error || 'Failed to estimate yield', 'danger');
        }
    } catch (e) {
        console.error(e);
        showToast('Connection failed.', 'danger');
    }
}

function drawYieldBarChart(rawYield, area) {
    destroyChart('yieldComparisonChart');
    const ctx = document.getElementById('yieldComparisonChart').getContext('2d');
    const colors = getThemeTextColors();
    
    // Create comparative baselines
    const lowYield = rawYield * 0.7;
    const highYield = rawYield * 1.3;
    
    charts['yieldComparisonChart'] = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['Low Output Est.', 'Your Predicted Yield', 'High Output Est.'],
            datasets: [{
                label: 'Production (Tons)',
                data: [lowYield, rawYield, highYield],
                backgroundColor: ['rgba(239, 68, 68, 0.6)', 'rgba(16, 185, 129, 0.7)', 'rgba(59, 130, 246, 0.6)'],
                borderColor: ['#ef4444', '#10b981', '#3b82f6'],
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: false } },
            scales: {
                x: {
                    grid: { color: colors.border },
                    ticks: { color: colors.text }
                },
                y: {
                    grid: { color: colors.border },
                    ticks: { color: colors.text }
                }
            }
        }
    });
}

// Module 4: Soil Health Analyzer Submit
async function handleSoilSubmit(e) {
    e.preventDefault();
    
    const payload = {
        N: document.getElementById('soilN').value,
        P: document.getElementById('soilP').value,
        K: document.getElementById('soilK').value,
        ph: document.getElementById('soilPh').value
    };
    
    const resultBox = document.getElementById('soilResultBox');
    resultBox.style.display = 'none';
    
    try {
        const res = await fetch('/api/soil/analyze', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        const data = await res.json();
        
        if (res.ok) {
            resultBox.style.display = 'block';
            
            // Animate Circle SVG Gauge
            animateSoilScoreCircle(data.score, data.badge_color);
            
            document.getElementById('resSoilStatusBadge').textContent = data.alert_status;
            document.getElementById('resSoilStatusBadge').className = `badge ${data.badge_color}`;
            
            // Warnings lists
            const alertsContainer = document.getElementById('resSoilAlerts');
            alertsContainer.innerHTML = '';
            data.deficiency_alerts.forEach(alert => {
                const li = document.createElement('li');
                li.style.fontSize = '0.85rem';
                li.style.marginBottom = '0.25rem';
                
                let isDef = !alert.includes("No primary");
                let iconClass = isDef ? 'fa-times-circle text-danger' : 'fa-check-circle text-success';
                
                li.innerHTML = `<i class="fas ${iconClass}" style="margin-right: 0.5rem;"></i> ${alert}`;
                alertsContainer.appendChild(li);
            });
            
            // Suggestions lists
            const suggContainer = document.getElementById('resSoilSuggestions');
            suggContainer.innerHTML = '';
            data.improvement_suggestions.forEach(sugg => {
                const li = document.createElement('li');
                li.style.fontSize = '0.85rem';
                li.style.marginBottom = '0.25rem';
                li.innerHTML = `<i class="fas fa-hand-holding-heart text-success" style="margin-right: 0.5rem;"></i> ${sugg}`;
                suggContainer.appendChild(li);
            });
            
            showToast('Soil analysis completed!');
            setupSaveReportButton('saveSoilReportBtn', 'Soil Health ReportCard', `Analyzed score of ${data.score}/100`, data);
        } else {
            showToast(data.error || 'Failed to analyze soil parameters', 'danger');
        }
    } catch (e) {
        console.error(e);
        showToast('Connection failed.', 'danger');
    }
}

function animateSoilScoreCircle(score, badgeColor) {
    const circle = document.getElementById('soilGaugeProgress');
    const textVal = document.getElementById('soilGaugeValue');
    
    // Circumference = 2 * PI * r = 2 * 3.14159 * 70 = 439.8 ~ 440
    const circumference = 440;
    const offset = circumference - (score / 100) * circumference;
    
    circle.style.strokeDashoffset = offset;
    textVal.textContent = score;
    
    // Color gauge depending on score category
    if (score >= 80) {
        circle.style.stroke = '#10b981';
    } else if (score >= 50) {
        circle.style.stroke = '#f59e0b';
    } else {
        circle.style.stroke = '#ef4444';
    }
}

// Module 5: Profit Estimator Submit
async function handleProfitSubmit(e) {
    e.preventDefault();
    
    const payload = {
        Crop: document.getElementById('profitCrop').value,
        Area: document.getElementById('profitArea').value,
        Yield: document.getElementById('profitYield').value
    };
    
    const resultBox = document.getElementById('profitResultBox');
    resultBox.style.display = 'none';
    
    try {
        const res = await fetch('/api/profit/estimate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        const data = await res.json();
        
        if (res.ok) {
            resultBox.style.display = 'block';
            
            document.getElementById('resProfitRevenue').textContent = data.revenue;
            document.getElementById('resProfitExpenses').textContent = data.expenses;
            document.getElementById('resProfitNet').textContent = data.profit;
            document.getElementById('resProfitMargin').textContent = data.profit_margin;
            
            // Color profit value text
            const netVal = document.getElementById('resProfitNet');
            if (data.profit.includes('-')) {
                netVal.style.color = 'var(--accent-red)';
            } else {
                netVal.style.color = 'var(--accent-green)';
            }
            
            // Draw Chart comparing Revenue, total Expenses, and breakdowns
            drawProfitChart(data.chart_data);
            
            showToast('Profit breakdown calculated!');
            setupSaveReportButton('saveProfitReportBtn', 'Profit Estimator Report', `Estimated profit of ${data.profit}`, data);
        } else {
            showToast(data.error || 'Failed to estimate financials', 'danger');
        }
    } catch (e) {
        console.error(e);
        showToast('Connection failed.', 'danger');
    }
}

function drawProfitChart(chartData) {
    destroyChart('profitComparisonChart');
    const ctx = document.getElementById('profitComparisonChart').getContext('2d');
    const colors = getThemeTextColors();
    
    charts['profitComparisonChart'] = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: chartData.labels,
            datasets: [{
                label: 'Cash Flow ($)',
                data: chartData.values,
                backgroundColor: ['#10b981', '#ef4444', '#f59e0b', '#3b82f6', '#8b5cf6'],
                borderWidth: 0,
                borderRadius: 8
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: false } },
            scales: {
                x: {
                    grid: { color: colors.border },
                    ticks: { color: colors.text }
                },
                y: {
                    grid: { color: colors.border },
                    ticks: { color: colors.text }
                }
            }
        }
    });
}

// Module 6: Weather Dashboard Data loader
async function loadWeatherData() {
    try {
        const res = await fetch('/api/weather/data');
        if (!res.ok) return;
        const data = await res.json();
        
        document.getElementById('weathTemp').textContent = data.temperature;
        document.getElementById('weathHum').textContent = data.humidity;
        document.getElementById('weathRain').textContent = data.rainfall;
        
        document.getElementById('weathSuitScore').textContent = `${data.suitability_score}/100`;
        document.getElementById('weathSuitText').textContent = data.suitability_text;
        document.getElementById('weathSuitText').className = `badge ${data.badge_class}`;
        
        const list = document.getElementById('weathImpactList');
        list.innerHTML = '';
        data.weather_impact.forEach(imp => {
            const li = document.createElement('li');
            li.style.fontSize = '0.85rem';
            li.style.marginBottom = '0.25rem';
            
            let isWarning = imp.includes("Warning") || imp.includes("Alert");
            let iconClass = isWarning ? 'fa-exclamation-triangle text-warning' : 'fa-check-circle text-success';
            
            li.innerHTML = `<i class="fas ${iconClass}" style="margin-right: 0.5rem;"></i> ${imp}`;
            list.appendChild(li);
        });
        
    } catch (e) {
        console.error("Weather stats loading failed:", e);
    }
}

// Module 7: AI Farming Assistant Chatbot Submit
async function handleChatSubmit(e) {
    e.preventDefault();
    
    const input = document.getElementById('chatInput');
    const text = input.value.trim();
    if (!text) return;
    
    appendMessage(text, 'user');
    input.value = '';
    
    // Show typing loader placeholder
    const loader = appendMessage("Thinking...", 'bot loader');
    
    try {
        const res = await fetch('/api/chatbot/message', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message: text })
        });
        const data = await res.json();
        
        // Remove loader, append real response
        loader.remove();
        
        if (res.ok) {
            appendMessage(data.response, 'bot');
        } else {
            appendMessage("I had trouble reaching my databases. Please try asking again in a moment.", 'bot');
        }
    } catch (e) {
        loader.remove();
        appendMessage("Connection to the Agri-Intelligence server failed.", 'bot');
    }
}

function appendMessage(text, sender) {
    const messages = document.getElementById('chatMessages');
    const bubble = document.createElement('div');
    bubble.className = `chat-bubble ${sender}`;
    
    // Quick formatting for markdown headers and list points
    let formattedText = text
        .replace(/### (.*)/g, '<h3>$1</h3>')
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/- (.*)/g, '<li>$1</li>')
        .replace(/\n\n/g, '<p></p>')
        .replace(/\n/g, '<br>');
        
    // Wrap list points in ul
    if (formattedText.includes('<li>')) {
        // Simple regex replace wrappers
        formattedText = formattedText.replace(/(<li>.*<\/li>)/gs, '<ul>$1</ul>');
    }
    
    bubble.innerHTML = formattedText;
    messages.appendChild(bubble);
    
    // Auto scroll chat to bottom
    messages.scrollTop = messages.scrollHeight;
    
    return bubble;
}

// Report Saving System Driver
function setupSaveReportButton(btnId, title, defaultDesc, dataPayload) {
    const btn = document.getElementById(btnId);
    if (!btn) return;
    
    // If user is not logged in, hide or disable save button
    if (!currentUser) {
        btn.innerHTML = '<i class="fas fa-lock"></i> Login to Save Report';
        btn.onclick = () => showAuthModal('login');
        return;
    }
    
    btn.innerHTML = '<i class="far fa-save"></i> Save Report';
    btn.onclick = async () => {
        try {
            const res = await fetch('/api/reports/save', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    title: title,
                    description: defaultDesc,
                    content: dataPayload
                })
            });
            if (res.ok) {
                showToast("Report saved to your dashboard!");
                btn.innerHTML = '<i class="fas fa-check"></i> Saved';
                btn.onclick = null; // Disable clicking again
            } else {
                showToast("Failed to save report.", "danger");
            }
        } catch (e) {
            showToast("Server connection error.", "danger");
        }
    };
}

// Admin Panel Controller
async function loadAdminStats() {
    if (!currentUser || currentUser.role !== 'admin') return;
    
    try {
        const res = await fetch('/api/admin/stats');
        if (!res.ok) return;
        const data = await res.json();
        
        document.getElementById('adminTotalUsers').textContent = data.users_count;
        document.getElementById('adminTotalPredictions').textContent = data.logs_count;
        
        // Model metrics display
        document.getElementById('adminCropAlgorithm').textContent = data.ml_metrics.crop.algorithm;
        document.getElementById('adminFertAlgorithm').textContent = data.ml_metrics.fertilizer.algorithm;
        document.getElementById('adminYieldAlgorithm').textContent = data.ml_metrics.yield.algorithm;
        
        // Users Table
        const usersTable = document.getElementById('adminUsersTable');
        usersTable.innerHTML = '';
        data.users.forEach(user => {
            const tr = document.createElement('tr');
            const date = new Date(user.created_at).toLocaleDateString();
            
            tr.innerHTML = `
                <td>${user.id}</td>
                <td><strong>${user.username}</strong></td>
                <td>${user.email || 'N/A'}</td>
                <td><span class="badge ${user.role === 'admin' ? 'bg-danger' : 'bg-success'}">${user.role}</span></td>
                <td>${date}</td>
                <td>
                    <button class="text-danger-btn" onclick="deleteUser(${user.id}, '${user.username}')">
                        <i class="far fa-trash-alt"></i>
                    </button>
                </td>
            `;
            usersTable.appendChild(tr);
        });
        
        // Logs Table
        const logsTable = document.getElementById('adminLogsTable');
        logsTable.innerHTML = '';
        data.logs.forEach(log => {
            const tr = document.createElement('tr');
            const date = new Date(log.timestamp).toLocaleDateString(undefined, {month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit'});
            
            tr.innerHTML = `
                <td>#${log.id}</td>
                <td>${log.username}</td>
                <td><span class="badge bg-success">${log.module}</span></td>
                <td>${date}</td>
            `;
            logsTable.appendChild(tr);
        });
        
        // Draw Predictions share chart
        drawPredictionsShareChart(data.module_counts);
        
    } catch (e) {
        console.error("Admin stats loading error:", e);
    }
}

function drawPredictionsShareChart(counts) {
    destroyChart('adminPredictionsShareChart');
    const ctx = document.getElementById('adminPredictionsShareChart').getContext('2d');
    
    const labels = Object.keys(counts).map(c => c.toUpperCase());
    const values = Object.values(counts);
    
    charts['adminPredictionsShareChart'] = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: values,
                backgroundColor: ['#10b981', '#f59e0b', '#3b82f6', '#8b5cf6'],
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { position: 'bottom' }
            }
        }
    });
}

// Admin delete user action
async function deleteUser(id, name) {
    if (!confirm(`Are you sure you want to delete user "${name}"?`)) return;
    
    try {
        const res = await fetch(`/api/admin/users/${id}`, { method: 'DELETE' });
        const data = await res.json();
        
        if (res.ok) {
            showToast(data.message);
            loadAdminStats(); // refresh
        } else {
            showToast(data.error || 'Failed to delete user', 'danger');
        }
    } catch (e) {
        showToast('Connection failed.', 'danger');
    }
}

// Admin Add User Modal click
document.getElementById('adminAddUserForm')?.addEventListener('submit', async (e) => {
    e.preventDefault();
    const payload = {
        username: document.getElementById('adminAddUsername').value,
        email: document.getElementById('adminAddEmail').value,
        password: 'Password123!', // default password
        role: document.getElementById('adminAddRole').value
    };
    
    try {
        const res = await fetch('/api/admin/users', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        const data = await res.json();
        
        if (res.ok) {
            showToast(data.message);
            document.getElementById('adminAddUserForm').reset();
            loadAdminStats();
        } else {
            showToast(data.error || 'Failed to create user', 'danger');
        }
    } catch (e) {
        showToast('Connection failed.', 'danger');
    }
});
