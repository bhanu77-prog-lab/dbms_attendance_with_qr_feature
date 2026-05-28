from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_bcrypt import Bcrypt
from models import User
from database import get_db_connection, init_db, insert_sample_data
from config import Config
import os
import random
import string
import qrcode
import io
import base64
from datetime import datetime, timedelta
from flask import render_template, redirect, url_for, flash, request, jsonify
from flask_login import current_user, login_required
from models import QRSession
import json

app = Flask(__name__)
app.config.from_object(Config)
bcrypt = Bcrypt(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    user = User.get_by_id(user_id)
    print(f"get_by_id found: {user}")
    return user

@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user_id = request.form.get('user_id')
        password = request.form.get('password')
        
        print(f"Login attempt for user_id: {user_id}")  # Debug print
        
        conn = get_db_connection()
        if not conn:
            flash('Database connection failed', 'error')
            return render_template('login.html')
            
        cursor = conn.cursor(dictionary=True)
        
        try:
            query = """
            SELECT id, teacher_id as user_id, name, email, password, 'teacher' as role 
            FROM teachers WHERE teacher_id = %s
            UNION
            SELECT id, student_id as user_id, name, email, password, 'student' as role 
            FROM students WHERE student_id = %s
            UNION
            SELECT id, admin_id as user_id, name, email, password, 'admin' as role 
            FROM admins WHERE admin_id = %s
            """
            cursor.execute(query, (user_id, user_id, user_id))
            
            user_data = cursor.fetchone()
            print(f"User data found: {user_data}")  # Debug print
            
            if user_data:
                stored_hash = user_data['password']
                
                if bcrypt.check_password_hash(stored_hash, password):
                    user = User(
                        user_data['id'],
                        user_data['user_id'],
                        user_data['name'],
                        user_data['email'],
                        user_data['role']
                    )
                    login_user(user)
                    print(f"User logged in successfully. Role: {user.role}")  # Debug print
                    
                    if user.role == 'teacher':
                        return redirect(url_for('teacher_dashboard'))
                    elif user.role == 'student':
                        return redirect(url_for('student_dashboard'))
                    else:  # admin
                        return redirect(url_for('admin_dashboard'))
                else:
                    print("Password verification failed")  # Debug print
                    flash('Invalid credentials', 'error')
            else:
                print("No user found")  # Debug print
                flash('Invalid credentials', 'error')
                
        except Exception as e:
            print(f"Login error: {str(e)}")  # Debug print
            flash('An error occurred during login', 'error')
            
        finally:
            cursor.close()
            conn.close()
            
    return render_template('login.html')

@app.route('/admin-dashboard')
@login_required
def admin_dashboard():
    # Only allow admins to access this route
    if not hasattr(current_user, 'role') or current_user.role != 'admin':
        flash('Unauthorized access', 'error')
        return redirect(url_for('login'))
    
    return render_template('admin-dashboard.html')

@app.route('/admin/manage-teachers')
@login_required
def manage_teachers():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    
    cursor.execute("SELECT * FROM teachers ORDER BY name")
    teachers = cursor.fetchall()
    
    for teacher in teachers:
        cursor.execute("""
            SELECT semester FROM teacher_semesters
            WHERE teacher_id = %s
            ORDER BY semester
        """, (teacher['id'],))
        semesters = cursor.fetchall()
        teacher['semesters'] = [s['semester'] for s in semesters]
    
    cursor.close()
    conn.close()
    
    return render_template('manage-teachers.html', teachers=teachers)

@app.route('/admin/add-teacher', methods=['GET', 'POST'])
@login_required
def add_teacher():
    if request.method == 'POST':
        teacher_id = request.form['teacher_id']
        name = request.form['name']
        email = request.form['email']
        department = request.form['department']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        
    
        semesters = request.form.getlist('semesters')
        
        
        if not semesters:
            flash('Please select at least one semester', 'error')
            return redirect(url_for('add_teacher'))
            
        if password != confirm_password:
            flash('Passwords do not match', 'error')
            return redirect(url_for('add_teacher'))
            
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        try:
            
            hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
            cursor.execute("""
                INSERT INTO teachers (teacher_id, name, email, department, password)
                VALUES (%s, %s, %s, %s, %s)
            """, (teacher_id, name, email, department, hashed_password))
            
            new_teacher_id = cursor.lastrowid
            
            for semester in semesters:
                cursor.execute("""
                    INSERT INTO teacher_semesters (teacher_id, semester)
                    VALUES (%s, %s)
                """, (new_teacher_id, semester))
            
            conn.commit()
            flash('Teacher added successfully!', 'success')
            return redirect(url_for('manage_teachers'))
            
        except Exception as e:
            conn.rollback()
            flash(f'Error adding teacher: {str(e)}', 'error')
            return redirect(url_for('add_teacher'))
            
        finally:
            cursor.close()
            conn.close()
    
    return render_template('add-teacher.html')

@app.route('/admin/edit-teacher/<teacher_id>', methods=['GET', 'POST'])
@login_required
def edit_teacher(teacher_id):
    if not hasattr(current_user, 'role') or current_user.role != 'admin':
        flash('Unauthorized access', 'error')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    if not conn:
        flash('Database connection failed', 'error')
        return redirect(url_for('manage-teachers'))
    
    cursor = conn.cursor(dictionary=True)
    
    try:
        if request.method == 'POST':
            name = request.form.get('name')
            email = request.form.get('email')
            department = request.form.get('department')
            password = request.form.get('password')
            
            if password:
                hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
                cursor.execute("""
                    UPDATE teachers SET name = %s, email = %s, department = %s, password = %s
                    WHERE teacher_id = %s
                """, (name, email, department, hashed_password, teacher_id))
            else:
                cursor.execute("""
                    UPDATE teachers SET name = %s, email = %s, department = %s
                    WHERE teacher_id = %s
                """, (name, email, department, teacher_id))
            
            conn.commit()
            flash('Teacher updated successfully', 'success')
            return redirect(url_for('manage_teachers'))
        
        cursor.execute("SELECT * FROM teachers WHERE teacher_id = %s", (teacher_id,))
        teacher = cursor.fetchone()
        
        if not teacher:
            flash('Teacher not found', 'error')
            return redirect(url_for('manage_teachers'))
        
        return render_template('edit-teacher.html', teacher=teacher)
        
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        
    finally:
        cursor.close()
        conn.close()
    
    return redirect(url_for('manage-teachers'))

@app.route('/admin/manage-courses', methods=['GET', 'POST'])
@login_required
def manage_courses():
    if not hasattr(current_user, 'role') or current_user.role != 'admin':
        flash('Unauthorized access', 'error')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    if not conn:
        flash('Database connection failed', 'error')
        return redirect(url_for('admin_dashboard'))
    
    cursor = conn.cursor(dictionary=True)
    
    try:
        if request.method == 'POST':
            course_name = request.form.get('course_name')
            course_code = request.form.get('course_code')
            teacher_id = request.form.get('teacher_id')
            department = request.form.get('department')
            semester = request.form.get('semester')
            
            if not all([course_name, course_code, teacher_id, department, semester]):
                flash('All fields are required', 'error')
                return redirect(url_for('manage_courses'))
            
            cursor.execute("""
                INSERT INTO courses (course_name, course_code, teacher_id, department, semester)
                VALUES (%s, %s, %s, %s, %s)
            """, (course_name, course_code, teacher_id, department, semester))
            
            conn.commit()
            flash('Course added successfully!', 'success')
            return redirect(url_for('manage_courses'))
        
        cursor.execute("""
            SELECT c.*, t.name as teacher_name 
            FROM courses c
            JOIN teachers t ON c.teacher_id = t.id
            ORDER BY c.department, c.semester, c.course_name
        """)
        courses = cursor.fetchall()
        
        cursor.execute("SELECT id, name, teacher_id FROM teachers ORDER BY name")
        teachers = cursor.fetchall()
        
        cursor.execute("SELECT DISTINCT department FROM teachers ORDER BY department")
        departments = [row['department'] for row in cursor.fetchall()]
        
        cursor.execute("SELECT DISTINCT semester FROM teacher_semesters ORDER BY semester")
        semesters = [row['semester'] for row in cursor.fetchall()]
        
        return render_template('manage-courses.html', 
                               courses=courses, 
                               teachers=teachers, 
                               departments=departments, 
                               semesters=semesters)
    
    except Exception as e:
        conn.rollback()
        flash(f'Error: {str(e)}', 'error')
    
    finally:
        cursor.close()
        conn.close()
    
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/edit-course/<course_id>', methods=['GET', 'POST'])
@login_required
def edit_course(course_id):
    if not hasattr(current_user, 'role') or current_user.role != 'admin':
        flash('Unauthorized access', 'error')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    if not conn:
        flash('Database connection failed', 'error')
        return redirect(url_for('manage_courses'))
    
    cursor = conn.cursor(dictionary=True)
    
    try:
        if request.method == 'POST':
            course_name = request.form.get('course_name')
            course_code = request.form.get('course_code')
            teacher_id = request.form.get('teacher_id')
            department = request.form.get('department')
            semester = request.form.get('semester')
            
            cursor.execute("""
                UPDATE courses 
                SET course_name = %s, course_code = %s, teacher_id = %s, department = %s, semester = %s
                WHERE id = %s
            """, (course_name, course_code, teacher_id, department, semester, course_id))
            
            conn.commit()
            flash('Course updated successfully', 'success')
            return redirect(url_for('manage_courses'))
        
        cursor.execute("SELECT * FROM courses WHERE id = %s", (course_id,))
        course = cursor.fetchone()
        
        if not course:
            flash('Course not found', 'error')
            return redirect(url_for('manage_courses'))
        
        cursor.execute("SELECT id, name FROM teachers ORDER BY name")
        teachers = cursor.fetchall()
        
        cursor.execute("SELECT DISTINCT department FROM teachers ORDER BY department")
        departments = [row['department'] for row in cursor.fetchall()]
        
        cursor.execute("SELECT DISTINCT semester FROM teacher_semesters ORDER BY semester")
        semesters = [row['semester'] for row in cursor.fetchall()]
        
        return render_template('edit-course.html', 
                               course=course, 
                               teachers=teachers, 
                               departments=departments, 
                               semesters=semesters)
    
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
    
    finally:
        cursor.close()
        conn.close()
    
    return redirect(url_for('manage_courses'))

@app.route('/admin/delete-course/<course_id>', methods=['POST'])
@login_required
def delete_course(course_id):
    if not hasattr(current_user, 'role') or current_user.role != 'admin':
        flash('Unauthorized access', 'error')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    if not conn:
        flash('Database connection failed', 'error')
        return redirect(url_for('manage_courses'))
    
    cursor = conn.cursor()
    
    try:
        conn.start_transaction()
        
        cursor.execute("DELETE FROM attendance WHERE course_id = %s", (course_id,))
        
        cursor.execute("DELETE FROM marks WHERE course_id = %s", (course_id,))

        cursor.execute("DELETE FROM courses WHERE id = %s", (course_id,))
        
        conn.commit()
        flash('Course deleted successfully', 'success')
    
    except Exception as e:
        conn.rollback()
        flash(f'Error deleting course: {str(e)}', 'error')
    
    finally:
        cursor.close()
        conn.close()
    
    return redirect(url_for('manage_courses'))

@app.route('/admin/delete-teacher/<teacher_id>', methods=['POST'])
@login_required
def delete_teacher(teacher_id):
    if not hasattr(current_user, 'role') or current_user.role != 'admin':
        flash('Unauthorized access', 'error')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    if not conn:
        flash('Database connection failed', 'error')
        return redirect(url_for('manage_teachers'))
    
    cursor = conn.cursor()
    
    try:
        conn.start_transaction()
        
        cursor.execute("SELECT id FROM teachers WHERE teacher_id = %s", (teacher_id,))
        result = cursor.fetchone()
        if not result:
            flash('Teacher not found', 'error')
            return redirect(url_for('manage_teachers'))
            
        internal_id = result[0]
        
        cursor.execute("SELECT id FROM courses WHERE teacher_id = %s", (internal_id,))
        course_ids = [row[0] for row in cursor.fetchall()]
        
        if course_ids:
            format_strings = ','.join(['%s'] * len(course_ids))
            cursor.execute(f"DELETE FROM attendance WHERE course_id IN ({format_strings})", tuple(course_ids))
            
            cursor.execute(f"DELETE FROM marks WHERE course_id IN ({format_strings})", tuple(course_ids))
            
            cursor.execute(f"DELETE FROM courses WHERE id IN ({format_strings})", tuple(course_ids))
        
        cursor.execute("DELETE FROM attendance WHERE marked_by = %s", (internal_id,))
        
        cursor.execute("DELETE FROM teachers WHERE id = %s", (internal_id,))
        
        conn.commit()
        flash('Teacher deleted successfully', 'success')
        
    except Exception as e:
        conn.rollback()
        flash(f'Error deleting teacher: {str(e)}', 'error')
        
    finally:
        cursor.close()
        conn.close()
    
    return redirect(url_for('manage_teachers'))

@app.route('/admin/add-student', methods=['GET', 'POST'])
@login_required
def add_student():
    if not hasattr(current_user, 'role') or current_user.role != 'admin':
        flash('Unauthorized access', 'error')
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        student_id = request.form.get('student_id')
        name = request.form.get('name')
        email = request.form.get('email')
        department = request.form.get('department')
        semester = request.form.get('semester')
        section = request.form.get('section')
        password = request.form.get('password')
        
        conn = get_db_connection()
        if not conn:
            flash('Database connection failed', 'error')
            return redirect(url_for('manage_students'))
        
        cursor = conn.cursor()
        
        try:

            cursor.execute("SELECT * FROM students WHERE student_id = %s OR email = %s", (student_id, email))
            if cursor.fetchone():
                flash('Student ID or email already exists', 'error')
                return redirect(url_for('add_student'))
            
            hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
            
            cursor.execute("""
                INSERT INTO students (student_id, name, email, department, semester, section, password)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (student_id, name, email, department, semester, section, hashed_password))
            
            conn.commit()
            flash('Student added successfully', 'success')
            return redirect(url_for('manage_students'))
            
        except Exception as e:
            flash(f'Error adding student: {str(e)}', 'error')
            
        finally:
            cursor.close()
            conn.close()
    
    conn = get_db_connection()
    departments = []
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT DISTINCT department FROM teachers")
        departments = [row['department'] for row in cursor.fetchall()]
        cursor.close()
        conn.close()
    
    return render_template('add-student.html', departments=departments)

@app.route('/admin/manage-students')
@login_required
def manage_students():
    if not hasattr(current_user, 'role') or current_user.role != 'admin':
        flash('Unauthorized access', 'error')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("SELECT * FROM students ORDER BY name")
    students = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('manage-students.html', students=students)

@app.route('/admin/edit-student/<student_id>', methods=['GET', 'POST'])
@login_required
def edit_student(student_id):
    if not hasattr(current_user, 'role') or current_user.role != 'admin':
        flash('Unauthorized access', 'error')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    if not conn:
        flash('Database connection failed', 'error')
        return redirect(url_for('manage_students'))
    
    cursor = conn.cursor(dictionary=True)
    
    try:
        if request.method == 'POST':
            name = request.form.get('name')
            email = request.form.get('email')
            department = request.form.get('department')
            semester = request.form.get('semester')
            section = request.form.get('section')
            password = request.form.get('password')
            
            if password:
                hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
                cursor.execute("""
                    UPDATE students SET name = %s, email = %s, department = %s, 
                    semester = %s, section = %s, password = %s
                    WHERE student_id = %s
                """, (name, email, department, semester, section, hashed_password, student_id))
            else:
                cursor.execute("""
                    UPDATE students SET name = %s, email = %s, department = %s, 
                    semester = %s, section = %s
                    WHERE student_id = %s
                """, (name, email, department, semester, section, student_id))
            
            conn.commit()
            flash('Student updated successfully', 'success')
            return redirect(url_for('manage_students'))
        
        cursor.execute("SELECT * FROM students WHERE student_id = %s", (student_id,))
        student = cursor.fetchone()
        
        if not student:
            flash('Student not found', 'error')
            return redirect(url_for('manage_students'))
        
        cursor.execute("SELECT DISTINCT department FROM teachers")
        departments = [row['department'] for row in cursor.fetchall()]
        
        return render_template('edit-student.html', student=student, departments=departments)
        
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        
    finally:
        cursor.close()
        conn.close()
    
    return redirect(url_for('manage_students'))

@app.route('/admin/delete-student/<student_id>', methods=['POST'])
@login_required
def delete_student(student_id):
    if not hasattr(current_user, 'role') or current_user.role != 'admin':
        flash('Unauthorized access', 'error')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    if not conn:
        flash('Database connection failed', 'error')
        return redirect(url_for('manage_students'))
    
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT id FROM students WHERE student_id = %s", (student_id,))
        result = cursor.fetchone()
        if not result:
            flash('Student not found', 'error')
            return redirect(url_for('manage_students'))
        
        internal_id = result[0]
        
        cursor.execute("DELETE FROM attendance WHERE student_id = %s", (internal_id,))
        
        cursor.execute("DELETE FROM students WHERE id = %s", (internal_id,))
        
        conn.commit()
        flash('Student deleted successfully', 'success')
        
    except Exception as e:
        flash(f'Error deleting student: {str(e)}', 'error')
        
    finally:
        cursor.close()
        conn.close()
    
    return redirect(url_for('manage_students'))

@app.route('/teacher-dashboard')
@login_required
def teacher_dashboard():
    if not current_user.role == 'teacher':
        flash('Unauthorized access', 'error')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    try:
        # Get teacher's courses
        cursor.execute("""
            SELECT c.* FROM courses c
            JOIN teachers t ON c.teacher_id = t.id
            WHERE t.teacher_id = %s
        """, (current_user.user_id,))
        
        courses = cursor.fetchall()

        # Get mentee students with safe handling of no mentorship table
        try:
            cursor.execute("""
                SELECT s.* 
                FROM students s
                JOIN mentorship m ON s.id = m.student_id
                JOIN teachers t ON m.mentor_id = t.id
                WHERE t.teacher_id = %s
            """, (current_user.user_id,))
            mentee_students = cursor.fetchall()
        except Exception as e:
            print(f"Error fetching mentees: {str(e)}")
            mentee_students = []
        
        return render_template('teacher-dashboard.java',  # Changed from .html to .java
                         courses=courses,
                         mentee_students=mentee_students)
                             
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('login'))
        
    finally:
        cursor.close()
        conn.close()

qr_sessions = {}

def generate_random_code(length=6):
    """Generate a random alphanumeric code"""
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))

@app.route('/qr-attendance/<int:course_id>', methods=['GET', 'POST'],endpoint='qr_attendance')
@login_required
def qr_attendance(course_id):
    if not hasattr(current_user, 'role') or current_user.role != 'teacher':
        flash('Unauthorized access', 'error')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    if not conn:
        flash('Database connection failed', 'error')
        return redirect(url_for('teacher_dashboard'))
        
    cursor = conn.cursor(dictionary=True)
    
    try:

        cursor.execute("""
            SELECT c.*, t.id as teacher_id 
            FROM courses c
            JOIN teachers t ON c.teacher_id = t.id
            WHERE c.id = %s AND t.teacher_id = %s
        """, (course_id, current_user.user_id))
        
        course = cursor.fetchone()
        if not course:
            flash('Course not found or unauthorized', 'error')
            return redirect(url_for('teacher_dashboard'))
        
        if 'name' in course and 'course_name' not in course:
            course['course_name'] = course['name']
        if 'code' in course and 'course_code' not in course:
            course['course_code'] = course['code']
        if 'course_name' in course and 'name' not in course:
            course['name'] = course['course_name']
            
        if request.method == 'POST':
            
            attendance_date = request.form.get('date')
            expiry_minutes = int(request.form.get('expiry_minutes', 5))
            
            session_id = generate_random_code(10)
            
            attendance_code = generate_random_code(6)
            
            expires_at = datetime.now() + timedelta(minutes=expiry_minutes)
            
            qr_sessions[session_id] = {
                'course_id': course_id,
                'expires_at': expires_at,
                'code': attendance_code,
                'teacher_id': course['teacher_id'],
                'date': attendance_date,
                'course_name': course.get('course_name', course.get('name', 'Unknown Course'))
            }
            
            # Create a direct URL to the attendance page
            # Use request.host_url to get the base URL including hostname/IP
            # This ensures it works across devices on the same network
            base_url = request.host_url.rstrip('/')
            attendance_url = f"{base_url}/attendance-page/{session_id}"
            
            # Create QR code with the direct URL
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            qr.add_data(attendance_url)
            qr.make(fit=True)
            
            img = qr.make_image(fill_color="black", back_color="white")
            
            # Convert to base64 for display
            buffered = io.BytesIO()
            img.save(buffered)
            img_str = base64.b64encode(buffered.getvalue()).decode()
            
            # Get students for this course
            cursor.execute("""
                SELECT s.* 
                FROM students s
                WHERE s.department = %s AND s.semester = %s
                ORDER BY s.name
            """, (course['department'], course['semester']))
            
            students = cursor.fetchall()
            
            return render_template('qr-attendance.html', 
                                   course=course, 
                                   students=students,
                                   qr_image=img_str,
                                   session_id=session_id,
                                   attendance_code=attendance_code,
                                   attendance_url=attendance_url,
                                   expiry_time=expires_at.strftime('%H:%M:%S'),
                                   attendance_date=attendance_date)
        
        # Default GET request - show form to generate QR
        from datetime import date
        today = date.today().strftime('%Y-%m-%d')
        
        return render_template('generate-qr.html', course=course, today=today)
        
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('teacher_dashboard'))
        
    finally:
        cursor.close()
        conn.close()

@app.route('/generate-qr/<int:course_id>', methods=['GET', 'POST'])
def generate_qr(course_id):
    # This can just call your qr_attendance function
    return qr_attendance(course_id)        

# New attendance page that students can access directly from QR code
@app.route('/attendance-page/<session_id>', methods=['GET', 'POST'])
def attendance_page(session_id):
    """Endpoint for students to access via QR code scan"""
    # First check if session exists and is valid
    if session_id not in qr_sessions:
        return render_template('attendance-error.html', 
                               error="Invalid or expired QR code",
                               show_manual_link=True)
    
    session_data = qr_sessions[session_id]
    
    # Check if session has expired
    if datetime.now() > session_data['expires_at']:
        return render_template('attendance-error.html', 
                               error="This attendance session has expired",
                               show_manual_link=True)
    
    # For a GET request, show the attendance form
    if request.method == 'GET':
        course_name = session_data.get('course_name', 'Unknown Course')
        attendance_code = session_data['code']
        return render_template('attendance-form.html', 
                               session_id=session_id,
                               course_name=course_name,
                               attendance_code=attendance_code)
    
    # For a POST request, process the attendance
    student_id = request.form.get('student_id')
    
    # Connect to database
    conn = get_db_connection()
    if not conn:
        return render_template('attendance-error.html', 
                               error="Database connection failed",
                               show_manual_link=True)
    
    cursor = conn.cursor(dictionary=True)
    
    try:
        # Get student internal ID
        cursor.execute("SELECT id FROM students WHERE student_id = %s", (student_id,))
        student = cursor.fetchone()
        
        if not student:
            return render_template('attendance-form.html',
                                  session_id=session_id,
                                  error="Student ID not found",
                                  course_name=session_data.get('course_name', 'Unknown Course'),
                                  attendance_code=session_data['code'])
        
        student_internal_id = student['id']
        
        # Check if already marked attendance
        cursor.execute("""
            SELECT * FROM attendance 
            WHERE student_id = %s AND course_id = %s AND date = %s
        """, (student_internal_id, session_data['course_id'], session_data['date']))
        
        if cursor.fetchone():
            return render_template('attendance-successful.html',
                                   message="Your attendance was already marked for today")
        else:
            # Mark attendance
            cursor.execute("""
                INSERT INTO attendance 
                (student_id, course_id, date, status, marked_by, remarks)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                student_internal_id, 
                session_data['course_id'], 
                session_data['date'], 
                'present', 
                session_data['teacher_id'],
                'Marked via QR code'
            ))
            
            conn.commit()
            return render_template('attendance-successful.html',
                                  message="Your attendance has been successfully recorded")
    
    except Exception as e:
        return render_template('attendance-error.html', 
                               error=f"Error marking attendance: {str(e)}",
                               show_manual_link=True)
    
    finally:
        cursor.close()
        conn.close()

