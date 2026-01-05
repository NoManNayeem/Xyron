// API Configuration
const API_BASE_URL = window.location.origin; // Use same origin as the frontend

// Tab Management
document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        const tabName = btn.dataset.tab;
        
        // Update active tab button
        document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        
        // Update active tab content
        document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
        document.getElementById(`${tabName}-tab`).classList.add('active');
        
        // Load data when switching tabs
        if (tabName === 'data') {
            refreshDataList();
        } else if (tabName === 'status') {
            refreshStatus();
            checkHealth();
        }
    });
});

// Chat functionality
const chatInput = document.getElementById('chatInput');
chatInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        sendChat();
    }
});

async function sendChat() {
    const query = chatInput.value.trim();
    if (!query) return;
    
    const searchType = document.getElementById('searchType').value;
    const messagesDiv = document.getElementById('chatMessages');
    
    // Add user message
    addMessage('user', query);
    chatInput.value = '';
    
    // Show loading
    const loadingMsg = addMessage('assistant', 'Thinking...');
    
    try {
        const response = await fetch(`${API_BASE_URL}/chat/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                query: query,
                search_type: searchType,
                dataset_name: null
            })
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        
        // Remove loading message
        loadingMsg.remove();
        
        // Add assistant response
        addMessage('assistant', data.answer);
        
    } catch (error) {
        loadingMsg.remove();
        addMessage('assistant', `Error: ${error.message}`);
        showToast('Failed to send message', 'error');
    }
}

function addMessage(role, content) {
    const messagesDiv = document.getElementById('chatMessages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${role}`;
    
    // Format content: preserve newlines and format nicely
    let formattedContent = escapeHtml(content);
    
    // Replace \n with <br> for proper line breaks
    formattedContent = formattedContent.replace(/\n/g, '<br>');
    
    // Replace numbered list patterns for better formatting
    formattedContent = formattedContent.replace(/(\d+\.\s)/g, '<strong>$1</strong>');
    
    messageDiv.innerHTML = `<p>${formattedContent}</p>`;
    messagesDiv.appendChild(messageDiv);
    messagesDiv.scrollTop = messagesDiv.scrollHeight;
    return messageDiv;
}

// Data Management
async function uploadFiles() {
    const fileInput = document.getElementById('fileInput');
    const files = fileInput.files;
    
    if (files.length === 0) {
        showToast('Please select files to upload', 'warning');
        return;
    }
    
    const formData = new FormData();
    for (let file of files) {
        formData.append('files', file);
    }
    
    try {
        showToast('Uploading files...', 'info');
        const response = await fetch(`${API_BASE_URL}/data/files`, {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (data.success) {
            showToast(data.message, 'success');
            fileInput.value = '';
            refreshDataList();
        } else {
            showToast(data.message, 'error');
        }
    } catch (error) {
        showToast(`Upload failed: ${error.message}`, 'error');
    }
}

async function addText() {
    const textInput = document.getElementById('textInput');
    const text = textInput.value.trim();
    
    if (!text) {
        showToast('Please enter some text', 'warning');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/data/text`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                text: text,
                dataset_name: null
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            showToast(data.message, 'success');
            textInput.value = '';
            refreshDataList();
        } else {
            showToast(data.message, 'error');
        }
    } catch (error) {
        showToast(`Failed to add text: ${error.message}`, 'error');
    }
}

async function addUrl() {
    const urlInput = document.getElementById('urlInput');
    const url = urlInput.value.trim();
    
    if (!url) {
        showToast('Please enter a URL', 'warning');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/data/url`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                url: url,
                dataset_name: null
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            showToast(data.message, 'success');
            urlInput.value = '';
            refreshDataList();
        } else {
            showToast(data.message, 'error');
        }
    } catch (error) {
        showToast(`Failed to add URL: ${error.message}`, 'error');
    }
}

async function addUrls() {
    const urlsInput = document.getElementById('urlsInput');
    const urlsText = urlsInput.value.trim();
    
    if (!urlsText) {
        showToast('Please enter URLs', 'warning');
        return;
    }
    
    const urls = urlsText.split('\n').map(u => u.trim()).filter(u => u);
    
    try {
        const response = await fetch(`${API_BASE_URL}/data/urls`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                urls: urls,
                dataset_name: null
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            showToast(data.message, 'success');
            urlsInput.value = '';
            refreshDataList();
        } else {
            showToast(data.message, 'error');
        }
    } catch (error) {
        showToast(`Failed to add URLs: ${error.message}`, 'error');
    }
}

async function buildGraph() {
    try {
        showToast('Building knowledge graph...', 'info');
        const response = await fetch(`${API_BASE_URL}/data/build`, {
            method: 'POST'
        });
        
        const data = await response.json();
        showToast(data.message, data.success ? 'success' : 'error');
    } catch (error) {
        showToast(`Failed to build graph: ${error.message}`, 'error');
    }
}

async function rebuildGraph() {
    if (!confirm('This will rebuild the entire knowledge graph from the registry. Continue?')) {
        return;
    }
    
    try {
        showToast('Rebuilding knowledge graph...', 'info');
        const response = await fetch(`${API_BASE_URL}/data/rebuild`, {
            method: 'POST'
        });
        
        const data = await response.json();
        showToast(data.message, data.success ? 'success' : 'error');
    } catch (error) {
        showToast(`Failed to rebuild: ${error.message}`, 'error');
    }
}

async function refreshDataList() {
    const dataListDiv = document.getElementById('dataList');
    dataListDiv.innerHTML = '<p class="loading">Loading...</p>';
    
    try {
        const response = await fetch(`${API_BASE_URL}/data/list`);
        const data = await response.json();
        
        if (data.files.length === 0 && data.urls.length === 0) {
            dataListDiv.innerHTML = '<p class="loading">No data registered yet.</p>';
            return;
        }
        
        let html = '';
        
        if (data.files.length > 0) {
            html += '<h3 style="margin-bottom: 10px; color: #667eea;">Files (' + data.total_files + ')</h3>';
            data.files.forEach(item => {
                html += `
                    <div class="data-item">
                        <h4>${escapeHtml(item.name)}</h4>
                        <p><strong>Type:</strong> ${escapeHtml(item.type)}</p>
                        <p><strong>Path:</strong> ${escapeHtml(item.path)}</p>
                        <p><strong>Added:</strong> ${new Date(item.added_at).toLocaleString()}</p>
                        <p><strong>Dataset:</strong> ${escapeHtml(item.dataset)}</p>
                    </div>
                `;
            });
        }
        
        if (data.urls.length > 0) {
            html += '<h3 style="margin-top: 20px; margin-bottom: 10px; color: #667eea;">URLs (' + data.total_urls + ')</h3>';
            data.urls.forEach(item => {
                html += `
                    <div class="data-item">
                        <h4>${escapeHtml(item.name)}</h4>
                        <p><strong>Type:</strong> ${escapeHtml(item.type)}</p>
                        <p><strong>Added:</strong> ${new Date(item.added_at).toLocaleString()}</p>
                        <p><strong>Dataset:</strong> ${escapeHtml(item.dataset)}</p>
                    </div>
                `;
            });
        }
        
        dataListDiv.innerHTML = html;
    } catch (error) {
        dataListDiv.innerHTML = `<p class="loading" style="color: red;">Error loading data: ${error.message}</p>`;
    }
}

// Status
async function refreshStatus() {
    const statusDiv = document.getElementById('statusInfo');
    statusDiv.innerHTML = '<p class="loading">Loading...</p>';
    
    try {
        const response = await fetch(`${API_BASE_URL}/status`);
        const data = await response.json();
        
        let html = `
            <div class="status-item">
                <span class="status-label">Status</span>
                <span class="status-value">${escapeHtml(data.status)}</span>
            </div>
            <div class="status-item">
                <span class="status-label">Files Count</span>
                <span class="status-value">${data.files_count}</span>
            </div>
            <div class="status-item">
                <span class="status-label">URLs Count</span>
                <span class="status-value">${data.urls_count}</span>
            </div>
            <div class="status-item">
                <span class="status-label">Dataset</span>
                <span class="status-value">${escapeHtml(data.dataset)}</span>
            </div>
            <div class="status-item">
                <span class="status-label">Relational DB</span>
                <span class="status-value">${escapeHtml(data.databases.relational)}</span>
            </div>
            <div class="status-item">
                <span class="status-label">Vector DB</span>
                <span class="status-value">${escapeHtml(data.databases.vector)}</span>
            </div>
            <div class="status-item">
                <span class="status-label">Graph DB</span>
                <span class="status-value">${escapeHtml(data.databases.graph)}</span>
            </div>
        `;
        
        statusDiv.innerHTML = html;
    } catch (error) {
        statusDiv.innerHTML = `<p class="loading" style="color: red;">Error loading status: ${error.message}</p>`;
    }
}

async function checkHealth() {
    const healthDiv = document.getElementById('healthInfo');
    healthDiv.innerHTML = '<p class="loading">Loading...</p>';
    
    try {
        const response = await fetch(`${API_BASE_URL}/health/`);
        const data = await response.json();
        
        let html = `
            <div class="status-item">
                <span class="status-label">Status</span>
                <span class="status-value" style="color: #10b981;">${escapeHtml(data.status)}</span>
            </div>
            <div class="status-item">
                <span class="status-label">Version</span>
                <span class="status-value">${escapeHtml(data.version)}</span>
            </div>
            <div class="status-item">
                <span class="status-label">Timestamp</span>
                <span class="status-value">${new Date(data.timestamp).toLocaleString()}</span>
            </div>
        `;
        
        healthDiv.innerHTML = html;
    } catch (error) {
        healthDiv.innerHTML = `<p class="loading" style="color: red;">Error checking health: ${error.message}</p>`;
    }
}

// Toast Notification
function showToast(message, type = 'info') {
    const toast = document.getElementById('toast');
    toast.textContent = message;
    toast.className = `toast ${type} show`;
    
    setTimeout(() => {
        toast.classList.remove('show');
    }, 3000);
}

// Utility
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    refreshDataList();
    refreshStatus();
    checkHealth();
});
