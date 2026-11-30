/**
 * DisasterGuard AI — Frontend Chat Application
 * WebSocket chat, adaptive themes, live disaster feed, suggestions
 */

// ── State ────────────────────────────────────
let ws = null;
let sessionId = crypto.randomUUID ? crypto.randomUUID() : Date.now().toString(36);
let currentDisasterType = 'general';
let reconnectAttempts = 0;
const MAX_RECONNECT = 5;

// ── DOM Elements ─────────────────────────────
const chatMessages = document.getElementById('chat-messages');
const chatForm = document.getElementById('chat-form');
const messageInput = document.getElementById('message-input');
const sendBtn = document.getElementById('send-btn');
const typingIndicator = document.getElementById('typing-indicator');
const suggestionsContainer = document.getElementById('suggestions');
const disasterTypeSelect = document.getElementById('disaster-type');
const disasterBadge = document.getElementById('disaster-badge');
const connectionStatus = document.getElementById('connection-status');
const feedList = document.getElementById('feed-list');
const refreshFeedBtn = document.getElementById('refresh-feed');
const alertBanner = document.getElementById('alert-banner');
const alertText = document.getElementById('alert-text');
const alertClose = document.getElementById('alert-close');
const mobileMenuBtn = document.getElementById('mobile-menu');
const sidebar = document.getElementById('sidebar');

// Disaster icons
const DISASTER_ICONS = {
    general: '🌍',
    flood: '🌊',
    earthquake: '🏚️',
    cyclone: '🌀',
    fire: '🔥',
};

