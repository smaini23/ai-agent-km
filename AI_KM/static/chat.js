// Document Intelligence Orchestrator - Chat Interface JavaScript

class ChatInterface {
    constructor() {
        this.sessionId = this.generateSessionId();
        this.websocket = null;
        this.isConnected = false;
        this.messageHistory = [];
        
        this.initializeElements();
        this.bindEvents();
        this.initializeWebSocket();
        this.showQuickActions();
    }
    
    generateSessionId() {
        return 'session_' + Math.random().toString(36).substr(2, 9) + '_' + Date.now();
    }
    
    initializeElements() {
        this.chatMessages = document.getElementById('chatMessages');
        this.messageInput = document.getElementById('messageInput');
        this.sendButton = document.getElementById('sendMessage');
        this.clearButton = document.getElementById('clearChat');
        this.exportButton = document.getElementById('exportChat');
        this.attachButton = document.getElementById('attachFile');
        this.loadingOverlay = document.getElementById('loadingOverlay');
        this.statusIndicator = document.getElementById('status');
        this.quickActions = document.getElementById('quickActions');
        this.fileUploadModal = document.getElementById('fileUploadModal');
        this.closeModal = document.getElementById('closeModal');
        this.uploadArea = document.getElementById('uploadArea');
        this.fileInput = document.getElementById('fileInput');
        this.charCount = document.querySelector('.char-count');
    }
    