# Maintain backward compatibility with the manual attendance entry
@app.route('/manual-attendance', methods=['GET', 'POST'])
def manual_attendance():
    """Endpoint for students to submit attendance manually with a code"""
    if request.method == 'POST':
        student_id = request.form.get('student_id')
        attendance_code = request.form.get('attendance_code')
        
        # Validate the attendance code exists and is active
        valid_session = None
        session_id = None
        for sess_id, sess_data in qr_sessions.items():
            if sess_data['code'] == attendance_code:
                if datetime.now() <= sess_data['expires_at']:
                    valid_session = sess_data
                    session_id = sess_id
                    break
                else:
                    flash('Attendance code has expired', 'error')
                    return render_template('manual-attendance.html')
        
        if not valid_session:
            flash('Invalid attendance code', 'error')
            return render_template('manual-attendance.html')
            
        conn = get_db_connection()
        if not conn:
            flash('Database connection failed', 'error')
            return render_template('manual-attendance.html')
            
        cursor = conn.cursor(dictionary=True)
        
        try:
            # Get student internal ID
            cursor.execute("SELECT id FROM students WHERE student_id = %s", (student_id,))
            student = cursor.fetchone()
            
            if not student:
                flash('Student ID not found', 'error')
                return render_template('manual-attendance.html')
            
            student_internal_id = student['id']
            
            # Check if already marked attendance
            cursor.execute("""
                SELECT * FROM attendance 
                WHERE student_id = %s AND course_id = %s AND date = %s
            """, (student_internal_id, valid_session['course_id'], valid_session['date']))
            
            if cursor.fetchone():
                flash('Attendance already marked for today', 'info')
            else:
                # Mark attendance
                cursor.execute("""
                    INSERT INTO attendance 
                    (student_id, course_id, date, status, marked_by, remarks)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (
                    student_internal_id, 
                    valid_session['course_id'], 
                    valid_session['date'], 
                    'present', 
                    valid_session['teacher_id'],
                    'Marked via attendance code'
                ))
                
                conn.commit()
                flash('Attendance marked successfully', 'success')
            
            # If student is logged in, redirect to dashboard
            if current_user.is_authenticated and hasattr(current_user, 'role') and current_user.role == 'student':
                return redirect(url_for('student_dashboard'))
            else:
                return render_template('attendance-successful.html', message='Attendance marked successfully')
                
        except Exception as e:
            flash(f'Error marking attendance: {str(e)}', 'error')
            
        finally:
            cursor.close()
            conn.close()
            
        return render_template('manual-attendance.html')
    
    # GET request - show form to enter student ID and code
    return render_template('manual-attendance.html')

@app.route('/attendance-reports/', defaults={'course_id': None}, methods=['GET'])
@app.route('/attendance-reports/<course_id>', methods=['GET'])
@login_required
def attendance_reports(course_id):
    if not hasattr(current_user, 'role') or current_user.role != 'teacher':
        flash('Unauthorized access', 'error')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    if not conn:
        flash('Database connection failed', 'error')
        return redirect(url_for('teacher_dashboard'))
        
    cursor = conn.cursor(dictionary=True)
    
    try:
        if course_id:
            # Verify the teacher owns this course
            cursor.execute("""
                SELECT c.*, t.id as teacher_id 
                FROM courses c
                JOIN teachers t ON c.teacher_id = t.id
                WHERE c.id = %s AND t.teacher_id = %s
            """, (course_id, current_user.user_id))
            
            course = cursor.fetchone()
            if not course:
                flash('Course not found or unauthorized', 'error')
                return redirect(url_for('teacher_dashboard'))
            
            # Get attendance data for the specific course
            cursor.execute("""
                SELECT a.*, s.name as student_name, s.student_id as student_number
                FROM attendance a
                JOIN students s ON a.student_id = s.id
                WHERE a.course_id = %s
                ORDER BY a.date DESC, s.name
            """, (course_id,))
            
            attendance_records = cursor.fetchall()
            
            return render_template('attendance-reports.html', 
                                  course=course, 
                                  attendance_records=attendance_records)
        else:
            # Get all courses for this teacher
            cursor.execute("""
                SELECT c.* 
                FROM courses c
                JOIN teachers t ON c.teacher_id = t.id
                WHERE t.teacher_id = %s
            """, (current_user.user_id,))
            
            courses = cursor.fetchall()
            
            return render_template('attendance-reports-list.html', courses=courses)
    
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('teacher_dashboard'))
        
    finally:
        cursor.close()
        conn.close()

@app.route('/api/check-session/<session_id>', methods=['GET'])
def check_session(session_id):
    """API to check if a session is still valid"""
    try:
        if session_id in qr_sessions:
            session_data = qr_sessions[session_id]
            expires_at = session_data['expires_at']
            
            # Check if session is still valid
            is_valid = datetime.now() <= expires_at
            
            return jsonify({
                'valid': is_valid,
                'expires_at': expires_at.strftime('%Y-%m-%d %H:%M:%S') if is_valid else None,
                'course_name': session_data.get('course_name', 'Unknown Course') if is_valid else None
            })
        
        return jsonify({'valid': False})
    except Exception as e:
        # Add proper error handling
        return jsonify({'valid': False, 'error': str(e)})

# Background task to clean up expired sessions
def cleanup_expired_sessions():
    """Remove expired sessions from memory"""
    current_time = datetime.now()
    expired_keys = [
        k for k, v in qr_sessions.items() 
        if current_time > v['expires_at']
    ]
    
    for key in expired_keys:
        del qr_sessions[key]


@app.route('/take-attendance/<course_id>', methods=['GET', 'POST'])
@login_required
def take_attendance(course_id):
    if not hasattr(current_user, 'role') or current_user.role != 'teacher':
        flash('Unauthorized access', 'error')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    if not conn:
        flash('Database connection failed', 'error')
        return redirect(url_for('teacher_dashboard'))
        
    cursor = conn.cursor(dictionary=True)
    
    try:
        # First verify the teacher owns this course
        cursor.execute("""
            SELECT c.*, t.id as teacher_id 
            FROM courses c
            JOIN teachers t ON c.teacher_id = t.id
            WHERE c.id = %s AND t.teacher_id = %s
        """, (course_id, current_user.user_id))
        
        course = cursor.fetchone()
        if not course:
            flash('Course not found or unauthorized', 'error')
            return redirect(url_for('teacher_dashboard'))
            
        if request.method == 'POST':
            date = request.form.get('date')
            attendance_data = request.form.getlist('attendance[]')
            student_ids = request.form.getlist('student_id[]')
            remarks = request.form.getlist('remarks[]')
            
            # Delete existing attendance for this date and course
            cursor.execute("""
                DELETE FROM attendance 
                WHERE course_id = %s AND date = %s
            """, (course_id, date))
            
            # Insert new attendance records
            for student_id, status, remark in zip(student_ids, attendance_data, remarks):
                cursor.execute("""
                    INSERT INTO attendance 
                    (student_id, course_id, date, status, marked_by, remarks)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (student_id, course_id, date, status, course['teacher_id'], remark))
            
            conn.commit()
            flash('Attendance recorded successfully', 'success')
            return redirect(url_for('view_attendance', course_id=course_id))
        
        # Get students for this course (based on department and semester)
        cursor.execute("""
            SELECT s.* 
            FROM students s
            WHERE s.department = %s AND s.semester = %s
            ORDER BY s.name
        """, (course['department'], course['semester']))
        
        students = cursor.fetchall()
        
        # Check for existing attendance data for today
        from datetime import date
        today = date.today().strftime('%Y-%m-%d')
        
        # Initialize empty attendance information
        present_students = []
        attendance_remarks = {}
        
        # Get any existing attendance data for this date
        cursor.execute("""
            SELECT student_id, status, remarks
            FROM attendance
            WHERE course_id = %s AND date = %s
        """, (course_id, today))
        
        for row in cursor.fetchall():
            if row['status'] == 'present':
                present_students.append(row['student_id'])
            attendance_remarks[row['student_id']] = row['remarks']
        
        # Get session_id and attendance_code if needed for QR functionality
        session_id = request.args.get('session_id')
        attendance_code = None
        
        # If there's a session_id from QR, get the code if needed
        if session_id and session_id in qr_sessions:
            attendance_code = qr_sessions[session_id].get('code')
        
        return render_template('take-attendance.html', 
                               course=course, 
                               students=students, 
                               today=today,
                               present_students=present_students,
                               attendance_remarks=attendance_remarks,
                               session_id=session_id,
                               attendance_code=attendance_code)
        
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('teacher_dashboard'))
    
    finally:
        cursor.close()
        conn.close()