// ── WebSocket Connection ─────────────────────
function connectWebSocket() {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.host}/ws/chat`;

    ws = new WebSocket(wsUrl);

    ws.onopen = () => {
        console.log('[WS] Connected');
        reconnectAttempts = 0;
        updateConnectionStatus(true);
    };

    ws.onmessage = (event) => {
        hideTyping();
        try {
            const data = JSON.parse(event.data);
            addMessage('bot', data.response, data);
            if (data.suggestions && data.suggestions.length > 0) {
                showSuggestions(data.suggestions);
            }
            if (data.disaster_type && data.disaster_type !== currentDisasterType) {
                setDisasterType(data.disaster_type);
            }
        } catch (e) {
            addMessage('bot', event.data);
        }
    };

    ws.onclose = () => {
        console.log('[WS] Disconnected');
        updateConnectionStatus(false);
        if (reconnectAttempts < MAX_RECONNECT) {
            const delay = Math.min(1000 * Math.pow(2, reconnectAttempts), 10000);
            reconnectAttempts++;
            console.log(`[WS] Reconnecting in ${delay}ms (attempt ${reconnectAttempts})`);
            setTimeout(connectWebSocket, delay);
        }
    };

    ws.onerror = (error) => {
        console.error('[WS] Error:', error);
        // Fallback: if WebSocket fails on first try, use REST
        if (reconnectAttempts === 0) {
            console.log('[WS] Falling back to REST API');
        }
    };
}

function updateConnectionStatus(connected) {
    const statusDot = connectionStatus.querySelector('.status-dot');
    if (connected) {
        statusDot.classList.add('connected');
        connectionStatus.innerHTML = '<span class="status-dot connected"></span> Online';
    } else {
        statusDot.classList.remove('connected');
        connectionStatus.innerHTML = '<span class="status-dot"></span> Reconnecting...';
    }
}

// ── Send Message ─────────────────────────────
function sendMessage(text) {
    if (!text.trim()) return;

    // Add user message to chat
    addMessage('user', text);
    clearSuggestions();
    showTyping();

    const payload = JSON.stringify({
        message: text,
        disaster_type: currentDisasterType !== 'general' ? currentDisasterType : null,
        session_id: sessionId,
    });

    if (ws && ws.readyState === WebSocket.OPEN) {
        ws.send(payload);
    } else {
        // REST fallback
        fetch('/api/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: payload,
        })
            .then(res => res.json())
            .then(data => {
                hideTyping();
                addMessage('bot', data.response, data);
                if (data.suggestions && data.suggestions.length > 0) {
                    showSuggestions(data.suggestions);
                }
            })
            .catch(err => {
                hideTyping();
                addMessage('bot', '⚠️ Unable to connect to the server. Please check your connection and try again.');
                console.error('Chat error:', err);
            });
    }
}

// ── Message Rendering ────────────────────────
function addMessage(role, text, data = {}) {
    const msg = document.createElement('div');
    msg.className = `message ${role}`;

    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.textContent = role === 'bot' ? '🛡️' : '👤';

    const bubble = document.createElement('div');
    bubble.className = 'message-bubble';
    bubble.innerHTML = renderMarkdown(text);

    const time = document.createElement('div');
    time.className = 'message-time';
    time.textContent = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });

    const wrapper = document.createElement('div');
    wrapper.appendChild(bubble);
    wrapper.appendChild(time);

    msg.appendChild(avatar);
    msg.appendChild(wrapper);

    chatMessages.appendChild(msg);
    scrollToBottom();
}

function renderMarkdown(text) {
    if (!text) return '';

    let html = text;

    // Headers: ## and ###
    html = html.replace(/^### (.+)$/gm, '<h3>$1</h3>');
    html = html.replace(/^## (.+)$/gm, '<h2>$1</h2>');

    // Bold: **text**
    html = html.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');

    // Italic: *text*
    html = html.replace(/\*(.+?)\*/g, '<em>$1</em>');

    // Tables
    html = renderTables(html);

    // Blockquotes: > text
    html = html.replace(/^> (.+)$/gm, '<blockquote>$1</blockquote>');

    // List items: • or - or numbered
    html = html.replace(/^[•\-] (.+)$/gm, '<li>$1</li>');
    html = html.replace(/^(\d+)\. (.+)$/gm, '<li><strong>$1.</strong> $2</li>');

    // Wrap consecutive <li> in <ul>
    html = html.replace(/((?:<li>.*<\/li>\n?)+)/g, '<ul>$1</ul>');

    // Line breaks
    html = html.replace(/\n\n/g, '</p><p>');
    html = html.replace(/\n/g, '<br>');

    // Wrap in paragraph
    if (!html.startsWith('<')) {
        html = `<p>${html}</p>`;
    }

    return html;
}

function renderTables(text) {
    const lines = text.split('\n');
    let result = [];
    let inTable = false;
    let tableRows = [];

    for (let i = 0; i < lines.length; i++) {
        const line = lines[i].trim();
        if (line.startsWith('|') && line.endsWith('|')) {
            // Check if separator row
            if (line.replace(/[\|\-\s]/g, '') === '') {
                continue; // Skip separator
            }
            const cells = line.split('|').filter(c => c.trim() !== '');
            tableRows.push(cells.map(c => c.trim()));
            inTable = true;
        } else {
            if (inTable && tableRows.length > 0) {
                result.push(buildTableHTML(tableRows));
                tableRows = [];
                inTable = false;
            }
            result.push(line);
        }
    }

    if (tableRows.length > 0) {
        result.push(buildTableHTML(tableRows));
    }

    return result.join('\n');
}

function buildTableHTML(rows) {
    if (rows.length === 0) return '';
    let html = '<table>';
    // First row as header
    html += '<thead><tr>';
    rows[0].forEach(cell => {
        html += `<th>${cell}</th>`;
    });
    html += '</tr></thead><tbody>';
    for (let i = 1; i < rows.length; i++) {
        html += '<tr>';
        rows[i].forEach(cell => {
            html += `<td>${cell}</td>`;
        });
        html += '</tr>';
    }
    html += '</tbody></table>';
    return html;
}

function scrollToBottom() {
    requestAnimationFrame(() => {
        chatMessages.scrollTop = chatMessages.scrollHeight;
    });
}

// ── Typing Indicator ─────────────────────────
function showTyping() {
    typingIndicator.classList.remove('hidden');
    scrollToBottom();
}

function hideTyping() {
    typingIndicator.classList.add('hidden');
}

// ── Suggestions ──────────────────────────────
function showSuggestions(items) {
    clearSuggestions();
    items.forEach(text => {
        const chip = document.createElement('button');
        chip.className = 'suggestion-chip';
        chip.textContent = text;
        chip.addEventListener('click', () => {
            messageInput.value = text;
            sendMessage(text);
            messageInput.value = '';
        });
        suggestionsContainer.appendChild(chip);
    });
}

function clearSuggestions() {
    suggestionsContainer.innerHTML = '';
}

// ── Disaster Type / Theme ────────────────────
function setDisasterType(type) {
    currentDisasterType = type;
    document.body.setAttribute('data-disaster', type);
    disasterTypeSelect.value = type;
    const icon = DISASTER_ICONS[type] || '🌍';
    const label = type.charAt(0).toUpperCase() + type.slice(1);
    disasterBadge.textContent = `${icon} ${label}`;
}

// ── Live Feed ────────────────────────────────
async function loadFeed() {
    feedList.innerHTML = '<div class="feed-loading"><div class="spinner"></div><span>Loading live data...</span></div>';

    try {
        const res = await fetch('/api/disasters');
        const data = await res.json();

        feedList.innerHTML = '';

        if (!data.alerts || data.alerts.length === 0) {
            feedList.innerHTML = '<div class="feed-loading"><span>No active alerts</span></div>';
            return;
        }

        // Check for critical alerts to show in banner
        const critical = data.alerts.find(a => a.severity === 'critical' || a.severity === 'high');
        if (critical) {
            showAlertBanner(critical.title);
        }

        data.alerts.slice(0, 10).forEach((alert, index) => {
            const item = document.createElement('div');
            item.className = 'feed-item';
            item.style.animationDelay = `${index * 0.05}s`;

            const timeStr = alert.timestamp
                ? new Date(alert.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
                : '';

            item.innerHTML = `
                <div class="feed-item-header">
                    <span class="severity-dot ${alert.severity}"></span>
                    <span class="feed-item-title">${escapeHTML(alert.title)}</span>
                </div>
                <div class="feed-item-meta">
                    <span>${alert.source || ''}</span>
                    <span>${timeStr}</span>
                </div>
            `;

            item.addEventListener('click', () => {
                sendMessage(`Tell me about: ${alert.title}`);
            });

            feedList.appendChild(item);
        });
    } catch (error) {
        console.error('Feed error:', error);
        feedList.innerHTML = '<div class="feed-loading"><span>⚠️ Unable to load feed</span></div>';
    }
}

// ── Alert Banner ─────────────────────────────
function showAlertBanner(text) {
    alertText.textContent = text;
    alertBanner.classList.remove('hidden');
}

// ── Helpers ──────────────────────────────────
function escapeHTML(str) {
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
}

// ── Sidebar Mobile Toggle ────────────────────
let overlay = document.createElement('div');
overlay.className = 'sidebar-overlay';
document.body.appendChild(overlay);

const sidebarToggleBtn = document.getElementById('sidebar-toggle');

function toggleSidebar() {
    const isOpen = sidebar.classList.toggle('open');
    overlay.classList.toggle('active', isOpen);
    document.body.style.overflow = (isOpen && window.innerWidth <= 1024) ? 'hidden' : '';
}

function closeSidebar() {
    if (sidebar.classList.contains('open')) {
        sidebar.classList.remove('open');
        overlay.classList.remove('active');
        document.body.style.overflow = '';
    }
}

// ── Event Listeners ──────────────────────────

// Chat form submit
chatForm.addEventListener('submit', (e) => {
    e.preventDefault();
    const text = messageInput.value.trim();
    if (text) {
        sendMessage(text);
        messageInput.value = '';
    }
});

// Enter to send
messageInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        chatForm.dispatchEvent(new Event('submit'));
    }
});

// Disaster type change
disasterTypeSelect.addEventListener('change', (e) => {
    setDisasterType(e.target.value);
    if (e.target.value !== 'general') {
        sendMessage(`Tell me about ${e.target.value} safety`);
    }
});

// Quick action buttons (auto-close sidebar on mobile/tablet)
document.querySelectorAll('.quick-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        if (window.innerWidth <= 1024) {
            closeSidebar();
        }
        const query = btn.dataset.query;
        const disaster = currentDisasterType !== 'general' ? ` for ${currentDisasterType}` : '';
        sendMessage(query + disaster);
    });
});

// Refresh feed
refreshFeedBtn.addEventListener('click', () => {
    refreshFeedBtn.style.transform = 'rotate(360deg)';
    setTimeout(() => { refreshFeedBtn.style.transform = ''; }, 500);
    loadFeed();
});

// Alert banner close
alertClose.addEventListener('click', () => {
    alertBanner.classList.add('hidden');
});

// Mobile menu & sidebar close controls
mobileMenuBtn.addEventListener('click', toggleSidebar);
overlay.addEventListener('click', closeSidebar);
if (sidebarToggleBtn) {
    sidebarToggleBtn.addEventListener('click', closeSidebar);
}

// Close sidebar on Escape key
document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
        closeSidebar();
    }
});

// Keep chat scrolled on window resize / mobile keyboard pop-up
window.addEventListener('resize', () => {
    if (window.innerWidth > 1024) {
        closeSidebar();
    }
    chatMessages.scrollTop = chatMessages.scrollHeight;
});

// ── Initialize ───────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
    connectWebSocket();
    loadFeed();

    // Auto-refresh feed every 5 minutes
    setInterval(loadFeed, 5 * 60 * 1000);

    // Focus input
    messageInput.focus();
});
