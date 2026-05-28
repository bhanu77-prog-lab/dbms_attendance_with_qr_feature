<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <title>Teacher Dashboard - QR Attendance System</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            margin: 0;
            padding: 0;
            background-color: #f5f5f5;
            color: #333;
        }
        
        .dashboard-container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }
        
        .dashboard-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 20px;
            background-color: #2c3e50;
            color: white;
            border-radius: 8px;
            margin-bottom: 20px;
        }
        
        .logout-btn {
            padding: 10px 15px;
            background-color: #e74c3c;
            color: white;
            border: none;
            border-radius: 4px;
            text-decoration: none;
            transition: background-color 0.3s;
        }
        
        .logout-btn:hover {
            background-color: #c0392b;
        }
        
        .dashboard-content {
            background-color: white;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
            padding: 20px;
        }
        
        /* QR Section Styles */
        .qr-section {
            padding: 20px;
            background-color: #f8f9fa;
            border-radius: 8px;
            margin-bottom: 30px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        }
        
        .qr-heading {
            color: #2c3e50;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 2px solid #3498db;
        }
        
        .qr-features {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
            gap: 20px;
        }
        
        .qr-card {
            background-color: white;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.05);
            padding: 20px;
            transition: transform 0.2s, box-shadow 0.2s;
        }
        
        .qr-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 4px 8px rgba(0,0,0,0.1);
        }
        
        .qr-card-header {
            display: flex;
            align-items: center;
            margin-bottom: 15px;
        }
        
        .qr-icon {
            width: 50px;
            height: 50px;
            background-color: #3498db;
            border-radius: 50%;
            display: flex;
            justify-content: center;
            align-items: center;
            margin-right: 15px;
        }
        
        .qr-icon svg {
            width: 25px;
            height: 25px;
            fill: white;
        }
        
        .recent-sessions {
            margin-top: 30px;
        }
        
        .session-table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 15px;
        }
        
        .session-table th,
        .session-table td {
            padding: 12px 15px;
            text-align: left;
            border-bottom: 1px solid #e1e1e1;
        }
        
        .session-table th {
            background-color: #f8f9fa;
            color: #2c3e50;
            font-weight: 600;
        }
        
        .session-table tr:hover {
            background-color: #f5f5f5;
        }
        
        /* Status Indicator */
        .status-active {
            background-color: #d4edda;
            color: #155724;
            padding: 5px 10px;
            border-radius: 20px;
            font-size: 12px;
            font-weight: bold;
        }
        
        .status-expired {
            background-color: #f8d7da;
            color: #721c24;
            padding: 5px 10px;
            border-radius: 20px;
            font-size: 12px;
            font-weight: bold;
        }
        
        /* Button Styles */
        .btn {
            padding: 10px 15px;
            background-color: #3498db;
            color: white;
            border: none;
            border-radius: 4px;
            cursor: pointer;
            text-decoration: none;
            display: inline-block;
            transition: background-color 0.3s;
        }
        
        .btn:hover {
            background-color: #2980b9;
        }
        
        .btn-qr {
            background-color: #9c27b0;
            color: white;
        }
        
        .btn-qr:hover {
            background-color: #7b1fa2;
        }
        
        .btn-sm {
            padding: 5px 10px;
            font-size: 14px;
        }
        
        /* Stats */
        .stats-row {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 20px;
        }
        
        .stat-card {
            background-color: white;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.05);
            padding: 20px;
            text-align: center;
        }
        
        .stat-value {
            font-size: 32px;
            font-weight: bold;
            color: #2c3e50;
            margin: 10px 0;
        }
        
        .stat-label {
            color: #7f8c8d;
            font-size: 14px;
        }
        
        /* Charts container */
        .charts-container {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
            margin-top: 20px;
        }
        
        .chart-card {
            background-color: white;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.05);
            padding: 20px;
        }
        
        @media (max-width: 768px) {
            .charts-container {
                grid-template-columns: 1fr;
            }
            
            .stats-row {
                grid-template-columns: repeat(2, 1fr);
            }
        }
        
        /* Feature section from original */
        .feature-section {
            margin-bottom: 30px;
            padding: 20px;
            background-color: #f8f9fa;
            border-radius: 8px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        }
        
        .feature-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
            gap: 20px;
            margin-top: 20px;
        }
        
        .feature-card {
            background-color: white;
            padding: 20px;
            border-radius: 6px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.05);
            text-align: center;
            transition: transform 0.2s;
        }
        
        .feature-card:hover {
            transform: translateY(-5px);
        }
        
        .feature-card img {
            width: 60px;
            height: 60px;
            margin-bottom: 15px;
        }
        
        .feature-card h3 {
            margin-bottom: 10px;
            color: #2c3e50;
        }
        
        .feature-card p {
            color: #7f8c8d;
            margin-bottom: 15px;
        }
        
        /* Courses */
        .courses-section {
            margin-top: 30px;
        }
        
        .courses-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
            gap: 20px;
            margin-top: 20px;
        }
        
        .course-card {
            background-color: white;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.05);
            padding: 20px;
        }
        
        .course-actions {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 10px;
            margin-top: 15px;
        }
        
        /* Modal */
        .modal {
            display: none;
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background-color: rgba(0,0,0,0.5);
            z-index: 1000;
            overflow-y: auto;
        }
        
        .modal-content {
            background-color: white;
            margin: 10% auto;
            padding: 20px;
            width: 50%;
            max-width: 500px;
            border-radius: 8px;
            box-shadow: 0 4px 8px rgba(0,0,0,0.2);
            position: relative;
        }
        
        .close {
            position: absolute;
            top: 10px;
            right: 15px;
            font-size: 24px;
            font-weight: bold;
            cursor: pointer;
        }
        
        .course-option {
            padding: 15px;
            margin-bottom: 10px;
            border: 1px solid #ddd;
            border-radius: 4px;
            cursor: pointer;
            transition: background-color 0.2s;
        }
        
        .course-option:hover {
            background-color: #f5f5f5;
        }
        
        /* Alert messages */
        .alert {
            padding: 12px;
            margin-bottom: 20px;
            border-radius: 4px;
        }
        
        .alert-success {
            background-color: #d4edda;
            color: #155724;
            border: 1px solid #c3e6cb;
        }
        
        .alert-error {
            background-color: #f8d7da;
            color: #721c24;
            border: 1px solid #f5c6cb;
        }
        
        .alert-info {
            background-color: #cce5ff;
            color: #004085;
            border: 1px solid #b8daff;
        }

        /* Newly Added Styles */