@app.route('/view-attendance/<course_id>')
@login_required
def view_attendance(course_id):
    if not hasattr(current_user, 'role') or current_user.role != 'teacher':
        flash('Unauthorized access', 'error')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    try:
        # Verify teacher owns this course
        cursor.execute("""
            SELECT c.*, t.id as teacher_id 
            FROM courses c
            JOIN teachers t ON c.teacher_id = t.id
            WHERE c.id = %s AND t.teacher_id = %s
        """, (course_id, current_user.user_id))
        
        course = cursor.fetchone()
        if not course:
            flash('Course not found or unauthorized', 'error')
            return redirect(url_for('teacher_dashboard'))
        
        # Get attendance records
        cursor.execute("""
            SELECT 
                s.name as student_name,
                s.student_id,
                a.date,
                a.status,
                a.remarks
            FROM attendance a
            JOIN students s ON a.student_id = s.id
            WHERE a.course_id = %s
            ORDER BY a.date DESC, s.name
        """, (course_id,))
        
        attendance_records = cursor.fetchall()
        return render_template('view-attendance.html', course=course, attendance_records=attendance_records)
        
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('teacher_dashboard'))
        
    finally:
        cursor.close()
        conn.close()

@app.route('/add-marks/<course_id>', methods=['GET', 'POST'])
@login_required
def add_marks(course_id):
    if not hasattr(current_user, 'role') or current_user.role != 'teacher':
        flash('Unauthorized access', 'error')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    if not conn:
        flash('Database connection failed', 'error')
        return redirect(url_for('teacher_dashboard'))
        
    cursor = conn.cursor(dictionary=True)
    
    try:
        # First verify the teacher owns this course
        cursor.execute("""
            SELECT c.*, t.id as teacher_id 
            FROM courses c
            JOIN teachers t ON c.teacher_id = t.id
            WHERE c.id = %s AND t.teacher_id = %s
        """, (course_id, current_user.user_id))
        
        course = cursor.fetchone()
        if not course:
            flash('Course not found or unauthorized', 'error')
            return redirect(url_for('teacher_dashboard'))
            
        if request.method == 'POST':
            student_ids = request.form.getlist('student_id[]')
            iat1_marks = request.form.getlist('iat1_marks[]')
            iat2_marks = request.form.getlist('iat2_marks[]')
            assignment1_marks = request.form.getlist('assignment1_marks[]')
            assignment2_marks = request.form.getlist('assignment2_marks[]')
            
            # Insert or update marks for each student
            for idx, student_id in enumerate(student_ids):
                # Try to update existing record first
                cursor.execute("""
                    INSERT INTO marks 
                    (student_id, course_id, iat1_marks, iat2_marks, assignment1_marks, assignment2_marks)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON DUPLICATE KEY UPDATE 
                    iat1_marks = VALUES(iat1_marks),
                    iat2_marks = VALUES(iat2_marks),
                    assignment1_marks = VALUES(assignment1_marks),
                    assignment2_marks = VALUES(assignment2_marks)
                """, (
                    student_id, 
                    course_id, 
                    float(iat1_marks[idx]) if iat1_marks[idx] else 0, 
                    float(iat2_marks[idx]) if iat2_marks[idx] else 0,
                    float(assignment1_marks[idx]) if assignment1_marks[idx] else 0,
                    float(assignment2_marks[idx]) if assignment2_marks[idx] else 0
                ))
            
            conn.commit()
            flash('Marks updated successfully', 'success')
            return redirect(url_for('view_marks', course_id=course_id))
        
        # Get students for this course (based on department and semester)
        cursor.execute("""
            SELECT s.*, m.iat1_marks, m.iat2_marks, m.assignment1_marks, m.assignment2_marks 
            FROM students s
            LEFT JOIN marks m ON s.id = m.student_id AND m.course_id = %s
            WHERE s.department = %s AND s.semester = %s
            ORDER BY s.name
        """, (course_id, course['department'], course['semester']))
        
        students = cursor.fetchall()
        
        return render_template('add-marks.html', course=course, students=students)
        
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('teacher_dashboard'))
        
    finally:
        cursor.close()
        conn.close()
        

