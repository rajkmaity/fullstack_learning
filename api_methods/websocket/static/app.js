let ws = null;
let username = null;

function connect() {
    username = document.getElementById("usernameInput").value;

    if (!username) {
        alert("Enter a username");
        return;
    }

    const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
    const wsUrl = protocol + "//" + window.location.host + "/ws/chat/" + username;

    ws = new WebSocket(wsUrl);

    ws.onopen = function() {
        document.getElementById("loginBox").classList.add("hidden");
        document.getElementById("chatBox").classList.remove("hidden");
        addSystemMessage("Connected as " + username);
    };

    ws.onmessage = function(event) {
        const data = JSON.parse(event.data);

        if (data.type === "system") {
            addSystemMessage(data.message);
        }

        if (data.type === "chat") {
            addChatMessage(data.username, data.message);
        }
    };

    ws.onclose = function() {
        addSystemMessage("Disconnected from server");
    };

    ws.onerror = function() {
        addSystemMessage("WebSocket error");
    };
}

function sendMessage() {
    const input = document.getElementById("messageInput");
    const message = input.value;

    if (!message || !ws) {
        return;
    }

    ws.send(message);
    input.value = "";
}

function addChatMessage(sender, message) {
    const messages = document.getElementById("messages");
    const div = document.createElement("div");

    div.className = "message";
    div.innerHTML = "<strong>" + sender + ":</strong> " + message;

    messages.appendChild(div);
    messages.scrollTop = messages.scrollHeight;
}

function addSystemMessage(message) {
    const messages = document.getElementById("messages");
    const div = document.createElement("div");

    div.className = "system";
    div.innerText = message;

    messages.appendChild(div);
    messages.scrollTop = messages.scrollHeight;
}

document.addEventListener("keydown", function(event) {
    if (event.key === "Enter") {
        sendMessage();
    }
});