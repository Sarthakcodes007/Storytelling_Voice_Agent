// Flask-SocketIO Voice Assistant Client
// ======================================

class VoiceAssistant {
    constructor() {
        this.socket = null;
        this.mediaRecorder = null;
        this.audioContext = null;
        this.isRecording = false;
        this.audioChunks = [];
        this.currentSessionId = null;
        this.conversationSessions = {};

        this.initializeElements();
        this.connectSocket();
        this.setupEventListeners();
        this.initializeWaveform();
    }

    initializeElements() {
        this.micButton = document.getElementById('mic-button');
        this.micStatus = document.getElementById('mic-status');
        this.statusText = document.getElementById('status-text');
        this.statusTextSidebar = document.getElementById('status-text-sidebar');
        this.statusDot = document.getElementById('status-dot');
        this.statusDotSidebar = document.getElementById('status-dot-sidebar');
        this.messagesContainer = document.getElementById('messages');
        this.waveformCanvas = document.getElementById('waveform');
        this.waveformCtx = this.waveformCanvas.getContext('2d');
        this.chatHistoryList = document.getElementById('chat-history');
        this.textInput = document.getElementById('text-input');
        this.sendButton = document.getElementById('send-button');

        // Remove welcome message when first message arrives
        this.welcomeMessageRemoved = false;

        console.log('✓ Elements initialized');
    }