@app.route('/view-marks/<course_id>')
@login_required
def view_marks(course_id):
    if not hasattr(current_user, 'role') or current_user.role != 'teacher':
        flash('Unauthorized access', 'error')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    try:
        # Verify teacher owns this course
        cursor.execute("""
            SELECT c.*, t.id as teacher_id 
            FROM courses c
            JOIN teachers t ON c.teacher_id = t.id
            WHERE c.id = %s AND t.teacher_id = %s
        """, (course_id, current_user.user_id))
        
        course = cursor.fetchone()
        if not course:
            flash('Course not found or unauthorized', 'error')
            return redirect(url_for('teacher_dashboard'))
        
        # Get marks records
        cursor.execute("""
            SELECT 
                s.name as student_name,
                s.student_id,
                m.iat1_marks,
                m.iat2_marks,
                m.assignment1_marks,
                m.assignment2_marks,
                (m.iat1_marks/4 + m.iat2_marks/4 + m.assignment1_marks + m.assignment2_marks) as total_marks
            FROM students s
            LEFT JOIN marks m ON s.id = m.student_id AND m.course_id = %s
            WHERE s.department = %s AND s.semester = %s
            ORDER BY s.name
        """, (course_id, course['department'], course['semester']))
        
        marks_records = cursor.fetchall()
        return render_template('view-marks.html', course=course, marks_records=marks_records)
        
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('teacher_dashboard'))
        
    finally:
        cursor.close()
        conn.close()        


