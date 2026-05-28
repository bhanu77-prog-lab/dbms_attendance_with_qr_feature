<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Student Dashboard</title>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/3.9.1/chart.min.js"></script>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 0;
            background-color: #f5f5f5;
            color: #333;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }
        header {
            background-color: #3f51b5;
            color: white;
            padding: 15px 20px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        .header-content h1 {
            margin: 0;
            font-size: 24px;
        }
        .header-content p {
            margin: 5px 0 0;
            opacity: 0.9;
        }
        .user-actions {
            display: flex;
            align-items: center;
        }
        .logout-btn {
            background-color: rgba(255,255,255,0.15);
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 4px;
            cursor: pointer;
            transition: background-color 0.3s;
            text-decoration: none;
        }
        .logout-btn:hover {
            background-color: rgba(255,255,255,0.25);
        }
        .dashboard-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        .chart-container {
            background-color: white;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            padding: 20px;
        }
        .chart-title {
            font-size: 18px;
            font-weight: 600;
            margin-bottom: 15px;
            color: #3f51b5;
        }
        canvas {
            width: 100% !important;
            height: 300px !important;
        }
        .student-info {
            background-color: white;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            padding: 20px;
            margin-bottom: 20px;
        }
        .student-info h2 {
            margin-top: 0;
            color: #3f51b5;
        }
        .assessment-container {
            background-color: white;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            padding: 20px;
        }
        .course-assessment {
            margin-bottom: 20px;
            padding-bottom: 15px;
            border-bottom: 1px solid #eee;
        }
        .course-assessment:last-child {
            margin-bottom: 0;
            padding-bottom: 0;
            border-bottom: none;
        }
        .course-title {
            color: #3f51b5;
            font-size: 18px;
            margin-bottom: 10px;
            font-weight: 600;
        }
        .assessment-list {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
            gap: 15px;
        }
        .assessment-item {
            background-color: #f9f9f9;
            padding: 12px;
            border-radius: 6px;
            border-left: 4px solid #3f51b5;
        }
        .assessment-name {
            font-weight: 600;
            margin-bottom: 5px;
        }
        .assessment-score {
            font-size: 16px;
        }
        .score-value {
            font-weight: 600;
            color: #3f51b5;
        }
        .no-data-message {
            text-align: center;
            padding: 40px 20px;
            color: #666;
            font-style: italic;
        }
        .attendance-form {
            margin-top: 15px;
        }
        .form-group {
            margin-bottom: 15px;
        }
        .form-group label {
            display: block;
            margin-bottom: 5px;
            font-weight: 600;
        }
        .form-group input {
            width: 100%;
            padding: 10px;
            border: 1px solid #ddd;
            border-radius: 4px;
            font-size: 16px;
        }
        .attendance-btn {
            background-color: #3f51b5;
            color: white;
            border: none;
            padding: 10px 15px;
            border-radius: 4px;
            cursor: pointer;
            font-size: 16px;
            transition: background-color 0.3s;
        }
        .attendance-btn:hover {
            background-color: #303f9f;
        }
        .attendance-status {
            margin-top: 15px;
            padding: 10px;
            border-radius: 4px;
            display: none;
        }
        .status-success {
            display: block;
            background-color: #d4edda;
            color: #155724;
            border: 1px solid #c3e6cb;
        }
        .status-error {
            display: block;
            background-color: #f8d7da;
            color: #721c24;
            border: 1px solid #f5c6cb;
        }
        .notifications-section {
            margin-top: 30px;
            background-color: white;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            padding: 20px;
        }
        .notification-card {
            background-color: #f9f9f9;
            padding: 15px;
            border-radius: 6px;
            margin-bottom: 10px;
            position: relative;
        }
        .notification-card h5 {
            margin: 0 0 5px;
            font-size: 16px;
            color: #333;
        }
        .notification-card p {
            margin: 0 0 5px;
            color: #555;
        }
        .notification-card small {
            position: absolute;
            right: 10px;
            bottom: 10px;
            font-size: 12px;
            color: #999;
        }
        .notification-card.unread {
            background-color: #e8f4fc;
            border-left: 4px solid #3f51b5;
        }
        /* Add these new styles after existing styles */
        .mentor-section {
            margin: 30px 0;
            background-color: white;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            padding: 20px;
        }

        .mentor-info {
            display: flex;
            justify-content: space-between;
            align-items: start;
            margin-bottom: 20px;
            padding-bottom: 20px;
            border-bottom: 1px solid #eee;
        }

        .mentor-details {
            flex: 1;
        }

        .mentor-details h3 {
            color: #3f51b5;
            margin: 0 0 10px;
        }

        .mentor-notifications {
            margin-top: 20px;
        }

        .notification-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 15px;
        }

        .view-all-btn {
            padding: 6px 15px;
            background-color: #3f51b5;
            color: white;
            text-decoration: none;
            border-radius: 5px;
            font-size: 0.9rem;
            transition: background-color 0.2s;
        }

        .view-all-btn:hover {
            background-color: #303f9f;
            color: white;
            text-decoration: none;
        }

        .notification-card {
            background-color: #f8f9fa;
            padding: 15px;
            border-radius: 8px;
            margin-bottom: 12px;
            border-left: 4px solid #3f51b5;
            transition: transform 0.2s;
        }

        .notification-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 8px rgba(0,0,0,0.1);
        }

        .notification-card.unread {
            background-color: #f0f4ff;
            border-left-color: #ff4081;
        }

        .notification-meta {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 8px;
        }

        .notification-from {
            font-weight: 600;
            color: #3f51b5;
        }

        .notification-time {
            font-size: 0.85rem;
            color: #666;
        }

        .notification-message {
            color: #333;
            line-height: 1.5;
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <div class="header-content">
                <h1>Student Performance Dashboard</h1>
                <p>Welcome, {{ current_user.name }} ({{ current_user.user_id }})</p>
            </div>
            <div class="user-actions">
                <a href="{{ url_for('logout') }}" class="logout-btn">Logout</a>
            </div>
        </header>

        <div class="student-info">
            <h2>My Information</h2>
            <p><strong>Name:</strong> {{ current_user.name }}</p>
            <p><strong>Email:</strong> {{ current_user.email }}</p>
            <p><strong>Student ID:</strong> {{ current_user.user_id }}</p>
        </div>

        <div class="student-info">
            <h2>Mark Attendance</h2>
            <div class="attendance-form">
                <form method="POST" action="{{ url_for('mark_attendance') }}" id="attendanceForm">
                    <div class="form-group">
                        <label for="attendance_code">Enter Attendance Code:</label>
                        <input type="text" id="attendance_code" name="attendance_code" required placeholder="Enter code from your instructor">
                    </div>
                    <button type="submit" class="attendance-btn">Mark Attendance</button>
                </form>
                <div id="attendanceStatus" class="attendance-status"></div>
            </div>
        </div>

        <div class="dashboard-grid">
            <div class="chart-container">
                <div class="chart-title">Attendance Overview</div>
                <canvas id="attendancePieChart"></canvas>
            </div>
            
            <div class="chart-container">
                <div class="chart-title">Course-wise Attendance</div>
                <canvas id="attendanceBarChart"></canvas>
            </div>
        </div>
            
        <div class="assessment-container">
            <div class="chart-title">Assessment Performance</div>
            {% if marks_data and marks_data|length > 0 %}
                {% for course in marks_data %}
                <div class="course-assessment">
                    <div class="course-title">{{ course.course_name }}</div>
                    <div class="assessment-list">
                        {% if course.assessments %}
                            {% for assessment in course.assessments %}
                            <div class="assessment-item">
                                <div class="assessment-name">{{ assessment.name }}</div>
                                <div class="assessment-score">Score: <span class="score-value">{{ assessment.score }}/{{ assessment.max_score }}</span></div>
                            </div>
                            {% endfor %}
                        {% else %}
                            <div class="assessment-item">
                                <div class="assessment-name">IAT1</div>
                                <div class="assessment-score">Score: <span class="score-value">{{ course.iat1_marks|default('N/A') }}</span></div>
                            </div>
                            <div class="assessment-item">
                                <div class="assessment-name">IAT2</div>
                                <div class="assessment-score">Score: <span class="score-value">{{ course.iat2_marks|default('N/A') }}</span></div>
                            </div>
                            <div class="assessment-item">
                                <div class="assessment-name">Assignment 1</div>
                                <div class="assessment-score">Score: <span class="score-value">{{ course.assignment1_marks|default('N/A') }}</span></div>
                            </div>
                            <div class="assessment-item">
                                <div class="assessment-name">Assignment 2</div>
                                <div class="assessment-score">Score: <span class="score-value">{{ course.assignment2_marks|default('N/A') }}</span></div>
                            </div>
                        {% endif %}
                    </div>
                </div>
                {% endfor %}
            {% else %}
                <div class="no-data-message">No assessment data available</div>
            {% endif %}
        </div>

        <div class="mentor-section">
            <div class="mentor-info">
                <div class="mentor-details">
                    <h3>My Mentor</h3>
                    {% if student_details.mentor_name %}
                        <p><strong>Name:</strong> {{ student_details.mentor_name }}</p>
                        <p><strong>Email:</strong> {{ student_details.mentor_email }}</p>
                    {% else %}
                        <p class="text-muted">No mentor assigned yet.</p>
                    {% endif %}
                </div>
            </div>

            <div class="mentor-notifications">
                <div class="notification-header">
                    <h3>Recent Messages from Mentor</h3>
                    <a href="{{ url_for('student_notifications') }}" class="view-all-btn">View All Messages</a>
                </div>
                <div id="notifications-container">
                    {% if mentor_messages %}
                        {% for message in mentor_messages[:5] %}
                            <div class="notification-card {% if not message.read_status %}unread{% endif %}">
                                <div class="notification-meta">
                                    <span class="notification-from">{{ message.mentor_name }}</span>
                                    <span class="notification-time">{{ message.formatted_date }}</span>
                                </div>
                                <div class="notification-message">
                                    {{ message.message }}
                                </div>
                            </div>
                        {% endfor %}
                    {% else %}
                        <div class="notification-card">
                            <p class="text-muted">No messages from your mentor yet.</p>
                        </div>
                    {% endif %}
                </div>
            </div>
        </div>
    </div>

    <script>
        document.addEventListener('DOMContentLoaded', function() {
            // Attendance overview pie chart
            const pieCtx = document.getElementById('attendancePieChart').getContext('2d');
            new Chart(pieCtx, {
                type: 'pie',
                data: {
                    labels: ['Present', 'Absent', 'Late', 'Excused'],
                    datasets: [{
                        label: 'Attendance Overview',
                        data: [
                            {{ overall_present if overall_present else 0 }}, 
                            {{ overall_absent if overall_absent else 0 }}, 
                            {{ overall_late if overall_late else 0 }}, 
                            {{ overall_excused if overall_excused else 0 }}
                        ],
                        backgroundColor: [
                            'rgba(54, 162, 235, 0.6)',
                            'rgba(255, 99, 132, 0.6)',
                            'rgba(255, 206, 86, 0.6)',
                            'rgba(75, 192, 192, 0.6)'
                        ]
                    }]
                },
                options: {
                    responsive: true,
                    plugins: {
                        legend: {
                            position: 'right',
                        }
                    }
                }
            });

            // Course-wise attendance bar chart
            const barCtx = document.getElementById('attendanceBarChart').getContext('2d');
            const courseLabels = [
                {% for course in attendance_summary %}
                    "{{ course.course_name }}"{{ "," if not loop.last }}
                {% endfor %}
            ];
            
            const attendanceData = [
                {% for course in attendance_summary %}
                    {% if course.total_classes > 0 %}
                        {{ ((course.present_count / course.total_classes) * 100) | round(1) }}
                    {% else %}
                        0
                    {% endif %}
                    {{ "," if not loop.last }}
                {% endfor %}
            ];
            
            new Chart(barCtx, {
                type: 'bar',
                data: {
                    labels: courseLabels,
                    datasets: [{
                        label: 'Attendance Percentage',
                        data: attendanceData,
                        backgroundColor: 'rgba(63, 81, 181, 0.7)',
                        borderColor: 'rgba(63, 81, 181, 1)',
                        borderWidth: 1
                    }]
                },
                options: {
                    responsive: true,
                    scales: {
                        y: {
                            beginAtZero: true,
                            max: 100,
                            ticks: {
                                callback: function(value) {
                                    return value + '%';
                                }
                            }
                        }
                    }
                }
            });
            
            // Handle attendance form submission
            document.getElementById('attendanceForm').addEventListener('submit', function(e) {
                e.preventDefault();
                
                const attendanceCode = document.getElementById('attendance_code').value;
                const statusDiv = document.getElementById('attendanceStatus');
                
                // Clear previous status
                statusDiv.className = 'attendance-status';
                statusDiv.textContent = '';
                
                // Send AJAX request
                fetch('{{ url_for('mark_attendance') }}', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/x-www-form-urlencoded',
                        'X-Requested-With': 'XMLHttpRequest'
                    },
                    body: `attendance_code=${encodeURIComponent(attendanceCode)}`
                })
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        statusDiv.className = 'attendance-status status-success';
                        statusDiv.textContent = data.message;
                        document.getElementById('attendance_code').value = '';
                        
                        // Refresh attendance charts after a short delay
                        setTimeout(() => {
                            location.reload();
                        }, 1500);
                    } else {
                        statusDiv.className = 'attendance-status status-error';
                        statusDiv.textContent = data.message;
                    }
                })
                .catch(error => {
                    statusDiv.className = 'attendance-status status-error';
                    statusDiv.textContent = 'An error occurred. Please try again.';
                    console.error('Error:', error);
                });
            });
        });
    </script>
</body>
</html>