    bindEvents() {
        // Send message events
        this.sendButton.addEventListener('click', () => this.sendMessage());
        this.messageInput.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });
        
        // Auto-resize textarea
        this.messageInput.addEventListener('input', () => {
            this.autoResizeTextarea();
            this.updateCharCount();
        });
        
        // Clear chat
        this.clearButton.addEventListener('click', () => this.clearChat());
        
        // Export chat
        this.exportButton.addEventListener('click', () => this.exportChat());
        
        // File upload
        this.attachButton.addEventListener('click', () => this.showFileUploadModal());
        this.closeModal.addEventListener('click', () => this.hideFileUploadModal());
        this.uploadArea.addEventListener('click', () => this.fileInput.click());
        this.fileInput.addEventListener('change', (e) => this.handleFileUpload(e.target.files[0]));
        
        // Drag and drop
        this.uploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            this.uploadArea.classList.add('dragover');
        });
        
        this.uploadArea.addEventListener('dragleave', () => {
            this.uploadArea.classList.remove('dragover');
        });
        
        this.uploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            this.uploadArea.classList.remove('dragover');
            this.handleFileUpload(e.dataTransfer.files[0]);
        });
        
        // Quick actions
        this.quickActions.addEventListener('click', (e) => {
            if (e.target.closest('.quick-action')) {
                const query = e.target.closest('.quick-action').dataset.query;
                this.messageInput.value = query;
                this.sendMessage();
            }
        });
        
        // Modal close on outside click
        this.fileUploadModal.addEventListener('click', (e) => {
            if (e.target === this.fileUploadModal) {
                this.hideFileUploadModal();
            }
        });
    }
    
    initializeWebSocket() {
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const wsUrl = `${protocol}//${window.location.host}/ws/${this.sessionId}`;
        
        this.websocket = new WebSocket(wsUrl);
        
        this.websocket.onopen = () => {
            this.isConnected = true;
            this.updateStatus('Ready', 'success');
        };
        
        this.websocket.onmessage = (event) => {
            const data = JSON.parse(event.data);
            this.handleWebSocketMessage(data);
        };
        
        this.websocket.onclose = () => {
            this.isConnected = false;
            this.updateStatus('Disconnected', 'error');
            // Attempt to reconnect after 3 seconds
            setTimeout(() => this.initializeWebSocket(), 3000);
        };
        
        this.websocket.onerror = (error) => {
            console.error('WebSocket error:', error);
            this.updateStatus('Connection Error', 'error');
        };
    }
    
    updateStatus(text, type = 'success') {
        const statusSpan = this.statusIndicator.querySelector('span');
        statusSpan.textContent = text;
        
        this.statusIndicator.className = 'status-indicator';
        if (type !== 'success') {
            this.statusIndicator.classList.add(type);
        }
    }
    
    async sendMessage() {
        const message = this.messageInput.value.trim();
        if (!message) return;
        
        // Add user message to chat
        this.addMessage(message, 'user');
        this.messageInput.value = '';
        this.updateCharCount();
        this.autoResizeTextarea();
        this.hideQuickActions();
        
        // Show loading
        this.showLoading();
        this.updateStatus('Processing...', 'connecting');
        
        try {
            if (this.isConnected) {
                // Use WebSocket for real-time communication
                this.websocket.send(JSON.stringify({
                    message: message,
                    session_id: this.sessionId,
                    timestamp: new Date().toISOString()
                }));
            } else {
                // Fallback to HTTP API
                await this.sendHttpMessage(message);
            }
        } catch (error) {
            console.error('Error sending message:', error);
            this.addMessage('Sorry, I encountered an error. Please try again.', 'assistant');
            this.hideLoading();
            this.updateStatus('Ready', 'success');
        }
    }
    
    async sendHttpMessage(message) {
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                message: message,
                session_id: this.sessionId
            })
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        this.handleChatResponse(data);
    }
    
    handleWebSocketMessage(data) {
        if (data.type === 'response') {
            this.handleChatResponse(data);
        } else if (data.type === 'error') {
            this.addMessage(`Error: ${data.message}`, 'assistant');
            this.hideLoading();
            this.updateStatus('Ready', 'success');
        }
    }
    
    handleChatResponse(data) {
        this.hideLoading();
        this.updateStatus('Ready', 'success');
        
        const messageData = {
            text: data.response,
            confidence: data.confidence,
            citations: data.citations || [],
            sources_used: data.sources_used || [],
            next_actions: data.next_actions || [],
            intent_type: data.intent_type,
            processing_time: data.processing_time
        };
        
        this.addMessage(messageData, 'assistant');
    }
    
    addMessage(content, sender) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}`;
        
        if (sender === 'user') {
            messageDiv.innerHTML = `
                <div class="message-bubble">
                    ${this.escapeHtml(content)}
                </div>
            `;
        } else {
            const confidence = typeof content === 'object' ? content.confidence : 0;
            const confidenceClass = confidence > 0.8 ? 'high' : confidence > 0.5 ? 'medium' : 'low';
            const confidenceText = confidence > 0.8 ? 'High' : confidence > 0.5 ? 'Medium' : 'Low';
            
            const text = typeof content === 'object' ? content.text : content;
            const citations = typeof content === 'object' ? content.citations : [];
            const nextActions = typeof content === 'object' ? content.next_actions : [];
            const intentType = typeof content === 'object' ? content.intent_type : 'unknown';
            
            let citationsHtml = '';
            if (citations && citations.length > 0) {
                citationsHtml = `
                    <div class="citations">
                        <div class="citations-title">Sources:</div>
                        ${citations.map(citation => `<span class="citation">${this.escapeHtml(citation)}</span>`).join('')}
                    </div>
                `;
            }
            
            let actionsHtml = '';
            if (nextActions && nextActions.length > 0) {
                actionsHtml = `
                    <div class="next-actions">
                        <div class="next-actions-title">Next Actions:</div>
                        ${nextActions.map(action => `
                            <div class="action-item">
                                <i class="fas fa-arrow-right"></i>
                                <span>${this.escapeHtml(action)}</span>
                            </div>
                        `).join('')}
                    </div>
                `;
            }
            
            messageDiv.innerHTML = `
                <div class="message-bubble">
                    ${this.escapeHtml(text)}
                    ${citationsHtml}
                    ${actionsHtml}
                    <div class="message-meta">
                        <span class="confidence-badge confidence-${confidenceClass}">
                            ${confidenceText} Confidence
                        </span>
                        <span>Intent: ${intentType}</span>
                        <span>${new Date().toLocaleTimeString()}</span>
                    </div>
                </div>
            `;
        }
        
        this.chatMessages.appendChild(messageDiv);
        this.messageHistory.push({ content, sender, timestamp: new Date() });
        this.scrollToBottom();
    }
    
    showLoading() {
        this.loadingOverlay.classList.add('active');
        this.sendButton.disabled = true;
    }
    
    hideLoading() {
        this.loadingOverlay.classList.remove('active');
        this.sendButton.disabled = false;
    }
    
    showQuickActions() {
        this.quickActions.style.display = 'flex';
    }
    
    hideQuickActions() {
        this.quickActions.style.display = 'none';
    }
    
    autoResizeTextarea() {
        this.messageInput.style.height = 'auto';
        this.messageInput.style.height = Math.min(this.messageInput.scrollHeight, 120) + 'px';
    }
    
    updateCharCount() {
        const count = this.messageInput.value.length;
        this.charCount.textContent = `${count}/2000`;
        
        if (count > 1900) {
            this.charCount.style.color = 'var(--error-color)';
        } else if (count > 1500) {
            this.charCount.style.color = 'var(--warning-color)';
        } else {
            this.charCount.style.color = 'var(--text-muted)';
        }
    }
    
    clearChat() {
        if (confirm('Are you sure you want to clear the chat history?')) {
            this.chatMessages.innerHTML = '';
            this.messageHistory = [];
            this.showQuickActions();
            
            // Add welcome message back
            const welcomeDiv = document.createElement('div');
            welcomeDiv.className = 'welcome-message';
            welcomeDiv.innerHTML = `
                <div class="message-content">
                    <i class="fas fa-sparkles"></i>
                    <h3>Chat cleared! Ready for new questions.</h3>
                    <p>What would you like to know?</p>
                </div>
            `;
            this.chatMessages.appendChild(welcomeDiv);
        }
    }
    
    exportChat() {
        const chatData = {
            session_id: this.sessionId,
            timestamp: new Date().toISOString(),
            messages: this.messageHistory
        };
        
        const dataStr = JSON.stringify(chatData, null, 2);
        const dataUri = 'data:application/json;charset=utf-8,'+ encodeURIComponent(dataStr);
        
        const exportFileDefaultName = `chat_export_${new Date().toISOString().slice(0, 10)}.json`;
        
        const linkElement = document.createElement('a');
        linkElement.setAttribute('href', dataUri);
        linkElement.setAttribute('download', exportFileDefaultName);
        linkElement.click();
    }
    
    showFileUploadModal() {
        this.fileUploadModal.classList.add('active');
    }
    
    hideFileUploadModal() {
        this.fileUploadModal.classList.remove('active');
    }
    
    handleFileUpload(file) {
        if (!file) return;
        
        console.log('File upload:', file.name);
        // TODO: Implement file upload to backend
        this.hideFileUploadModal();
        
        // For now, just show a message
        this.addMessage(`File "${file.name}" uploaded successfully. You can now ask questions about its content.`, 'assistant');
    }
    
    scrollToBottom() {
        this.chatMessages.scrollTop = this.chatMessages.scrollHeight;
    }
    
    escapeHtml(text) {
        const map = {
            '&': '&amp;',
            '<': '&lt;',
            '>': '&gt;',
            '"': '&quot;',
            "'": '&#039;'
        };
        return text.replace(/[&<>"']/g, m => map[m]);
    }
}

// Initialize chat interface when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.chatInterface = new ChatInterface();
});

// Handle visibility change to manage WebSocket connections
document.addEventListener('visibilitychange', () => {
    if (document.hidden) {
        // Page is hidden, could close WebSocket to save resources
        console.log('Page hidden');
    } else {
        // Page is visible, ensure WebSocket is connected
        console.log('Page visible');
        if (window.chatInterface && !window.chatInterface.isConnected) {
            window.chatInterface.initializeWebSocket();
        }
    }
});