# Update the student_dashboard route in app.py:

@app.route('/student-dashboard')
@login_required
def student_dashboard():
    if not hasattr(current_user, 'role') or current_user.role != 'student':
        flash('Unauthorized access', 'error')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    try:
        # Fetch student details and mentor information
        cursor.execute("""
            SELECT s.*, t.name as mentor_name, t.email as mentor_email 
            FROM students s
            LEFT JOIN mentorship m ON s.id = m.student_id
            LEFT JOIN teachers t ON m.mentor_id = t.id
            WHERE s.id = %s
        """, (current_user.id,))
        student_details = cursor.fetchone()
        
        # Fetch mentor messages
        cursor.execute("""
            SELECT n.*, t.name as mentor_name, DATE_FORMAT(n.created_at, '%Y-%m-%d %H:%i') as formatted_date
            FROM mentor_notifications n
            JOIN teachers t ON n.mentor_id = t.id
            WHERE n.student_id = %s
            ORDER BY n.created_at DESC
            LIMIT 5
        """, (current_user.id,))
        mentor_messages = cursor.fetchall()

        # Initialize variables with default values in case queries return no results
        overall_present = 0
        overall_absent = 0
        overall_late = 0
        overall_excused = 0
        attendance_summary = []
        marks_data = []
        
        # Fetch overall attendance summary
        cursor.execute("""
            SELECT 
                SUM(CASE WHEN status = 'present' THEN 1 ELSE 0 END) AS overall_present,
                SUM(CASE WHEN status = 'absent' THEN 1 ELSE 0 END) AS overall_absent,
                SUM(CASE WHEN status = 'late' THEN 1 ELSE 0 END) AS overall_late,
                SUM(CASE WHEN status = 'excused' THEN 1 ELSE 0 END) AS overall_excused
            FROM attendance
            WHERE student_id = %s
        """, (current_user.id,))
        attendance_result = cursor.fetchone()
        
        if attendance_result:
            overall_present = attendance_result['overall_present'] or 0
            overall_absent = attendance_result['overall_absent'] or 0
            overall_late = attendance_result['overall_late'] or 0
            overall_excused = attendance_result['overall_excused'] or 0
        
        # Fetch course-wise attendance summary
        cursor.execute("""
            SELECT 
                c.course_name,
                SUM(CASE WHEN a.status = 'present' THEN 1 ELSE 0 END) AS present_count,
                SUM(CASE WHEN a.status = 'absent' THEN 1 ELSE 0 END) AS absent_count,
                SUM(CASE WHEN a.status = 'late' THEN 1 ELSE 0 END) AS late_count,
                COUNT(*) AS total_classes
            FROM attendance a
            JOIN courses c ON a.course_id = c.id
            WHERE a.student_id = %s
            GROUP BY c.course_name
        """, (current_user.id,))
        attendance_summary = cursor.fetchall()
        
        # Fetch marks data
        cursor.execute("""
            SELECT 
                c.course_name,
                m.iat1_marks,
                m.iat2_marks,
                m.assignment1_marks,
                m.assignment2_marks,
                (m.iat1_marks/4 + m.iat2_marks/4 + m.assignment1_marks + m.assignment2_marks) as total_marks
            FROM marks m
            JOIN courses c ON m.course_id = c.id
            WHERE m.student_id = %s
        """, (current_user.id,))
        marks_data = cursor.fetchall()
        
        return render_template('student-dashboard.java', 
                             current_user=current_user,
                             student_details=student_details,
                             mentor_messages=mentor_messages,
                             overall_present=overall_present,
                             overall_absent=overall_absent,
                             overall_late=overall_late,
                             overall_excused=overall_excused,
                             attendance_summary=attendance_summary,
                             marks_data=marks_data)
                             
    except Exception as e:
        flash(f'Error retrieving data: {str(e)}', 'error')
        return redirect(url_for('login'))
        
    finally:
        cursor.close()
        conn.close()

    
    return redirect(url_for('index'))

