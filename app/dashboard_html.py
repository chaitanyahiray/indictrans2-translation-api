DASHBOARD_HTML = """<!DOCTYPE html>
<html lang="en" class="h-full bg-slate-950">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>IndicTrans2 Cache API - Admin Dashboard</title>
    <!-- Tailwind CSS CDN -->
    <script src="https://cdn.tailwindcss.com"></script>
    <!-- ChartJS CDN -->
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <!-- Google Fonts -->
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
    <script>
        tailwind.config = {
            theme: {
                extend: {
                    fontFamily: {
                        sans: ['Plus Jakarta Sans', 'sans-serif'],
                    },
                }
            }
        }
    </script>
    <style>
        body {
            font-family: 'Plus Jakarta Sans', sans-serif;
            background: radial-gradient(circle at top right, rgba(99, 102, 241, 0.08), transparent 40%),
                        radial-gradient(circle at bottom left, rgba(168, 85, 247, 0.08), transparent 40%),
                        #020617;
        }
        .glass-card {
            background: rgba(15, 23, 42, 0.65);
            backdrop-filter: blur(16px);
            -webkit-backdrop-filter: blur(16px);
            border: 1px solid rgba(255, 255, 255, 0.08);
        }
        .input-glow:focus {
            box-shadow: 0 0 15px rgba(99, 102, 241, 0.15);
            border-color: rgba(99, 102, 241, 0.5);
        }
        /* Custom scrollbar */
        ::-webkit-scrollbar {
            width: 6px;
            height: 6px;
        }
        ::-webkit-scrollbar-track {
            background: #020617;
        }
        ::-webkit-scrollbar-thumb {
            background: #1e293b;
            border-radius: 4px;
        }
        ::-webkit-scrollbar-thumb:hover {
            background: #334155;
        }
    </style>
</head>
<body class="h-full text-slate-100 flex flex-col antialiased">

    <!-- LOGIN SCREEN -->
    <div id="login-container" class="flex-1 flex items-center justify-center p-4">
        <div class="glass-card w-full max-w-md p-8 rounded-3xl shadow-2xl relative overflow-hidden transition-all duration-300">
            <!-- Decorative gradient blur -->
            <div class="absolute -top-10 -right-10 w-32 h-32 bg-indigo-500/10 rounded-full blur-2xl"></div>
            <div class="absolute -bottom-10 -left-10 w-32 h-32 bg-purple-500/10 rounded-full blur-2xl"></div>

            <div class="text-center mb-8 relative z-10">
                <div class="inline-flex items-center justify-center p-3 bg-indigo-500/10 rounded-2xl mb-4 border border-indigo-500/20">
                    <svg class="w-8 h-8 text-indigo-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 002 2h2a2 2 0 002-2z"></path>
                    </svg>
                </div>
                <h1 class="text-2xl font-extrabold tracking-tight text-white">IndicTrans2 Dashboard</h1>
                <p class="text-slate-400 text-sm mt-1">Sign in with dashboard credentials to monitor API analytics</p>
            </div>

            <form id="login-form" class="space-y-6 relative z-10">
                <div>
                    <label for="email" class="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-2">Email Address</label>
                    <input type="email" id="email" required
                           class="w-full bg-slate-950/50 border border-slate-800 text-white rounded-xl px-4 py-3 text-sm focus:outline-none input-glow transition-all placeholder:text-slate-600"
                           placeholder="chaitanyahiray1536@gmail.com">
                </div>
                <div>
                    <label for="password" class="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-2">Password</label>
                    <input type="password" id="password" required
                           class="w-full bg-slate-950/50 border border-slate-800 text-white rounded-xl px-4 py-3 text-sm focus:outline-none input-glow transition-all placeholder:text-slate-600"
                           placeholder="••••••••">
                </div>
                <div id="login-error" class="hidden text-rose-400 text-xs font-medium text-center bg-rose-500/10 border border-rose-500/20 py-2 rounded-xl">
                    Invalid email or password credentials.
                </div>
                <button type="submit" 
                        class="w-full py-3 bg-gradient-to-r from-indigo-500 to-purple-600 hover:from-indigo-600 hover:to-purple-700 text-white font-semibold rounded-xl text-sm transition-all shadow-lg hover:shadow-indigo-500/25 active:scale-[0.98]">
                    Unlock Monitoring
                </button>
            </form>
        </div>
    </div>

    <!-- MAIN DASHBOARD CONTENT -->
    <div id="dashboard-container" class="hidden flex-1 flex flex-col overflow-hidden">
        <!-- TOPBAR -->
        <header class="glass-card border-b border-white/5 py-4 px-6 md:px-8 flex items-center justify-between sticky top-0 z-50">
            <div class="flex items-center gap-3">
                <div class="p-2 bg-indigo-500/10 rounded-xl border border-indigo-500/20">
                    <svg class="w-6 h-6 text-indigo-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z"></path>
                    </svg>
                </div>
                <div>
                    <h2 class="text-base font-bold tracking-tight text-white">IndicTrans2 Analytics</h2>
                    <div class="flex items-center gap-2 mt-0.5">
                        <span class="inline-block w-2.5 h-2.5 bg-emerald-500 rounded-full animate-pulse"></span>
                        <span class="text-[10px] text-slate-400 font-medium uppercase tracking-wider">Connected to VM</span>
                    </div>
                </div>
            </div>

            <div class="flex items-center gap-4">
                <span class="hidden md:inline-block text-xs font-semibold text-slate-400 bg-slate-900 border border-slate-800 px-3 py-1.5 rounded-xl">
                    Logged in as: <span class="text-indigo-400 font-bold">chaitanyahiray1536@gmail.com</span>
                </span>
                
                <button id="refresh-btn" onclick="fetchAnalytics()" class="p-2 bg-slate-900 hover:bg-slate-800 border border-slate-800 rounded-xl transition-all hover:scale-105 active:scale-[0.98] text-slate-300 hover:text-white" title="Refresh Data">
                    <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 1121.21 8H18.2"></path>
                    </svg>
                </button>
                
                <button onclick="logout()" class="p-2 bg-rose-500/10 hover:bg-rose-500/20 border border-rose-500/20 text-rose-400 rounded-xl transition-all hover:scale-105 active:scale-[0.98]" title="Logout">
                    <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1"></path>
                    </svg>
                </button>
            </div>
        </header>

        <!-- MAIN SCROLL CONTAINER -->
        <main class="flex-1 overflow-y-auto p-6 md:p-8 space-y-8">

            <!-- STATS GRID -->
            <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
                <!-- STAT 1 -->
                <div class="glass-card p-6 rounded-2xl relative overflow-hidden transition-all hover:scale-[1.01]">
                    <div class="absolute top-0 right-0 w-24 h-24 bg-indigo-500/5 rounded-full blur-xl"></div>
                    <div class="flex items-center justify-between mb-4">
                        <span class="text-xs font-semibold text-slate-400 uppercase tracking-wider">Total API Calls</span>
                        <div class="p-2 bg-indigo-500/10 text-indigo-400 rounded-xl border border-indigo-500/20">
                            <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 7h6m0 10v-3m-3 3h.01M9 17h.01M9 14h.01M12 14h.01M15 11h.01M12 11h.01M9 11h.01M7 21h10a2 2 0 002-2V5a2 2 0 00-2-2H7a2 2 0 00-2 2v14a2 2 0 002 2z"></path>
                            </svg>
                        </div>
                    </div>
                    <div id="stat-total-requests" class="text-3xl font-extrabold text-white">0</div>
                    <p class="text-[10px] text-slate-500 mt-2">All single and batch translations</p>
                </div>
                
                <!-- STAT 2 -->
                <div class="glass-card p-6 rounded-2xl relative overflow-hidden transition-all hover:scale-[1.01]">
                    <div class="absolute top-0 right-0 w-24 h-24 bg-emerald-500/5 rounded-full blur-xl"></div>
                    <div class="flex items-center justify-between mb-4">
                        <span class="text-xs font-semibold text-slate-400 uppercase tracking-wider">Cache Hit Rate</span>
                        <div class="p-2 bg-emerald-500/10 text-emerald-400 rounded-xl border border-emerald-500/20">
                            <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"></path>
                            </svg>
                        </div>
                    </div>
                    <div id="stat-hit-rate" class="text-3xl font-extrabold text-emerald-400">0%</div>
                    <p class="text-[10px] text-slate-500 mt-2">Served immediately from Mongo cache</p>
                </div>
                
                <!-- STAT 3 -->
                <div class="glass-card p-6 rounded-2xl relative overflow-hidden transition-all hover:scale-[1.01]">
                    <div class="absolute top-0 right-0 w-24 h-24 bg-amber-500/5 rounded-full blur-xl"></div>
                    <div class="flex items-center justify-between mb-4">
                        <span class="text-xs font-semibold text-slate-400 uppercase tracking-wider">Avg Latency</span>
                        <div class="p-2 bg-amber-500/10 text-amber-400 rounded-xl border border-amber-500/20">
                            <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"></path>
                            </svg>
                        </div>
                    </div>
                    <div id="stat-avg-latency" class="text-3xl font-extrabold text-amber-400">0 ms</div>
                    <p class="text-[10px] text-slate-500 mt-2">Inference and cache query time</p>
                </div>
                
                <!-- STAT 4 -->
                <div class="glass-card p-6 rounded-2xl relative overflow-hidden transition-all hover:scale-[1.01]">
                    <div class="absolute top-0 right-0 w-24 h-24 bg-purple-500/5 rounded-full blur-xl"></div>
                    <div class="flex items-center justify-between mb-4">
                        <span class="text-xs font-semibold text-slate-400 uppercase tracking-wider">Cached Pairs</span>
                        <div class="p-2 bg-purple-500/10 text-purple-400 rounded-xl border border-purple-500/20">
                            <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 7v10c0 2.21 3.582 4 8 4s8-1.79 8-4V7M4 7c0 2.21 3.582 4 8 4s8-1.79 8-4M4 7c0-2.21 3.582-4 8-4s8 1.79 8 4m0 5c0 2.21-3.582 4-8 4s-8-1.79-8-4"></path>
                            </svg>
                        </div>
                    </div>
                    <div id="stat-cached-pairs" class="text-3xl font-extrabold text-white">0</div>
                    <p class="text-[10px] text-slate-500 mt-2">Total pairs stored in cache collection</p>
                </div>
            </div>

            <!-- ANALYTICS CHARTS -->
            <div class="grid grid-cols-1 lg:grid-cols-3 gap-8">
                <!-- CHART 1: Cache Distribution -->
                <div class="glass-card p-6 rounded-2xl lg:col-span-1 flex flex-col">
                    <h3 class="text-sm font-bold text-white uppercase tracking-wider mb-6 flex items-center gap-2">
                        <span class="w-1.5 h-3 bg-indigo-500 rounded-full inline-block"></span>
                        Cache Performance
                    </h3>
                    <div class="flex-1 flex items-center justify-center p-2 relative" style="min-height: 250px;">
                        <canvas id="cacheChart"></canvas>
                    </div>
                </div>

                <!-- CHART 2: Language Targets -->
                <div class="glass-card p-6 rounded-2xl lg:col-span-2 flex flex-col">
                    <h3 class="text-sm font-bold text-white uppercase tracking-wider mb-6 flex items-center gap-2">
                        <span class="w-1.5 h-3 bg-purple-500 rounded-full inline-block"></span>
                        Target Language Breakdowns
                    </h3>
                    <div class="flex-1 flex items-center justify-center p-2" style="min-height: 250px;">
                        <canvas id="langChart"></canvas>
                    </div>
                </div>
            </div>

            <!-- DATA LOGGER TABLE -->
            <div class="glass-card rounded-2xl overflow-hidden flex flex-col border border-white/5">
                <div class="p-6 border-b border-white/5 flex flex-col md:flex-row md:items-center md:justify-between gap-4">
                    <div>
                        <h3 class="text-sm font-bold text-white uppercase tracking-wider flex items-center gap-2">
                            <span class="w-1.5 h-3 bg-amber-500 rounded-full inline-block"></span>
                            Live Requests log
                        </h3>
                        <p class="text-xs text-slate-400 mt-1">Real-time incoming text inputs and translated text outputs</p>
                    </div>
                    <!-- SEARCH INPUT -->
                    <div class="relative w-full md:w-72">
                        <input type="text" id="search-logs" onkeyup="filterLogsTable()"
                               class="w-full bg-slate-900 border border-slate-800 text-white rounded-xl pl-9 pr-4 py-2 text-xs focus:outline-none input-glow transition-all placeholder:text-slate-500"
                               placeholder="Search text or languages...">
                        <div class="absolute left-3 top-2.5 text-slate-500">
                            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"></path>
                            </svg>
                        </div>
                    </div>
                </div>

                <div class="overflow-x-auto w-full">
                    <table class="w-full text-left border-collapse">
                        <thead>
                            <tr class="bg-slate-900/50 border-b border-white/5">
                                <th class="px-6 py-4 text-xs font-semibold uppercase tracking-wider text-slate-400">Timestamp</th>
                                <th class="px-6 py-4 text-xs font-semibold uppercase tracking-wider text-slate-400">Direction</th>
                                <th class="px-6 py-4 text-xs font-semibold uppercase tracking-wider text-slate-400 w-1/4">Original Input</th>
                                <th class="px-6 py-4 text-xs font-semibold uppercase tracking-wider text-slate-400 w-1/4">Translated Output</th>
                                <th class="px-6 py-4 text-xs font-semibold uppercase tracking-wider text-slate-400">Type</th>
                                <th class="px-6 py-4 text-xs font-semibold uppercase tracking-wider text-slate-400">Latency</th>
                            </tr>
                        </thead>
                        <tbody id="logs-table-body" class="divide-y divide-white/5">
                            <!-- Rows injected via JS -->
                        </tbody>
                    </table>
                </div>
            </div>

        </main>
    </div>

    <!-- LOG DETAIL MODAL (PREMIUM) -->
    <div id="modal-container" class="hidden fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-sm">
        <div class="glass-card w-full max-w-2xl p-6 rounded-2xl shadow-2xl relative">
            <button onclick="closeModal()" class="absolute top-4 right-4 p-1.5 hover:bg-slate-800 rounded-lg text-slate-400 hover:text-white transition-all">
                <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
                </svg>
            </button>
            <h3 class="text-base font-bold text-white uppercase tracking-wider mb-6">Translation Query Detail</h3>
            
            <div class="space-y-4">
                <div class="grid grid-cols-2 gap-4">
                    <div>
                        <span class="block text-[10px] uppercase tracking-wider text-slate-500 font-semibold mb-1">Direction</span>
                        <div id="modal-direction" class="text-sm font-medium text-white">eng_Latn ➡️ mar_Deva</div>
                    </div>
                    <div>
                        <span class="block text-[10px] uppercase tracking-wider text-slate-500 font-semibold mb-1">Performance Status</span>
                        <span id="modal-status" class="inline-block px-2.5 py-0.5 text-xs font-semibold rounded-lg">Cache Hit</span>
                    </div>
                </div>
                <div>
                    <span class="block text-[10px] uppercase tracking-wider text-slate-500 font-semibold mb-1">Original Content Input</span>
                    <div id="modal-original" class="bg-slate-900 border border-slate-800 p-4 rounded-xl text-sm text-slate-200 overflow-y-auto max-h-48 whitespace-pre-wrap select-text"></div>
                </div>
                <div>
                    <span class="block text-[10px] uppercase tracking-wider text-slate-500 font-semibold mb-1">Translated Content Output</span>
                    <div id="modal-translated" class="bg-slate-900 border border-slate-800 p-4 rounded-xl text-sm text-indigo-200 overflow-y-auto max-h-48 whitespace-pre-wrap select-text"></div>
                </div>
                <div class="grid grid-cols-2 gap-4 pt-2">
                    <div>
                        <span class="text-xs text-slate-500">Latency: <strong id="modal-latency" class="text-slate-300">0.0 ms</strong></span>
                    </div>
                    <div>
                        <span class="text-xs text-slate-500">Timestamp: <strong id="modal-timestamp" class="text-slate-300">-</strong></span>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <!-- CLIENT LOGIC -->
    <script>
        const AUTH_TOKEN_KEY = "indictrans_admin_token";
        let cacheChart = null;
        let langChart = null;
        let allLogs = []; // Global copy of logs for filtering

        // Check auth status on load
        window.addEventListener('DOMContentLoaded', () => {
            const token = localStorage.getItem(AUTH_TOKEN_KEY);
            if (token === "chaitanya-secure-admin-token-1536") {
                showDashboard();
            } else {
                showLogin();
            }
        });

        // Toggle Container Visibility
        function showLogin() {
            document.getElementById('login-container').classList.remove('hidden');
            document.getElementById('dashboard-container').classList.add('hidden');
        }

        function showDashboard() {
            document.getElementById('login-container').classList.add('hidden');
            document.getElementById('dashboard-container').classList.remove('hidden');
            fetchAnalytics();
            // Start Auto-polling every 10 seconds
            setInterval(fetchAnalytics, 10000);
        }

        // Login Handler
        document.getElementById('login-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            const email = document.getElementById('email').value;
            const password = document.getElementById('password').value;
            const errorDiv = document.getElementById('login-error');

            try {
                const response = await fetch('/api/v1/analytics/login', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ email, password })
                });

                if (response.ok) {
                    const data = await response.json();
                    localStorage.setItem(AUTH_TOKEN_KEY, data.token);
                    errorDiv.classList.add('hidden');
                    showDashboard();
                } else {
                    errorDiv.classList.remove('hidden');
                }
            } catch (err) {
                console.error("Login request error", err);
                errorDiv.classList.remove('hidden');
            }
        });

        // Logout
        function logout() {
            localStorage.removeItem(AUTH_TOKEN_KEY);
            showLogin();
        }

        // Fetch Stats & Logs from endpoints
        async function fetchAnalytics() {
            const token = localStorage.getItem(AUTH_TOKEN_KEY);
            if (!token) return logout();

            try {
                // Fetch Stats
                const statsResponse = await fetch('/api/v1/analytics/stats', {
                    headers: { 'x-admin-token': token }
                });
                
                if (statsResponse.status === 401) return logout();
                
                if (statsResponse.ok) {
                    const stats = await statsResponse.json();
                    updateStatsUI(stats);
                    updateCharts(stats);
                }

                // Fetch Logs
                const logsResponse = await fetch('/api/v1/analytics/logs', {
                    headers: { 'x-admin-token': token }
                });
                
                if (logsResponse.ok) {
                    allLogs = await logsResponse.json();
                    renderLogsTable(allLogs);
                }

            } catch (err) {
                console.error("Error updating dashboard data", err);
            }
        }

        // Update Stat cards UI values
        function updateStatsUI(stats) {
            document.getElementById('stat-total-requests').innerText = stats.total_requests.toLocaleString();
            document.getElementById('stat-hit-rate').innerText = `${stats.cache_hit_rate}%`;
            document.getElementById('stat-avg-latency').innerText = `${stats.average_latency_ms} ms`;
            document.getElementById('stat-cached-pairs').innerText = stats.total_cached_pairs.toLocaleString();
            
            // Adjust hit rate colors dynamically
            const hitRateDiv = document.getElementById('stat-hit-rate');
            if (stats.cache_hit_rate >= 80) {
                hitRateDiv.className = "text-3xl font-extrabold text-emerald-400";
            } else if (stats.cache_hit_rate >= 50) {
                hitRateDiv.className = "text-3xl font-extrabold text-indigo-400";
            } else {
                hitRateDiv.className = "text-3xl font-extrabold text-amber-400";
            }
        }

        // Initialize and Update Charts
        function updateCharts(stats) {
            // 1. Cache Performance Doughnut Chart
            const cacheCtx = document.getElementById('cacheChart').getContext('2d');
            const cacheData = [stats.cache_hits, stats.cache_misses];
            
            if (cacheChart) {
                cacheChart.data.datasets[0].data = cacheData;
                cacheChart.update();
            } else {
                cacheChart = new Chart(cacheCtx, {
                    type: 'doughnut',
                    data: {
                        labels: ['Cache Hits', 'Cache Misses'],
                        datasets: [{
                            data: cacheData,
                            backgroundColor: ['rgba(16, 185, 129, 0.75)', 'rgba(99, 102, 241, 0.75)'],
                            borderColor: ['#10b981', '#6366f1'],
                            borderWidth: 1
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: {
                                position: 'bottom',
                                labels: { color: '#94a3b8', font: { family: 'Plus Jakarta Sans', size: 11 } }
                            }
                        }
                    }
                });
            }

            // 2. Language Bar Chart
            const langCtx = document.getElementById('langChart').getContext('2d');
            const langLabels = Object.keys(stats.language_distribution).map(lang => lang.split('_')[0].toUpperCase());
            const langData = Object.values(stats.language_distribution);
            
            if (langChart) {
                langChart.data.labels = langLabels;
                langChart.data.datasets[0].data = langData;
                langChart.update();
            } else {
                langChart = new Chart(langCtx, {
                    type: 'bar',
                    data: {
                        labels: langLabels,
                        datasets: [{
                            label: 'Queries',
                            data: langData,
                            backgroundColor: 'rgba(168, 85, 247, 0.55)',
                            borderColor: '#a855f7',
                            borderWidth: 1,
                            borderRadius: 6
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        scales: {
                            y: {
                                grid: { color: 'rgba(255, 255, 255, 0.05)' },
                                ticks: { color: '#64748b', font: { family: 'Plus Jakarta Sans' } }
                            },
                            x: {
                                grid: { display: false },
                                ticks: { color: '#94a3b8', font: { family: 'Plus Jakarta Sans', size: 10 } }
                            }
                        },
                        plugins: {
                            legend: { display: false }
                        }
                    }
                });
            }
        }

        // Render Logs table rows
        function renderLogsTable(logs) {
            const tableBody = document.getElementById('logs-table-body');
            tableBody.innerHTML = '';

            if (logs.length === 0) {
                tableBody.innerHTML = `
                    <tr>
                        <td colspan="6" class="px-6 py-8 text-center text-xs text-slate-500">
                            No translation requests logged yet. Invoke /translate to see data.
                        </td>
                    </tr>
                `;
                return;
            }

            logs.forEach((log, index) => {
                const tr = document.createElement('tr');
                tr.className = "hover:bg-white/[0.02] transition-colors cursor-pointer";
                tr.onclick = () => openModal(log);

                // Format timestamp
                const dateStr = log.timestamp ? new Date(log.timestamp).toLocaleTimeString() : '-';

                // Language direction visual
                const src = log.source_lang.split('_')[0].toUpperCase();
                const tgt = log.target_lang.split('_')[0].toUpperCase();
                const directionBadge = `<span class="px-2 py-1 bg-slate-900 border border-slate-800 text-[10px] font-bold rounded-lg text-slate-300">${src} ➡️ ${tgt}</span>`;

                // Cache Badge
                const cacheBadge = log.cached 
                    ? `<span class="inline-flex items-center px-2 py-0.5 rounded-md text-[10px] font-bold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">HIT</span>`
                    : `<span class="inline-flex items-center px-2 py-0.5 rounded-md text-[10px] font-bold bg-indigo-500/10 text-indigo-400 border border-indigo-500/20">MISS</span>`;

                // Latency Badge Color
                let latencyClass = "text-emerald-400 font-bold";
                if (log.latency_ms > 500) {
                    latencyClass = "text-rose-400 font-bold";
                } else if (log.latency_ms > 50) {
                    latencyClass = "text-amber-400 font-bold";
                }

                // Truncate strings helper
                const truncate = (str, n=45) => (str.length > n) ? str.substr(0, n-1) + '...' : str;

                tr.innerHTML = `
                    <td class="px-6 py-4 text-xs text-slate-500 font-medium whitespace-nowrap">${dateStr}</td>
                    <td class="px-6 py-4 text-xs font-semibold whitespace-nowrap">${directionBadge}</td>
                    <td class="px-6 py-4 text-xs text-slate-300">${escapeHtml(truncate(log.original_text))}</td>
                    <td class="px-6 py-4 text-xs text-indigo-300 font-medium">${escapeHtml(truncate(log.translated_text))}</td>
                    <td class="px-6 py-4 text-xs whitespace-nowrap">${cacheBadge}</td>
                    <td class="px-6 py-4 text-xs ${latencyClass} whitespace-nowrap">${log.latency_ms} ms</td>
                `;
                tableBody.appendChild(tr);
            });
        }

        // Real-time table search filter
        function filterLogsTable() {
            const query = document.getElementById('search-logs').value.toLowerCase();
            const filtered = allLogs.filter(log => {
                return log.original_text.toLowerCase().includes(query) ||
                       log.translated_text.toLowerCase().includes(query) ||
                       log.source_lang.toLowerCase().includes(query) ||
                       log.target_lang.toLowerCase().includes(query);
            });
            renderLogsTable(filtered);
        }

        // Modal triggers
        function openModal(log) {
            document.getElementById('modal-direction').innerHTML = `<span class="text-indigo-400 font-bold">${log.source_lang}</span> ➡️ <span class="text-purple-400 font-bold">${log.target_lang}</span>`;
            
            const statusDiv = document.getElementById('modal-status');
            if (log.cached) {
                statusDiv.innerText = "Cache HIT";
                statusDiv.className = "inline-block px-2.5 py-0.5 text-xs font-semibold rounded-lg bg-emerald-500/10 text-emerald-400 border border-emerald-500/20";
            } else {
                statusDiv.innerText = "Cache MISS";
                statusDiv.className = "inline-block px-2.5 py-0.5 text-xs font-semibold rounded-lg bg-indigo-500/10 text-indigo-400 border border-indigo-500/20";
            }

            document.getElementById('modal-original').innerText = log.original_text;
            document.getElementById('modal-translated').innerText = log.translated_text;
            document.getElementById('modal-latency').innerText = `${log.latency_ms} ms`;
            document.getElementById('modal-timestamp').innerText = new Date(log.timestamp).toLocaleString();

            document.getElementById('modal-container').classList.remove('hidden');
        }

        function closeModal() {
            document.getElementById('modal-container').classList.add('hidden');
        }

        // Escape string helper to prevent XSS injection
        function escapeHtml(unsafe) {
            return unsafe
                 .replace(/&/g, "&amp;")
                 .replace(/</g, "&lt;")
                 .replace(/>/g, "&gt;")
                 .replace(/"/g, "&quot;")
                 .replace(/'/g, "&#039;");
        }
    </script>
</body>
</html>
"""
