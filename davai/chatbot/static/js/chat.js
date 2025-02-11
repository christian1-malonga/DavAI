const chatBox = document.getElementById('chat-box');

function sendMessage() {
    const userInput = document.getElementById('user-input').value;
    if (!userInput) return;

    const userMessage = document.createElement('div');
    userMessage.className = 'user-message';
    userMessage.textContent = userInput;
    chatBox.appendChild(userMessage);

    document.getElementById('user-input').value = '';

    // Example: Make a request to the backend API to get medicine info
    fetch(`/api/medicine/${userInput}/`)
        .then(response => response.json())
        .then(data => {
            const botMessage = document.createElement('div');
            botMessage.className = 'bot-message';
            if (data.error) {
                botMessage.textContent = data.error;
            } else {
                botMessage.textContent = `Name: ${data.name}\nDescription: ${data.description}\nDosage: ${data.dosage}\nSide Effects: ${data.side_effects}`;
            }
            chatBox.appendChild(botMessage);
            chatBox.scrollTop = chatBox.scrollHeight;
        });
}