@app.route('/mark-attendance', methods=['POST'])
@login_required
def mark_attendance():
    if request.method == 'POST':
        attendance_code = request.form.get('attendance_code')
        
        if not attendance_code:
            return jsonify({"success": False, "message": "Attendance code is required"}), 400
        
        try:
            # Create a simple record in the attendance table
            conn = get_db_connection()
            if not conn:
                return jsonify({"success": False, "message": "Database connection failed"}), 500
            
            cursor = conn.cursor(dictionary=True)
            
            # Find the course associated with the attendance code
            # This part needs to be implemented based on how you store attendance codes
            # For example:
            # cursor.execute("SELECT course_id FROM attendance_codes WHERE code = %s", (attendance_code,))
            # course_result = cursor.fetchone()
            # if not course_result:
            #     return jsonify({"success": False, "message": "Invalid attendance code"}), 400
            # course_id = course_result['course_id']
            
            # For this example, let's assume you have a way to get the course_id
            course_id = 1  # Replace with actual course_id lookup logic
            
            # Insert directly into attendance table
            # Using the correct field names from your schema
            cursor.execute("""
                INSERT INTO attendance (student_id, course_id, date, status, remarks) 
                VALUES (%s, %s, %s, %s, %s)
            """, (current_user.id, course_id, datetime.now().date(), 'present', f"Code: {attendance_code}"))
            
            conn.commit()
            cursor.close()
            conn.close()
            
            return jsonify({"success": True, "message": "Attendance marked successfully!"}), 200
            
        except Exception as e:
            if 'conn' in locals() and conn:
                try:
                    conn.rollback()
                    cursor.close()
                    conn.close()
                except:
                    pass
            return jsonify({"success": False, "message": f"Database error: {str(e)}"}), 500
    
    return jsonify({"success": False, "message": "Invalid request"}), 400

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