    setupEventListeners() {
        // Mic button click handler
        this.micButton.addEventListener('click', () => {
            if (this.isRecording) {
                this.stopRecording();
            } else {
                this.startRecording();
            }
        });

        // Send button click
        this.sendButton.addEventListener('click', () => {
            const query = this.textInput.value.trim();
            if (query) {
                this.addMessage('user', query);
                this.socket.emit('text_query', { text: query });
                this.textInput.value = '';
            }
        });

        // Enter key in text input
        this.textInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                this.sendButton.click();
            }
        });

        // Quick recipe buttons
        document.querySelectorAll('.action-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                const query = btn.getAttribute('data-text');
                if (query) {
                    this.textInput.value = query;
                    this.sendButton.click();
                }
            });
        });
    }

    connectSocket() {
        console.log('Initializing Socket.IO connection...');

        // Initialize with proper options
        this.socket = io({
            transports: ['websocket', 'polling'],
            upgrade: true,
            reconnection: true,
            reconnectionAttempts: 5,
            reconnectionDelay: 1000
        });

        this.socket.on('connect', () => {
            console.log('✓ Connected to server');
            this.updateStatus('Connected', true);
            this.micButton.disabled = false;
        });

        this.socket.on('disconnect', (reason) => {
            console.log('✗ Disconnected from server:', reason);
            this.updateStatus('Disconnected', false);
            this.micButton.disabled = true;
        });

        this.socket.on('connect_error', (error) => {
            console.error('Connection error:', error);
            this.updateStatus('Connection Failed', false);
        });

        this.socket.on('status', (data) => {
            console.log('Status:', data.message);
        });

        this.socket.on('transcript', (data) => {
            this.addMessage('user', data.text);
        });

        this.socket.on('assistant_reply', (data) => {
            this.addMessage('assistant', data.text);
        });

        this.socket.on('tts_audio', (data) => {
            this.playAudio(data.url);
        });

        this.socket.on('error', (data) => {
            console.error('Error:', data.message);
            this.addMessage('system', `Error: ${data.message}`);
        });
    }

    setupEventListeners() {
        this.micButton.addEventListener('click', () => {
            if (this.isRecording) {
                this.stopRecording();
            } else {
                this.startRecording();
            }
        });

        // Quick action buttons
        document.querySelectorAll('.action-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                const text = btn.dataset.text;
                console.log('Quick action clicked:', text);
                this.socket.emit('user_message', { text });
            });
        });

        // Text input
        this.sendButton.addEventListener('click', () => {
            this.sendTextMessage();
        });

        this.textInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                this.sendTextMessage();
            }
        });
    }

    sendTextMessage() {
        const text = this.textInput.value.trim();
        if (text) {
            console.log('Sending text message:', text);
            this.socket.emit('user_message', { text });
            this.textInput.value = '';
        }
    }

    async startRecording() {
        try {
            const stream = await navigator.mediaDevices.getUserMedia({
                audio: {
                    channelCount: 1,
                    sampleRate: 16000,
                    echoCancellation: true,
                    noiseSuppression: true
                }
            });

            this.audioContext = new AudioContext({ sampleRate: 16000 });
            const source = this.audioContext.createMediaStreamSource(stream);

            // Analyzer for waveform
            this.analyser = this.audioContext.createAnalyser();
            this.analyser.fftSize = 256;
            source.connect(this.analyser);

            // ScriptProcessor for capturing audio
            const processor = this.audioContext.createScriptProcessor(1024, 1, 1);

            processor.onaudioprocess = (e) => {
                const inputData = e.inputBuffer.getChannelData(0);

                // Convert Float32 to PCM16
                const pcm16 = new Int16Array(inputData.length);
                for (let i = 0; i < inputData.length; i++) {
                    const s = Math.max(-1, Math.min(1, inputData[i]));
                    pcm16[i] = s < 0 ? s * 0x8000 : s * 0x7FFF;
                }

                // Send to server as base64
                const base64Audio = this.arrayBufferToBase64(pcm16.buffer);
                this.socket.emit('audio_data', { audio: base64Audio });

                // Log every 50 chunks to avoid spam
                if (!this.audioChunkCount) this.audioChunkCount = 0;
                this.audioChunkCount++;
                if (this.audioChunkCount % 50 === 0) {
                    console.log(`📡 Sent ${this.audioChunkCount} audio chunks to ASR`);
                }
            };

            source.connect(processor);
            processor.connect(this.audioContext.destination);

            this.processor = processor;
            this.stream = stream;
            this.isRecording = true;

            this.micButton.classList.add('recording');
            this.micStatus.textContent = 'Recording... Click to stop';
            this.updateStatus('Recording', true, 'recording');
            this.animateWaveform();

        } catch (error) {
            console.error('Error accessing microphone:', error);
            alert('Could not access microphone. Please check permissions.');
        }
    }

    stopRecording() {
        if (this.processor) {
            this.processor.disconnect();
        }

        if (this.stream) {
            this.stream.getTracks().forEach(track => track.stop());
        }

        if (this.audioContext) {
            this.audioContext.close();
        }

        this.isRecording = false;
        this.micButton.classList.remove('recording');
        this.micStatus.textContent = 'Click to start recording';
        this.updateStatus('Connected', true);
        cancelAnimationFrame(this.waveformAnimation);
        this.drawIdleWaveform();
    }

    arrayBufferToBase64(buffer) {
        let binary = '';
        const bytes = new Uint8Array(buffer);
        for (let i = 0; i < bytes.byteLength; i++) {
            binary += String.fromCharCode(bytes[i]);
        }
        return window.btoa(binary);
    }

    updateStatus(text, connected, extraClass = '') {
        this.statusText.textContent = text;
        this.statusTextSidebar.textContent = text;

        this.statusDot.className = 'status-dot';
        this.statusDotSidebar.className = 'dot';

        if (connected) {
            this.statusDot.classList.add('connected');
            this.statusDotSidebar.classList.add('connected');
        }

        if (extraClass) {
            this.statusDot.classList.add(extraClass);
        }
    }

    addMessage(sender, text) {
        // Remove welcome message on first real message
        if (!this.welcomeMessageRemoved) {
            const welcomeMsg = this.messagesContainer.querySelector('.welcome-message');
            if (welcomeMsg) {
                welcomeMsg.remove();
                this.welcomeMessageRemoved = true;
            }
        }

        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}`;

        const contentDiv = document.createElement('div');
        contentDiv.className = 'message-content';

        // Parse Markdown for assistant messages
        if (sender === 'assistant') {
            // Configure marked options
            if (typeof marked !== 'undefined') {
                marked.setOptions({
                    breaks: true,  // Enable line breaks
                    gfm: true      // Enable GitHub Flavored Markdown
                });

                // Parse Markdown
                contentDiv.innerHTML = marked.parse(text);

                // Add custom styling for recipe sections
                const headers = contentDiv.querySelectorAll('strong');
                headers.forEach(header => {
                    const headerText = header.textContent.toLowerCase();

                    if (headerText.includes('ingredient')) {
                        header.innerHTML = '🛒 ' + header.textContent;
                        header.classList.add('section-header', 'ingredients-header');

                        // Style the list after the header
                        let next = header.parentElement.nextElementSibling;
                        if (next && next.tagName === 'UL') {
                            next.classList.add('ingredients-list');
                        }
                    } else if (headerText.includes('step') || headerText.includes('instruction')) {
                        header.innerHTML = '👩‍🍳 ' + header.textContent;
                        header.classList.add('section-header', 'steps-header');

                        // Style the list after the header
                        let next = header.parentElement.nextElementSibling;
                        if (next && next.tagName === 'OL') {
                            next.classList.add('steps-list');
                        }
                    }
                });
            } else {
                // Fallback if marked isn't loaded
                contentDiv.textContent = text;
            }
        } else {
            // For user messages, use plain text
            contentDiv.textContent = text;
        }

        messageDiv.appendChild(contentDiv);
        this.messagesContainer.appendChild(messageDiv);

        // Scroll parent element (chat-area) to bottom
        const chatArea = this.messagesContainer.parentElement;
        chatArea.scrollTop = chatArea.scrollHeight;
    }

    playAudio(url) {
        const audio = new Audio(url);
        audio.play().catch(err => console.error('Error playing audio:', err));
    }

    initializeWaveform() {
        this.drawIdleWaveform();
    }

    drawIdleWaveform() {
        const ctx = this.waveformCtx;
        const canvas = this.waveformCanvas;
        const width = canvas.width;
        const height = canvas.height;

        ctx.clearRect(0, 0, width, height);
        ctx.fillStyle = '#e9ecef';

        const barCount = 40;
        const barWidth = width / barCount - 2;

        for (let i = 0; i < barCount; i++) {
            const barHeight = (Math.sin(i * 0.5) + 1) * height * 0.1;
            const x = i * (barWidth + 2);
            const y = height / 2 - barHeight / 2;

            ctx.fillRect(x, y, barWidth, barHeight);
        }
    }

    animateWaveform() {
        const ctx = this.waveformCtx;
        const canvas = this.waveformCanvas;
        const width = canvas.width;
        const height = canvas.height;

        const bufferLength = this.analyser.frequencyBinCount;
        const dataArray = new Uint8Array(bufferLength);

        const draw = () => {
            this.waveformAnimation = requestAnimationFrame(draw);

            this.analyser.getByteTimeDomainData(dataArray);

            ctx.clearRect(0, 0, width, height);
            ctx.fillStyle = '#667eea';

            const barCount = 40;
            const barWidth = width / barCount - 2;

            for (let i = 0; i < barCount; i++) {
                const dataIndex = Math.floor(i * (bufferLength / barCount));
                const value = dataArray[dataIndex] / 255.0;
                const barHeight = (value - 0.5) * height * 2;

                const x = i * (barWidth + 2);
                const y = height / 2;

                ctx.fillRect(x, y - Math.abs(barHeight) / 2, barWidth, Math.abs(barHeight));
            }
        };

        draw();
    }
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    new VoiceAssistant();
});
