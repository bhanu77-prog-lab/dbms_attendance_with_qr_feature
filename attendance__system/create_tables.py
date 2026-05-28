
from database import get_db_connection

def create_mentorship_tables():
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        # Create mentorship table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS mentorship (
            id INT AUTO_INCREMENT PRIMARY KEY,
            mentor_id INT,
            student_id INT,
            assigned_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (mentor_id) REFERENCES teachers(id) ON DELETE CASCADE,
            FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
            UNIQUE KEY unique_student_mentor (student_id)
        )
        """)

        # Create mentor_notifications table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS mentor_notifications (
            id INT AUTO_INCREMENT PRIMARY KEY,
            mentor_id INT,
            student_id INT,
            message TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            read_status BOOLEAN DEFAULT FALSE,
            FOREIGN KEY (mentor_id) REFERENCES teachers(id) ON DELETE CASCADE,
            FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
        )
        """)

        conn.commit()
        print("Mentorship tables created successfully!")

    except Exception as e:
        print(f"Error creating tables: {str(e)}")
        conn.rollback()

    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    create_mentorship_tables()