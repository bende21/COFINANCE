function initChat(conversationId, userId, userName) {
  const messagesZone    = document.getElementById('messages-zone');
  const messageInput    = document.getElementById('messageInput');
  const sendBtn         = document.getElementById('sendBtn');
  const typingIndicator = document.getElementById('typing-indicator');
  const agentStatus     = document.getElementById('agent-status');

  let socket = null;
  let typingTimeout = null;

  // ── Connexion WebSocket ──
  function connect() {
    const protocol = window.location.protocol === 'https:' ? 'wss' : 'ws';
    socket = new WebSocket(`${protocol}://${window.location.host}/ws/chat/${conversationId}/`);

    socket.onopen = () => {
      if (agentStatus) agentStatus.textContent = 'Connecté';
    };

    socket.onmessage = (e) => {
      const data = JSON.parse(e.data);
      if (data.type === 'message') {
        addMessage(data);
        if (typingIndicator) typingIndicator.style.display = 'none';
      } else if (data.type === 'typing' && data.user_id !== userId) {
        showTyping();
      }
    };

    socket.onclose = () => {
      if (agentStatus) agentStatus.textContent = 'Déconnecté — reconnexion…';
      setTimeout(connect, 3000);
    };

    socket.onerror = () => socket.close();
  }

  // ── Ajouter un message ──
  function addMessage(data) {
    const isMe = data.auteur_id === userId;
    const bubble = document.createElement('div');
    bubble.className = `msg-bubble ${isMe ? 'me' : 'other'}`;
    bubble.dataset.id = data.message_id;
    bubble.innerHTML = `
      <div class="msg-content">${escapeHtml(data.contenu)}</div>
      <div class="msg-meta">${escapeHtml(data.auteur)} · ${formatTime(data.horodatage)}</div>
    `;
    messagesZone.appendChild(bubble);
    scrollToBottom();
  }

  // ── Indicateur de frappe ──
  function showTyping() {
    if (!typingIndicator) return;
    typingIndicator.style.display = 'flex';
    clearTimeout(typingTimeout);
    typingTimeout = setTimeout(() => {
      typingIndicator.style.display = 'none';
    }, 3000);
    scrollToBottom();
  }

  // ── Envoyer un message ──
  function sendMessage() {
    const contenu = messageInput.value.trim();
    if (!contenu || !socket || socket.readyState !== WebSocket.OPEN) return;
    socket.send(JSON.stringify({ type: 'message', contenu }));
    messageInput.value = '';
    messageInput.style.height = 'auto';
  }

  // ── Events ──
  sendBtn?.addEventListener('click', sendMessage);

  messageInput?.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  });

  messageInput?.addEventListener('input', () => {
    // Auto-resize
    messageInput.style.height = 'auto';
    messageInput.style.height = Math.min(messageInput.scrollHeight, 120) + 'px';
    // Envoyer l'indicateur de frappe
    if (socket && socket.readyState === WebSocket.OPEN) {
      socket.send(JSON.stringify({ type: 'typing' }));
    }
  });

  // ── Utilitaires ──
  function scrollToBottom() {
    messagesZone.scrollTo({ top: messagesZone.scrollHeight, behavior: 'smooth' });
  }

  function formatTime(iso) {
    const d = new Date(iso);
    return d.toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' });
  }

  function escapeHtml(str) {
    return str.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
  }

  // ── Init ──
  connect();
  scrollToBottom();
}
