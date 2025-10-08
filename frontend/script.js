const socket = new WebSocket('ws://localhost:8000/ws/tasks/');
socket.onmessage = function(event) {
    const data = JSON.parse(event.data);
    updateUI(data);
};
