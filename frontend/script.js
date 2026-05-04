const API_BASE = window.location.origin; // Same origin since frontend served by backend

const chatContainer = document.getElementById('chatContainer');
const messagesDiv = document.getElementById('messages');
const messageInput = document.getElementById('messageInput');
const sendBtn = document.getElementById('sendBtn');
const quickBtns = document.querySelectorAll('.quick-btn');
const scoreIndicator = document.getElementById('scoreIndicator');
const closeScoreBtn = document.getElementById('closeScoreBtn');
const scoreValue = document.getElementById('scoreValue');
const intentDetected = document.getElementById('intentDetected');
const recommendationText = document.getElementById('recommendationText');

let currentPhone = generatePhoneNumber();
let currentName = null;

function generatePhoneNumber() {
    const prefixes = ['07', '01', '05', '06'];
    const prefix = prefixes[Math.floor(Math.random() * prefixes.length)];
    const num = Math.floor(10000000 + Math.random() * 90000000);
    return prefix + num;
}

function addMessage(text, isUser = false) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${isUser ? 'user' : 'bot'}`;

    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    contentDiv.innerHTML = text.replace(/\n/g, '<br>');

    messageDiv.appendChild(contentDiv);
    messagesDiv.appendChild(messageDiv);
    scrollToBottom();

    return messageDiv;
}

function showTypingIndicator() {
    const typingDiv = document.createElement('div');
    typingDiv.className = 'message bot typing';
    typingDiv.id = 'typingIndicator';
    typingDiv.innerHTML = `
        <div class="message-content">
            <div class="typing-indicator">
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
            </div>
        </div>
    `;
    messagesDiv.appendChild(typingDiv);
    scrollToBottom();
}

function removeTypingIndicator() {
    const indicator = document.getElementById('typingIndicator');
    if (indicator) {
        indicator.remove();
    }
}

function scrollToBottom() {
    chatContainer.scrollTop = chatContainer.scrollHeight;
}

function formatPhoneNumber(phone) {
    return phone.replace(/(\d{2})(\d{2})(\d{2})(\d{2})(\d{2})(\d{2})/, '$1 $2 $3 $4 $5 $6');
}

async function sendMessage(message) {
    if (!message.trim()) return;

    // Display user message
    addMessage(message, true);
    messageInput.value = '';

    // Show typing indicator
    showTypingIndicator();

    try {
        const response = await axios.post(`${API_BASE}/api/chat`, {
            message: message,
            phone_number: currentPhone,
            customer_name: currentName
        });

        removeTypingIndicator();

        // Store phone and name for continuity
        if (!currentName) {
            currentName = 'Client';
        }

        // Display bot response
        addMessage(response.data.response);

        // Show score if lead was created
        if (response.data.lead_created && response.data.lead_score !== null) {
            showScoreIndicator(response.data.lead_score, response.data.recommendation);
        }

    } catch (error) {
        removeTypingIndicator();
        console.error('Error:', error);
        addMessage('Désolé, une erreur s\'est produite. Veuillez réessayer.');
    }
}

function showScoreIndicator(score, recommendation) {
    scoreValue.textContent = Math.round(score);
    intentDetected.textContent = score >= 70 ? 'Élevé' : score >= 40 ? 'Moyen' : 'Faible';
    recommendationText.textContent = recommendation || 'En cours d\'analyse';
    scoreIndicator.classList.remove('hidden');

    // Auto-hide after 10 seconds
    setTimeout(() => {
        scoreIndicator.classList.add('hidden');
    }, 10000);
}

function initializeChat() {
    // Add timestamp
    const timestamp = new Date().toLocaleTimeString('fr-FR', { 
        hour: '2-digit', 
        minute: '2-digit' 
    });

    // Focus input
    messageInput.focus();

    // Log for demo purposes
    console.log('Demo phone number:', formatPhoneNumber(currentPhone));
}

// Event Listeners
sendBtn.addEventListener('click', () => {
    sendMessage(messageInput.value);
});

messageInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        sendMessage(messageInput.value);
    }
});

quickBtns.forEach(btn => {
    btn.addEventListener('click', () => {
        sendMessage(btn.dataset.message);
    });
});

closeScoreBtn.addEventListener('click', () => {
    scoreIndicator.classList.add('hidden');
});

// Initialize
initializeChat();

// Simulate first agent message after 2 seconds (demo effect)
setTimeout(() => {
    addMessage("Je suis prêt à vous aider ! Parlez-moi de vos besoins financiers.", false);
}, 1500);