<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Mentor Dashboard - Attendance System</title>
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css">
    <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-dark bg-dark mb-4">
        <div class="container">
            <a class="navbar-brand" href="{{ url_for('teacher_dashboard') }}">Attendance System</a>
            <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
                <span class="navbar-toggler-icon"></span>
            </button>
            <div class="collapse navbar-collapse" id="navbarNav">
                <ul class="navbar-nav me-auto">
                    <li class="nav-item">
                        <a class="nav-link" href="{{ url_for('teacher_dashboard') }}">Dashboard</a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link active" href="{{ url_for('mentor_dashboard') }}">Mentor Dashboard</a>
                    </li>
                </ul>
                <ul class="navbar-nav">
                    <li class="nav-item">
                        <a class="nav-link" href="{{ url_for('logout') }}">Logout</a>
                    </li>
                </ul>
            </div>
        </div>
    </nav>

    <div class="container mt-4">
        <h2>Mentor Dashboard</h2>
        <p class="mb-4">Manage your mentee students and send notifications</p>

        {% if mentee_students %}
            {% for student in mentee_students %}
                <div class="card mb-4" id="student-{{ student.id }}">
                    <div class="card-header bg-success text-white">
                        <h5 class="mb-0">{{ student.name }}</h5>
                    </div>
                    <div class="card-body">
                        <div class="row">
                            <div class="col-md-4">
                                <h6>Student Details</h6>
                                <p><strong>ID:</strong> {{ student.student_id }}</p>
                                <p><strong>Department:</strong> {{ student.department }}</p>
                                <p><strong>Semester:</strong> {{ student.semester }}</p>
                            </div>
                            <div class="col-md-8">
                                <div class="mb-3">
                                    <h6>Send Notification</h6>
                                    <div class="input-group">
                                        <textarea class="form-control" id="message-{{ student.id }}" 
                                                rows="2" placeholder="Write your message..."></textarea>
                                        <button class="btn btn-success" 
                                                onclick="sendNotification({{ student.id }})">
                                            Send
                                        </button>
                                    </div>
                                </div>
                                
                                <div class="notification-history">
                                    <h6>Message History</h6>
                                    <div class="list-group" id="notifications-{{ student.id }}">
                                        {% if student.notifications %}
                                            {% for notification in student.notifications %}
                                                <div class="list-group-item">
                                                    <div class="d-flex w-100 justify-content-between">
                                                        <small class="text-muted">
                                                            {{ notification.created_at }}
                                                        </small>
                                                    </div>
                                                    <p class="mb-1">{{ notification.message }}</p>
                                                </div>
                                            {% endfor %}
                                        {% else %}
                                            <p class="text-muted">No messages yet.</p>
                                        {% endif %}
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            {% endfor %}
        {% else %}
            <div class="alert alert-info">
                <h5>No Mentees Assigned</h5>
                <p>You haven't been assigned any mentee students yet. Once students are assigned to you, they will appear here.</p>
            </div>
        {% endif %}
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    <script>
    function sendNotification(studentId) {
        const messageElement = document.getElementById(`message-${studentId}`);
        const message = messageElement.value.trim();
        
        if (!message) {
            alert('Please enter a message');
            return;
        }
        
        fetch('/send-mentor-notification', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                student_id: studentId,
                message: message
            })
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                const notificationsList = document.getElementById(`notifications-${studentId}`);
                const newNotification = document.createElement('div');
                newNotification.className = 'list-group-item';
                newNotification.innerHTML = `
                    <div class="d-flex w-100 justify-content-between">
                        <small class="text-muted">Just now</small>
                    </div>
                    <p class="mb-1">${message}</p>
                `;
                
                if (notificationsList.firstChild.tagName === 'P') {
                    notificationsList.innerHTML = '';
                }
                
                notificationsList.insertBefore(newNotification, notificationsList.firstChild);
                messageElement.value = '';
                
                alert('Message sent successfully!');
            } else {
                alert('Error sending message: ' + data.error);
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert('Error sending message. Please try again.');
        });
    }
    </script>
</body>
</html>