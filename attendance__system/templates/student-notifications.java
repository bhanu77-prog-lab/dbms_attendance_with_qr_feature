<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Mentor Notifications</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <style>
        .notifications-container {
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
        }

        .notification-card {
            background-color: #ffffff;
            border-radius: 10px;
            padding: 20px;
            margin-bottom: 15px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
            transition: transform 0.2s;
            border-left: 4px solid #3f51b5;
        }

        .notification-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 8px rgba(0,0,0,0.15);
        }

        .notification-card.unread {
            background-color: #f0f4ff;
            border-left: 4px solid #ff4081;
        }

        .notification-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 10px;
        }

        .mentor-name {
            color: #3f51b5;
            font-weight: 600;
            font-size: 1.1rem;
        }

        .notification-time {
            color: #666;
            font-size: 0.9rem;
        }

        .notification-message {
            color: #333;
            font-size: 1rem;
            line-height: 1.5;
            margin: 10px 0;
        }

        .back-button {
            display: inline-block;
            padding: 8px 20px;
            background-color: #3f51b5;
            color: white;
            text-decoration: none;
            border-radius: 5px;
            margin-bottom: 20px;
            transition: background-color 0.2s;
        }

        .back-button:hover {
            background-color: #303f9f;
            color: white;
        }

        .page-title {
            color: #3f51b5;
            margin-bottom: 30px;
            font-weight: 600;
        }

        .no-notifications {
            text-align: center;
            padding: 40px;
            color: #666;
            background-color: #f8f9fa;
            border-radius: 10px;
            font-style: italic;
        }

        @media (max-width: 768px) {
            .notifications-container {
                padding: 10px;
            }
            
            .notification-card {
                padding: 15px;
            }
        }
    </style>
</head>
<body>
    <div class="notifications-container">
        <a href="{{ url_for('student_dashboard') }}" class="back-button">
            <i class="fas fa-arrow-left"></i> Back to Dashboard
        </a>
        
        <h2 class="page-title">All Mentor Notifications</h2>

        {% if notifications %}
            {% for notification in notifications %}
                <div class="notification-card {% if not notification.read_status %}unread{% endif %}">
                    <div class="notification-header">
                        <span class="mentor-name">{{ notification.mentor_name }}</span>
                        <span class="notification-time">
                            {{ notification.formatted_date }}
                        </span>
                    </div>
                    <div class="notification-message">
                        {{ notification.message }}
                    </div>
                </div>
            {% endfor %}
        {% else %}
            <div class="no-notifications">
                <h4>No notifications yet</h4>
                <p>When your mentor sends you messages, they will appear here.</p>
            </div>
        {% endif %}
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    <script src="https://kit.fontawesome.com/your-font-awesome-kit.js"></script>
</body>
</html>