.mentee-card {
    transition: transform 0.2s;
}

.mentee-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 8px rgba(0,0,0,0.1);
}

.send-message-btn {
    transition: background-color 0.3s;
}

.send-message-btn:hover {
    background-color: #303f9f !important;
}

.message-form textarea {
    border: 1px solid #ddd;
    border-radius: 4px;
    padding: 10px;
    font-size: 14px;
    resize: vertical;
}

.message-form textarea:focus {
    outline: none;
    border-color: #3f51b5;
    box-shadow: 0 0 0 2px rgba(63, 81, 181, 0.2);
}
    </style>
</head>
<body>
<header class="dashboard-header">
<div style="display: flex; align-items: center; justify-content: space-between; width: 100%;">
    <h1>Welcome, {{ current_user.name }}</h1>
    <a href="{{ url_for('logout') }}" class="logout-btn">Logout</a>
</div>
</header>

        <main class="dashboard-content">
            <!-- Flash Messages Section -->
            {% with messages = get_flashed_messages(with_categories=true) %}
                {% if messages %}
                    {% for category, message in messages %}
                        <div class="alert alert-{{ category }}">
                            {{ message }}
                        </div>
                    {% endfor %}
                {% endif %}
            {% endwith %}
            
            
                
                <div class="qr-features">
                    <div class="qr-card">
                        <div class="qr-card-header">
                            <div class="qr-icon">
                                <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
                                    <path d="M3 3h6v6H3zm2 2v2h2V5zm8-2h6v6h-6zm2 2v2h2V5zM3 13h6v6H3zm2 2v2h2v-2zm11-2h2v3h3v2h-5zm6 0h1v6h-3v-1h2z"/>
                                </svg>
                            </div>
                            <h3>Quick QR Generation</h3>
                        </div>
                        <p>Instantly create QR codes for any of your courses to streamline the attendance process.</p>
                        <a href="#" class="btn btn-qr" id="qr-attendance-btn">Generate QR</a>
                    </div>
                    
                    <div class="qr-card">
                        <div class="qr-card-header">
                            <div class="qr-icon">
                                <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
                                    <path d="M19 3H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zm-7 14h-2v-2h2v2zm0-4h-2V7h2v6z"/>
                                </svg>
                            </div>
                            <h3>QR Attendance Help</h3>
                        </div>
                        <p>Learn how to use the QR code attendance system and troubleshoot common issues.</p>
                        <a href="#" class="btn" id="qr-help-btn">View Guide</a>
                    </div>
                    
                    <div class="qr-card">
                        <div class="qr-card-header">
                            <div class="qr-icon">
                                <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
                                    <path d="M19 3H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zm-2 10H7v-2h10v2zm0-4H7V7h10v2z"/>
                                </svg>
                            </div>
                            <h3>View Reports</h3>
                        </div>
                        <p>View and download comprehensive attendance reports for all your courses.</p>
                        <a href="#" class="btn" id="reports-btn">View Reports</a>
                    </div>
                </div>
            
            <!-- Your Courses Section -->
            <section class="courses-section">
                <h2>Your Courses</h2>
                {% if courses %}
                    <div class="courses-grid">
                        {% for course in courses %}
                        <div class="course-card">
                            <h3>{{ course.course_name }}</h3>
                            <p>Course Code: {{ course.course_code }}</p>
                            <p>Department: {{ course.department }}</p>
                            <p>Semester: {{ course.semester }}</p>
                            <div class="course-actions">
                                <a href="{{ url_for('take_attendance', course_id=course.id) }}" class="btn">Take Attendance</a>
                                <a href="{{ url_for('qr_attendance', course_id=course.id) }}" class="btn btn-qr">QR Attendance</a>
                                <a href="{{ url_for('view_attendance', course_id=course.id) }}" class="btn">View Records</a>
                                <a href="{{ url_for('add_marks', course_id=course.id) }}" class="btn">Add Marks</a>
                                <a href="{{ url_for('view_marks', course_id=course.id) }}" class="btn">View Marks</a>
                            </div>
                        </div>
                        {% endfor %}
                    </div>
                {% else %}
                    <div class="info-message" style="padding: 20px; background-color: #f8f9fa; border-radius: 8px; text-align: center;">
                        <p>No courses assigned yet. Please contact your administrator to assign courses.</p>
                    </div>
                {% endif %}
            </section>
        </main>
    </div>

    <!-- Modal for Quick QR Generation -->
    <div id="qr-course-modal" class="modal">
        <div class="modal-content">
            <span class="close">&times;</span>
            <h2>Select Course for QR Attendance</h2>
            <div class="course-list" style="margin-top: 20px;">
                {% if courses %}
                    {% for course in courses %}
                        <div class="course-option">
                            <h3 style="margin: 0;">{{ course.course_name }}</h3>
                            <p style="margin: 5px 0;">{{ course.course_code }} | {{ course.department }} | Semester {{ course.semester }}</p>
                            <a href="{{ url_for('qr_attendance', course_id=course.id) }}" class="btn btn-qr" style="display: inline-block; margin-top: 10px;">Generate QR</a>
                        </div>
                    {% endfor %}
                {% else %}
                    <p>No courses available. Please contact administration to assign courses to your account.</p>
                {% endif %}
            </div>
        </div>
    </div>
    
    <!-- QR Help Modal -->
    <div id="qr-help-modal" class="modal">
        <div class="modal-content">
            <span class="close">&times;</span>
            <h2>QR Attendance System Guide</h2>
            <div style="margin-top: 20px;">
                <h3>How to Use QR Attendance:</h3>
                <ol>
                    <li>Select a course and generate a new QR code</li>
                    <li>Display the QR code to your students (project it or print it)</li>
                    <li>Students scan the code with their mobile devices</li>
                    <li>Students enter their student ID on the attendance page</li>
                    <li>Attendance is automatically recorded</li>
                </ol>
                
                <h3>Troubleshooting:</h3>
                <ul>
                    <li><strong>QR Code Not Scanning:</strong> Ensure adequate lighting and that the QR code is displayed clearly</li>
                    <li><strong>Expired Sessions:</strong> QR codes expire after 15 minutes for security reasons</li>
                    <li><strong>Student Not Listed:</strong> Only enrolled students can mark attendance</li>
                    <li><strong>Manual Entry:</strong> If scanning fails, students can use the manual code entry option</li>
                </ul>
                
                <h3>Best Practices:</h3>
                <ul>
                    <li>Generate the QR code at the beginning of class</li>
                    <li>Allow 5-10 minutes for all students to scan</li>
                    <li>Check attendance records after class</li>
                    <li>Export attendance data regularly for backup</li>
                </ul>
            </div>
        </div>
    </div>
    
    <!-- Reports Modal -->
