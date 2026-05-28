{% extends "base.html" %}

{% block content %}
<div class="container mt-4">
    <h2>Mentor Management</h2>
    
    {% with messages = get_flashed_messages(with_categories=true) %}
        {% if messages %}
            {% for category, message in messages %}
                <div class="alert alert-{{ category }}">
                    {{ message }}
                </div>
            {% endfor %}
        {% endif %}
    {% endwith %}
    
    <div class="card mb-4">
        <div class="card-body">
            <form method="POST">
                <div class="form-group mb-3">
                    <label for="mentor_id" class="form-label">Select Mentor:</label>
                    <select name="mentor_id" class="form-select" required>
                        <option value="">Choose a teacher...</option>
                        {% for mentor in mentors %}
                            <option value="{{ mentor.teacher_id }}">
                                {{ mentor.name }} ({{ mentor.teacher_id }}) - {{ mentor.department }}
                            </option>
                        {% endfor %}
                    </select>
                </div>
                
                <div class="form-group mb-3">
                    <label class="form-label">Select Students:</label>
                    <div class="student-list border p-3 rounded" style="max-height: 400px; overflow-y: auto;">
                        {% for student in students %}
                            <div class="form-check mb-2">
                                <input type="checkbox" name="student_ids" value="{{ student.id }}" 
                                       class="form-check-input" id="student{{ student.id }}"
                                       {% if student.current_mentor %}disabled{% endif %}>
                                <label class="form-check-label" for="student{{ student.id }}">
                                    {{ student.name }} ({{ student.student_id }}) - {{ student.department }} Sem {{ student.semester }}
                                    {% if student.current_mentor %}
                                        <span class="text-muted">- Current Mentor: {{ student.current_mentor }}</span>
                                    {% endif %}
                                </label>
                            </div>
                        {% endfor %}
                    </div>
                </div>
                
                <button type="submit" class="btn btn-primary">Assign Mentor</button>
                <a href="{{ url_for('admin_dashboard') }}" class="btn btn-secondary">Back to Dashboard</a>
            </form>
        </div>
    </div>
</div>
{% endblock %}