# Add these new routes after existing routes
@app.route('/admin/assign-mentors', methods=['GET', 'POST'])
@login_required
def assign_mentors():
    if not current_user.role == 'admin':
        flash('Unauthorized access', 'error')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    if request.method == 'POST':
        mentor_id = request.form.get('mentor_id')
        student_ids = request.form.getlist('student_ids')
        
        try:
            # First, get the teacher's ID from teachers table
            cursor.execute("SELECT id FROM teachers WHERE teacher_id = %s", (mentor_id,))
            teacher = cursor.fetchone()
            
            if teacher:
                for student_id in student_ids:
                    # Remove any existing mentor assignment for this student
                    cursor.execute("""
                        DELETE FROM mentorship 
                        WHERE student_id = %s
                    """, (student_id,))
                    
                    # Insert new mentor assignment
                    cursor.execute("""
                        INSERT INTO mentorship (mentor_id, student_id)
                        VALUES (%s, %s)
                    """, (teacher['id'], student_id))
                
                conn.commit()
                flash('Mentors assigned successfully!', 'success')
            else:
                flash('Invalid mentor selected', 'error')
                
        except Exception as e:
            conn.rollback()
            flash(f'Error assigning mentors: {str(e)}', 'error')
            print(f"Error: {str(e)}")  # For debugging
    
    # Get all teachers and unassigned students
    try:
        cursor.execute("""
            SELECT id, name, teacher_id, email, department 
            FROM teachers 
            ORDER BY name
        """)
        mentors = cursor.fetchall()
        
        cursor.execute("""
            SELECT s.id, s.name, s.student_id, s.department, s.semester,
                   t.name as current_mentor 
            FROM students s
            LEFT JOIN mentorship m ON s.id = m.student_id
            LEFT JOIN teachers t ON m.mentor_id = t.id
            ORDER BY s.name
        """)
        students = cursor.fetchall()
        
    except Exception as e:
        flash(f'Error fetching data: {str(e)}', 'error')
        print(f"Error: {str(e)}")  # For debugging
        mentors = []
        students = []
    
    finally:
        cursor.close()
        conn.close()
    
    return render_template('assign-mentors.java', mentors=mentors, students=students)

