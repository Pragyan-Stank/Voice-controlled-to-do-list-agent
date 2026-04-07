const API_BASE = "";

// State
let mediaRecorder;
let audioChunks = [];
let isRecording = false;

// DOM Elements
const recordBtn = document.getElementById('record-btn');
const recordIcon = document.getElementById('record-icon');
const recordText = document.getElementById('record-text');
const transcriptionDisplay = document.getElementById('transcription-live');
const taskList = document.getElementById('task-list');
const logPanel = document.getElementById('log-panel');

// Init
window.onload = () => {
    fetchTasks();
};

// Fetch and Render Tasks
async function fetchTasks() {
    try {
        const response = await fetch(`${API_BASE}/tasks/`);
        const tasks = await response.json();
        renderTasks(tasks);
    } catch (error) {
        addLog("Error fetching tasks: " + error.message, "error");
    }
}

function renderTasks(tasks) {
    taskList.innerHTML = "";
    if (tasks.length === 0) {
        taskList.innerHTML = "<tr><td colspan='5' style='text-align:center;color:#999;font-style:italic;'>No tasks yet. Try adding one by voice.</td></tr>";
        return;
    }
    
    tasks.forEach(task => {
        const row = document.createElement('tr');
        const date = new Date(task.timestamp).toLocaleString();
        
        row.innerHTML = `
            <td>#${task.id}</td>
            <td><strong>${task.title}</strong></td>
            <td><span class="status-badge ${task.status}">${task.status}</span></td>
            <td>${date}</td>
            <td>
                <button class="delete-btn" onclick="deleteTask(${task.id})">Delete</button>
            </td>
        `;
        taskList.appendChild(row);
    });
}

// Voice Recording Logic
recordBtn.addEventListener('mousedown', startRecording);
recordBtn.addEventListener('mouseup', stopRecording);
recordBtn.addEventListener('touchstart', (e) => { e.preventDefault(); startRecording(); });
recordBtn.addEventListener('touchend', (e) => { e.preventDefault(); stopRecording(); });

async function startRecording() {
    if (isRecording) return;
    
    try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        mediaRecorder = new MediaRecorder(stream);
        audioChunks = [];

        mediaRecorder.ondataavailable = (event) => {
            audioChunks.push(event.data);
        };

        mediaRecorder.onstop = async () => {
            const audioBlob = new Blob(audioChunks, { type: 'audio/wav' });
            sendAudioToBackend(audioBlob);
        };

        mediaRecorder.start();
        isRecording = true;
        recordBtn.classList.add('recording');
        recordText.innerText = "Listening...";
        transcriptionDisplay.innerHTML = "<em>Recording...</em>";
        addLog("Recording started...", "system");

    } catch (err) {
        console.error("Microphone access denied:", err);
        addLog("Microphone access denied.", "error");
    }
}

function stopRecording() {
    if (!isRecording) return;
    
    mediaRecorder.stop();
    isRecording = false;
    recordBtn.classList.remove('recording');
    recordText.innerText = "Processing...";
    addLog("Recording stopped. Sending to backend...", "system");
}

async function sendAudioToBackend(blob) {
    const formData = new FormData();
    formData.append('file', blob, 'recording.wav');

    try {
        const response = await fetch(`${API_BASE}/voice/`, {
            method: 'POST',
            body: formData
        });

        if (!response.ok) throw new Error("Backend error: " + response.statusText);

        const result = await response.json();
        
        // Update UI
        transcriptionDisplay.innerText = `"${result.transcription}" (${(result.confidence * 100).toFixed(1)}%)`;
        recordText.innerText = "Hold to Speak";
        
        // Logs
        addLog(`Transcribed: "${result.transcription}"`, "speech");
        addLog(`Intent: ${result.parsed_intent} -> ${result.execution_result}`, "intent");
        
        // Refresh tasks
        fetchTasks();

    } catch (error) {
        addLog("Error: " + error.message, "error");
        recordText.innerText = "Hold to Speak";
        transcriptionDisplay.innerHTML = "<em style='color:#e74c3c;'>Error processing audio.</em>";
    }
}

// Actions
async function deleteTask(id) {
    if(!confirm(`Delete task #${id}?`)) return;
    try {
        const response = await fetch(`${API_BASE}/tasks/${id}`, { method: 'DELETE' });
        if(response.ok) {
            addLog(`Task ${id} deleted.`, "system");
            fetchTasks();
        }
    } catch (error) {
        addLog(`Error deleting task: ${error.message}`, "error");
    }
}

function addLog(message, type = "system") {
    const entry = document.createElement('p');
    entry.className = `log-entry ${type}`;
    const timestamp = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' });
    entry.innerText = `[${timestamp}] ${message}`;
    logPanel.prepend(entry);
}