<div id="reports-modal" class="modal">
    <div class="modal-content">
        <span class="close">&times;</span>
        <h2>📊 Attendance Reports</h2>
        <div class="course-list" style="margin-top: 20px;">
            {% if courses %}
                {% for course in courses %}
                    <div class="course-option">
                        <h3 style="margin: 0;">{{ course.course_name }}</h3>
                        <p style="margin: 5px 0;">{{ course.course_code }} | {{ course.department }} | Semester {{ course.semester }}</p>
                        <a href="{{ url_for('attendance_reports', course_id=course.id) }}" class="btn" style="display: inline-block; margin-top: 10px;">
                            📄 View Attendance Records
                        </a>
                    </div>
                {% endfor %}
            {% else %}
                <p>No courses available. Please contact administration to assign courses to your account.</p>
            {% endif %}
        </div>
    </div>
</div>

    <!-- Mentorship Section (Newly Added) -->
    <div class="qr-features">
        <div class="qr-card">
            <div class="qr-card-header">
                <div class="qr-icon">
                    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
                        <path d="M16 17v-3H8v-7a4 4 0 014-4h8v14h-4zm-6-7h6V6h-4a2 2 0 00-2 2v2zm-2 0H4v8h8v-6H8v-2z"/>
                    </svg>
                </div>
                <h3>Mentorship</h3>
            </div>
            <p>Manage and communicate with your assigned mentee students.</p>
            <a href="#" class="btn" id="mentorship-btn">View Mentees</a>
        </div>
    </div>

    <!-- Mentorship Modal -->
    <div id="mentorship-modal" class="modal">
        <div class="modal-content" style="width: 70%; max-width: 800px;">
            <span class="close">&times;</span>
            <h2>My Mentees</h2>
            
            {% if mentee_students %}
            <div class="mentee-grid" style="margin-top: 20px; display: grid; gap: 20px;">
                {% for student in mentee_students %}
                <div class="mentee-card" style="background-color: #f8f9fa; padding: 20px; border-radius: 8px;">
                    <div style="display: flex; justify-content: space-between; align-items: start;">
                        <div>
                            <h3 style="margin: 0;">{{ student.name }}</h3>
                            <p style="margin: 5px 0; color: #666;">
                                ID: {{ student.student_id }} | Semester: {{ student.semester }}
                            </p>
                        </div>
                        <button class="btn btn-sm send-message-btn" 
                                onclick="openMessageForm('{{ student.id }}', '{{ student.name }}')"
                                style="background-color: #3f51b5; color: white;">
                            Send Message
                        </button>
                    </div>
                    
                    <div class="message-form" id="message-form-{{ student.id }}" style="display: none; margin-top: 15px;">
                        <textarea class="form-control" id="message-{{ student.id }}" 
                                  rows="2" placeholder="Write your message..."
                                  style="width: 100%; margin-bottom: 10px;"></textarea>
                        <button class="btn" 
                                onclick="sendMessage('{{ student.id }}')"
                                style="background-color: #3f51b5; color: white;">
                            Send
                        </button>
                    </div>
                </div>
                {% endfor %}
            </div>
            {% else %}
            <p style="text-align: center; margin-top: 20px; color: #666;">
                No mentee students assigned yet.
            </p>
            {% endif %}
        </div>
    </div>

    <script>
        document.addEventListener('DOMContentLoaded', function() {
            // QR Course Modal
            const qrModal = document.getElementById('qr-course-modal');
            const qrBtn = document.getElementById('qr-attendance-btn');
            const qrCloseBtn = qrModal.querySelector('.close');
            
            // QR Help Modal
            const helpModal = document.getElementById('qr-help-modal');
            const helpBtn = document.getElementById('qr-help-btn');
            const helpCloseBtn = helpModal.querySelector('.close');
            
            // Reports Modal
            const reportsModal = document.getElementById('reports-modal');
            const reportsBtn = document.getElementById('reports-btn');
            const reportsCloseBtn = reportsModal.querySelector('.close');
            
            // Mentorship Modal
            const mentorshipModal = document.getElementById('mentorship-modal');
            const mentorshipBtn = document.getElementById('mentorship-btn');
            const mentorshipCloseBtn = mentorshipModal.querySelector('.close');
            
            // QR Course Modal Functions
            function openQrModal(e) {
                e.preventDefault();
                qrModal.style.display = "block";
            }
            
            function closeQrModal() {
                qrModal.style.display = "none";
            }
            
            // QR Help Modal Functions
            function openHelpModal(e) {
                e.preventDefault();
                helpModal.style.display = "block";
            }
            
            function closeHelpModal() {
                helpModal.style.display = "none";
            }
            
            // Reports Modal Functions
            function openReportsModal(e) {
                e.preventDefault();
                reportsModal.style.display = "block";
            }
            
            function closeReportsModal() {
                reportsModal.style.display = "none";
            }
            
            // Mentorship Modal Functions
            function openMentorshipModal(e) {
                e.preventDefault();
                mentorshipModal.style.display = "block";
            }
            
            function closeMentorshipModal() {
                mentorshipModal.style.display = "none";
            }
            
            // Add event listeners
            if (qrBtn) qrBtn.addEventListener('click', openQrModal);
            if (qrCloseBtn) qrCloseBtn.addEventListener('click', closeQrModal);
            
            if (helpBtn) helpBtn.addEventListener('click', openHelpModal);
            if (helpCloseBtn) helpCloseBtn.addEventListener('click', closeHelpModal);
            
            if (reportsBtn) reportsBtn.addEventListener('click', openReportsModal);
            if (reportsCloseBtn) reportsCloseBtn.addEventListener('click', closeReportsModal);
            
            if (mentorshipBtn) mentorshipBtn.addEventListener('click', openMentorshipModal);
            if (mentorshipCloseBtn) mentorshipCloseBtn.addEventListener('click', closeMentorshipModal);
            
            // Close modals when clicking outside
            window.addEventListener('click', function(event) {
                if (event.target == qrModal) closeQrModal();
                if (event.target == helpModal) closeHelpModal();
                if (event.target == reportsModal) closeReportsModal();
                if (event.target == mentorshipModal) closeMentorshipModal();
            });
            
            // Auto close flash messages after 5 seconds
            const flashMessages = document.querySelectorAll('.alert');
            flashMessages.forEach(function(message) {
                setTimeout(function() {
                    message.style.opacity = '0';
                    message.style.transition = 'opacity 0.5s';
                    setTimeout(function() {
                        message.style.display = 'none';
                    }, 500);
                }, 5000);
            });
        });
        
        function openMessageForm(studentId, studentName) {
            const allForms = document.querySelectorAll('.message-form');
            allForms.forEach(form => form.style.display = 'none');
            
            const form = document.getElementById(`message-form-${studentId}`);
            form.style.display = 'block';
        }

        function sendMessage(studentId) {
            const messageElement = document.getElementById(`message-${studentId}`);
            const message = messageElement.value.trim();
            
            if (!message) {
                alert('Please enter a message');
                return;
            }
            
            fetch('/send-mentor-message', {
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
                    messageElement.value = '';
                    alert('Message sent successfully!');
                    document.getElementById(`message-form-${studentId}`).style.display = 'none';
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