@app.route('/mentor-dashboard')
@login_required
def mentor_dashboard():
    if not current_user.role == 'teacher':
        flash('Unauthorized access', 'error')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    try:
        # First get the teacher's database ID
        cursor.execute("""
            SELECT id 
            FROM teachers 
            WHERE teacher_id = %s
        """, (current_user.user_id,))
        teacher = cursor.fetchone()
        
        if not teacher:
            flash('Teacher record not found', 'error')
            return redirect(url_for('teacher_dashboard'))
        
        # Get mentee students with their notifications
        cursor.execute("""
            SELECT 
                s.id, s.student_id, s.name, s.department, s.semester,
                m.id as mentorship_id,
                JSON_ARRAYAGG(
                    JSON_OBJECT(
                        'message', n.message,
                        'created_at', DATE_FORMAT(n.created_at, '%%Y-%%m-%%d %%H:%%i')
                    )
                ) as notifications
            FROM students s
            INNER JOIN mentorship m ON s.id = m.student_id
            LEFT JOIN mentor_notifications n ON s.id = n.student_id AND n.mentor_id = m.mentor_id
            WHERE m.mentor_id = %s
            GROUP BY s.id, s.student_id, s.name, s.department, s.semester, m.id
            ORDER BY s.name
        """, (teacher['id'],))
        
        mentee_students = cursor.fetchall()
        print(f"Found {len(mentee_students)} mentee students") # Debug print
        
        # Process notifications for each student
        for student in mentee_students:
            if student['notifications'] and student['notifications'] != 'null':
                student['notifications'] = json.loads(student['notifications'])
            else:
                student['notifications'] = []
                
        return render_template('mentor-dashboard.java', 
                             mentee_students=mentee_students)
                             
    except Exception as e:
        print(f"Error in mentor dashboard: {str(e)}")  # Debug print
        flash('An error occurred while loading the mentor dashboard', 'error')
        return redirect(url_for('teacher_dashboard'))
        
    finally:
        cursor.close()
        conn.close()

@app.route('/send-mentor-notification', methods=['POST'])
@login_required
def send_mentor_notification():
    if not current_user.role == 'teacher':
        return jsonify({'error': 'Unauthorized'}), 403
    
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400
        
    student_id = data.get('student_id')
    message = data.get('message')
    
    if not student_id or not message:
        return jsonify({'error': 'Missing student_id or message'}), 400
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    try:
        # Get teacher's ID
        cursor.execute("""
            SELECT id FROM teachers WHERE teacher_id = %s
        """, (current_user.user_id,))
        teacher = cursor.fetchone()
        
        if not teacher:
            return jsonify({'error': 'Teacher not found'}), 404
            
        # Verify mentorship exists
        cursor.execute("""
            SELECT id FROM mentorship 
            WHERE mentor_id = %s AND student_id = %s
        """, (teacher['id'], student_id))
        
        if not cursor.fetchone():
            return jsonify({'error': 'Not authorized to send message to this student'}), 403
        
        # Insert notification
        cursor.execute("""
            INSERT INTO mentor_notifications (mentor_id, student_id, message)
            VALUES (%s, %s, %s)
        """, (teacher['id'], student_id, message))
        
        conn.commit()
        return jsonify({
            'success': True,
            'message': 'Notification sent successfully'
        })
        
    except Exception as e:
        print(f"Error sending notification: {str(e)}")  # Debug print
        return jsonify({'error': str(e)}), 500
        
    finally:
        cursor.close()
        conn.close()

@app.route('/teacher/send-notification', methods=['POST'])
@login_required
def send_notification():
    if not current_user.role == 'teacher':
        return jsonify({'error': 'Unauthorized'}), 403
    
    student_id = request.form.get('student_id')
    message = request.form.get('message')
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            INSERT INTO mentor_notifications (mentor_id, student_id, message)
            SELECT m.mentor_id, m.student_id, %s
            FROM mentorship m
            JOIN teachers t ON m.mentor_id = t.id
            WHERE m.student_id = %s AND t.teacher_id = %s
        """, (message, student_id, current_user.user_id))
        
        conn.commit()
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/student/notifications')
@login_required
def student_notifications():
    if not current_user.role == 'student':
        flash('Unauthorized access', 'error')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    try:
        cursor.execute("""
            SELECT 
                n.*,
                t.name as mentor_name,
                DATE_FORMAT(n.created_at, '%Y-%m-%d %H:%i') as formatted_date
            FROM mentor_notifications n
            JOIN teachers t ON n.mentor_id = t.id
            WHERE n.student_id = %s
            ORDER BY n.created_at DESC
        """, (current_user.id,))
        
        notifications = cursor.fetchall()
        
        # Mark notifications as read
        cursor.execute("""
            UPDATE mentor_notifications 
            SET read_status = TRUE 
            WHERE student_id = %s AND read_status = FALSE
        """, (current_user.id,))
        
        conn.commit()
        print(f"Found {len(notifications)} notifications") # Debug print
        return render_template('student-notifications.java', notifications=notifications)
        
    except Exception as e:
        print(f"Error in student notifications: {str(e)}") # Debug print
        flash('Error loading notifications', 'error')
        return redirect(url_for('student_dashboard'))
        
    finally:
        cursor.close()
        conn.close()

@app.route('/send-mentor-message', methods=['POST'])
@login_required
def send_mentor_message():
    if not current_user.role == 'teacher':
        return jsonify({'error': 'Unauthorized'}), 403
        
    data = request.get_json()
    student_id = data.get('student_id')
    message = data.get('message')
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            INSERT INTO mentor_notifications 
            (mentor_id, student_id, message) 
            VALUES (
                (SELECT id FROM teachers WHERE teacher_id = %s),
                %s,
                %s
            )
        """, (current_user.user_id, student_id, message))
        
        conn.commit()
        return jsonify({'success': True})
        
    except Exception as e:
        conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        cursor.close()
        conn.close()