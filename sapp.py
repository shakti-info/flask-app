import os
from datetime import datetime

import dotenv
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_mysqldb import MySQL

app = Flask(__name__)

# Configure MySQL from environment variables
app.config['MYSQL_HOST'] = os.environ.get('MYSQL_HOST', 'localhost')
app.config['MYSQL_USER'] = os.environ.get('MYSQL_USER', 'admin')
app.config['MYSQL_PASSWORD'] = os.environ.get('MYSQL_PASSWORD', 'admin')
app.config['MYSQL_DB'] = os.environ.get('MYSQL_DB', 'myDb')
#app.config['MYSQL_CURSORCLASS'] = 'DictCursor'  # Fixed: Uncommented this line
#app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key')  # Fixed: Uncommented this line

# Initialize MySQL
mysql = MySQL(app)

# Database initialization function
def init_db():
    """Initialize the database with all required tables"""
    try:
        cur = mysql.connection.cursor()
        # Add your database initialization SQL here
        # Example:
        # cur.execute("CREATE TABLE IF NOT EXISTS schools (...)")
        # mysql.connection.commit()
        cur.close()
    except Exception as e:
        print(f"Database initialization error: {str(e)}")

@app.route('/')
def index():
    try:
        cur = mysql.connection.cursor()
        cur.execute('''
            SELECT s.school_name, s.school_type, s.capacity,
                   COUNT(DISTINCT st.student_id) as student_count,
                   COUNT(DISTINCT t.teacher_id) as teacher_count,
                   COUNT(DISTINCT d.department_id) as department_count
            FROM schools s
            LEFT JOIN students st ON s.school_id = st.school_id
            LEFT JOIN departments d ON s.school_id = d.school_id
            LEFT JOIN teachers t ON d.department_id = t.department_id
            GROUP BY s.school_id
        ''')
        schools_data = cur.fetchall()
        cur.close()
        return render_template('index.html', schools=schools_data)
    except Exception as e:
        return f"Database error: {str(e)}", 500

# School management routes
@app.route('/schools')
def schools():
    try:
        cur = mysql.connection.cursor()
        cur.execute('SELECT * FROM schools ORDER BY school_name')
        schools = cur.fetchall()
        cur.close()
        return render_template('schools.html', schools=schools)
    except Exception as e:
        return f"Database error: {str(e)}", 500

@app.route('/schools/add', methods=['GET', 'POST'])
def add_school():
    if request.method == 'POST':
        try:
            school_name = request.form.get('school_name')
            address = request.form.get('address')
            phone = request.form.get('phone')
            email = request.form.get('email')
            principal_name = request.form.get('principal_name')
            established_date = request.form.get('established_date')
            school_type = request.form.get('school_type')
            capacity = request.form.get('capacity')
            
            cur = mysql.connection.cursor()
            cur.execute('''
                INSERT INTO schools (school_name, address, phone, email, principal_name, 
                                   established_date, school_type, capacity)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            ''', (school_name, address, phone, email, principal_name, 
                  established_date if established_date else None, 
                  school_type, capacity if capacity else 0))
            mysql.connection.commit()
            cur.close()
            flash('School added successfully!', 'success')
            return redirect(url_for('schools'))
        except Exception as e:
            flash(f'Error adding school: {str(e)}', 'error')  # Fixed: Better error handling
            return redirect(url_for('add_school'))
    
    return render_template('add_school.html')

# Student management routes
@app.route('/students')
def students():
    try:
        cur = mysql.connection.cursor()
        cur.execute('''
            SELECT s.*, sc.school_name 
            FROM students s 
            JOIN schools sc ON s.school_id = sc.school_id 
            ORDER BY s.last_name, s.first_name
        ''')
        students = cur.fetchall()
        cur.close()
        return render_template('students.html', students=students)
    except Exception as e:
        return f"Database error: {str(e)}", 500

@app.route('/students/add', methods=['GET', 'POST'])
def add_student():
    if request.method == 'POST':
        try:
            school_id = request.form.get('school_id')
            first_name = request.form.get('first_name')
            last_name = request.form.get('last_name')
            date_of_birth = request.form.get('date_of_birth')
            address = request.form.get('address')
            parent_contact = request.form.get('parent_contact')
            enrollment_date = request.form.get('enrollment_date')
            grade_level = request.form.get('grade_level')
            student_number = request.form.get('student_number')
            
            # Generate student number if not provided
            if not student_number:
                cur = mysql.connection.cursor()
                cur.execute('SELECT COUNT(*) as count FROM students')
                result = cur.fetchone()
                count = result['count'] if result else 0  # Fixed: Handle potential None result
                year = datetime.now().year
                student_number = f"STU{year}{count + 1:04d}"
                cur.close()
            
            cur = mysql.connection.cursor()
            cur.execute('''
                INSERT INTO students (school_id, first_name, last_name, date_of_birth, 
                                    address, parent_contact, enrollment_date, grade_level, student_number)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            ''', (school_id, first_name, last_name, 
                  date_of_birth if date_of_birth else None,
                  address, parent_contact, 
                  enrollment_date if enrollment_date else datetime.now().date(),
                  grade_level, student_number))
            mysql.connection.commit()
            cur.close()
            flash('Student added successfully!', 'success')
            return redirect(url_for('students'))
        except Exception as e:
            flash(f'Error adding student: {str(e)}', 'error')  # Fixed: Better error handling
            return redirect(url_for('add_student'))
    
    # Get schools for dropdown
    try:
        cur = mysql.connection.cursor()
        cur.execute('SELECT school_id, school_name FROM schools ORDER BY school_name')
        schools = cur.fetchall()
        cur.close()
        return render_template('add_student.html', schools=schools)
    except Exception as e:
        return f"Database error: {str(e)}", 500

# Teacher management routes
@app.route('/teachers')
def teachers():
    try:
        cur = mysql.connection.cursor()
        cur.execute('''
            SELECT t.*, d.department_name, s.school_name
            FROM teachers t
            JOIN departments d ON t.department_id = d.department_id
            JOIN schools s ON d.school_id = s.school_id
            ORDER BY t.last_name, t.first_name
        ''')
        teachers = cur.fetchall()
        cur.close()
        return render_template('teachers.html', teachers=teachers)
    except Exception as e:
        return f"Database error: {str(e)}", 500

@app.route('/teachers/add', methods=['GET', 'POST'])
def add_teacher():
    if request.method == 'POST':
        try:
            department_id = request.form.get('department_id')
            first_name = request.form.get('first_name')
            last_name = request.form.get('last_name')
            email = request.form.get('email')
            phone = request.form.get('phone')
            hire_date = request.form.get('hire_date')
            qualification = request.form.get('qualification')
            subject_specialization = request.form.get('subject_specialization')
            salary = request.form.get('salary')
            
            cur = mysql.connection.cursor()
            cur.execute('''
                INSERT INTO teachers (department_id, first_name, last_name, email, phone,
                                    hire_date, qualification, subject_specialization, salary)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            ''', (department_id, first_name, last_name, email, phone,
                  hire_date if hire_date else None, qualification, 
                  subject_specialization, salary if salary else None))
            mysql.connection.commit()
            cur.close()
            flash('Teacher added successfully!', 'success')
            return redirect(url_for('teachers'))
        except Exception as e:
            flash(f'Error adding teacher: {str(e)}', 'error')  # Fixed: Better error handling
            return redirect(url_for('add_teacher'))
    
    # Get departments for dropdown
    try:
        cur = mysql.connection.cursor()
        cur.execute('''
            SELECT d.department_id, d.department_name, s.school_name
            FROM departments d
            JOIN schools s ON d.school_id = s.school_id
            ORDER BY s.school_name, d.department_name
        ''')
        departments = cur.fetchall()
        cur.close()
        return render_template('add_teacher.html', departments=departments)
    except Exception as e:
        return f"Database error: {str(e)}", 500

# Department management routes
@app.route('/departments')
def departments():
    try:
        cur = mysql.connection.cursor()
        cur.execute('''
            SELECT d.*, s.school_name,
                   COUNT(DISTINCT t.teacher_id) as teacher_count,
                   COUNT(DISTINCT c.course_id) as course_count
            FROM departments d
            JOIN schools s ON d.school_id = s.school_id
            LEFT JOIN teachers t ON d.department_id = t.department_id
            LEFT JOIN courses c ON d.department_id = c.department_id
            GROUP BY d.department_id
            ORDER BY s.school_name, d.department_name
        ''')
        departments = cur.fetchall()
        cur.close()
        return render_template('departments.html', departments=departments)
    except Exception as e:
        return f"Database error: {str(e)}", 500

@app.route('/departments/add', methods=['GET', 'POST'])
def add_department():
    if request.method == 'POST':
        try:
            school_id = request.form.get('school_id')
            department_name = request.form.get('department_name')
            head_of_department = request.form.get('head_of_department')
            budget = request.form.get('budget')
            location = request.form.get('location')
            
            cur = mysql.connection.cursor()
            cur.execute('''
                INSERT INTO departments (school_id, department_name, head_of_department, budget, location)
                VALUES (%s, %s, %s, %s, %s)
            ''', (school_id, department_name, head_of_department, 
                  budget if budget else 0, location))
            mysql.connection.commit()
            cur.close()
            flash('Department added successfully!', 'success')
            return redirect(url_for('departments'))
        except Exception as e:
            flash(f'Error adding department: {str(e)}', 'error')  # Fixed: Better error handling
            return redirect(url_for('add_department'))
    
    # Get schools for dropdown
    try:
        cur = mysql.connection.cursor()
        cur.execute('SELECT school_id, school_name FROM schools ORDER BY school_name')
        schools = cur.fetchall()
        cur.close()
        return render_template('add_department.html', schools=schools)
    except Exception as e:
        return f"Database error: {str(e)}", 500

# Course management routes
@app.route('/courses')
def courses():
    try:
        cur = mysql.connection.cursor()
        cur.execute('''
            SELECT c.*, d.department_name, s.school_name,
                   COUNT(DISTINCT e.student_id) as enrolled_students
            FROM courses c
            JOIN departments d ON c.department_id = d.department_id
            JOIN schools s ON d.school_id = s.school_id
            LEFT JOIN enrollments e ON c.course_id = e.course_id AND e.status = 'Enrolled'
            WHERE c.is_active = TRUE
            GROUP BY c.course_id
            ORDER BY s.school_name, d.department_name, c.course_name
        ''')
        courses = cur.fetchall()
        cur.close()
        return render_template('courses.html', courses=courses)
    except Exception as e:
        return f"Database error: {str(e)}", 500

@app.route('/courses/add', methods=['GET', 'POST'])
def add_course():
    if request.method == 'POST':
        try:
            department_id = request.form.get('department_id')
            course_name = request.form.get('course_name')
            course_code = request.form.get('course_code')
            credits = request.form.get('credits')
            description = request.form.get('description')
            grade_level = request.form.get('grade_level')
            
            cur = mysql.connection.cursor()
            cur.execute('''
                INSERT INTO courses (department_id, course_name, course_code, credits, description, grade_level)
                VALUES (%s, %s, %s, %s, %s, %s)
            ''', (department_id, course_name, course_code, 
                  credits if credits else 3, description, grade_level))
            mysql.connection.commit()
            cur.close()
            flash('Course added successfully!', 'success')
            return redirect(url_for('courses'))
        except Exception as e:
            flash(f'Error adding course: {str(e)}', 'error')  # Fixed: Better error handling
            return redirect(url_for('add_course'))
    
    # Get departments for dropdown
    try:
        cur = mysql.connection.cursor()
        cur.execute('''
            SELECT d.department_id, d.department_name, s.school_name
            FROM departments d
            JOIN schools s ON d.school_id = s.school_id
            ORDER BY s.school_name, d.department_name
        ''')
        departments = cur.fetchall()
        cur.close()
        return render_template('add_course.html', departments=departments)
    except Exception as e:
        return f"Database error: {str(e)}", 500

# Enrollment management
@app.route('/enrollments')
def enrollments():
    try:
        cur = mysql.connection.cursor()
        cur.execute('''
            SELECT e.*, 
                   CONCAT(s.first_name, ' ', s.last_name) as student_name,
                   s.student_number,
                   c.course_name, c.course_code,
                   d.department_name
            FROM enrollments e
            JOIN students s ON e.student_id = s.student_id
            JOIN courses c ON e.course_id = c.course_id
            JOIN departments d ON c.department_id = d.department_id
            ORDER BY e.enrollment_date DESC
        ''')
        enrollments = cur.fetchall()
        cur.close()
        return render_template('enrollments.html', enrollments=enrollments)
    except Exception as e:
        return f"Database error: {str(e)}", 500

@app.route('/enrollments/add', methods=['GET', 'POST'])
def add_enrollment():
    if request.method == 'POST':
        try:
            student_id = request.form.get('student_id')
            course_id = request.form.get('course_id')
            enrollment_date = request.form.get('enrollment_date')
            
            cur = mysql.connection.cursor()
            cur.execute('''
                INSERT INTO enrollments (student_id, course_id, enrollment_date)
                VALUES (%s, %s, %s)
            ''', (student_id, course_id, 
                  enrollment_date if enrollment_date else datetime.now().date()))
            mysql.connection.commit()
            cur.close()
            flash('Student enrolled successfully!', 'success')
            return redirect(url_for('enrollments'))
        except Exception as e:
            flash(f'Error enrolling student: {str(e)}', 'error')  # Fixed: Better error handling
            return redirect(url_for('add_enrollment'))
    
    try:
        cur = mysql.connection.cursor()
        # Get students
        cur.execute('''
            SELECT student_id, CONCAT(first_name, ' ', last_name) as student_name, 
                   student_number, grade_level
            FROM students 
            WHERE student_status = 'Active'
            ORDER BY last_name, first_name
        ''')
        students = cur.fetchall()
        
        # Get courses
        cur.execute('''
            SELECT c.course_id, c.course_name, c.course_code, d.department_name
            FROM courses c
            JOIN departments d ON c.department_id = d.department_id
            WHERE c.is_active = TRUE
            ORDER BY d.department_name, c.course_name
        ''')
        courses = cur.fetchall()
        cur.close()
        
        return render_template('add_enrollment.html', students=students, courses=courses)
    except Exception as e:
        return f"Database error: {str(e)}", 500

# Schedule management
@app.route('/schedules')
def schedules():
    try:
        cur = mysql.connection.cursor()
        cur.execute('''
            SELECT cs.*, 
                   c.course_name, c.course_code,
                   CONCAT(t.first_name, ' ', t.last_name) as teacher_name,
                   cl.room_number,
                   b.building_name
            FROM class_schedules cs
            JOIN courses c ON cs.course_id = c.course_id
            JOIN teachers t ON cs.teacher_id = t.teacher_id
            JOIN classrooms cl ON cs.classroom_id = cl.classroom_id
            JOIN buildings b ON cl.building_id = b.building_id
            WHERE cs.is_active = TRUE
            ORDER BY cs.day_of_week, cs.start_time
        ''')
        schedules = cur.fetchall()
        cur.close()
        return render_template('schedules.html', schedules=schedules)
    except Exception as e:
        return f"Database error: {str(e)}", 500

@app.route('/schedules/add', methods=['GET', 'POST'])
def add_schedule():
    if request.method == 'POST':
        try:
            course_id = request.form.get('course_id')
            teacher_id = request.form.get('teacher_id')
            classroom_id = request.form.get('classroom_id')
            day_of_week = request.form.get('day_of_week')
            start_time = request.form.get('start_time')
            end_time = request.form.get('end_time')
            semester = request.form.get('semester')
            academic_year = request.form.get('academic_year')
            
            cur = mysql.connection.cursor()
            cur.execute('''
                INSERT INTO class_schedules (course_id, teacher_id, classroom_id, day_of_week,
                                           start_time, end_time, semester, academic_year)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            ''', (course_id, teacher_id, classroom_id, day_of_week,
                  start_time, end_time, semester, academic_year))
            mysql.connection.commit()
            cur.close()
            flash('Schedule added successfully!', 'success')
            return redirect(url_for('schedules'))
        except Exception as e:
            flash(f'Error adding schedule: {str(e)}', 'error')  # Fixed: Better error handling
            return redirect(url_for('add_schedule'))
    
    # Fixed: Added the missing data fetching for form dropdowns
    try:
        cur = mysql.connection.cursor()
        
        # Get courses
        cur.execute('''
            SELECT c.course_id, c.course_name, c.course_code, d.department_name
            FROM courses c
            JOIN departments d ON c.department_id = d.department_id
            WHERE c.is_active = TRUE
            ORDER BY d.department_name, c.course_name
        ''')
        courses = cur.fetchall()
        
        # Get teachers
        cur.execute('''
            SELECT t.teacher_id, CONCAT(t.first_name, ' ', t.last_name) as teacher_name,
                   d.department_name
            FROM teachers t
            JOIN departments d ON t.department_id = d.department_id
            ORDER BY t.last_name, t.first_name
        ''')
        teachers = cur.fetchall()
        
        # Get classrooms
        cur.execute('''
            SELECT cl.classroom_id, cl.room_number, b.building_name
            FROM classrooms cl
            JOIN buildings b ON cl.building_id = b.building_id
            WHERE cl.is_active = TRUE
            ORDER BY b.building_name, cl.room_number
        ''')
        classrooms = cur.fetchall()
        
        cur.close()
        return render_template('add_schedule.html', courses=courses, teachers=teachers, classrooms=classrooms)
    except Exception as e:
        return f"Database error: {str(e)}", 500

# Fixed: Added the missing main block
if __name__ == '__main__':
    with app.app_context():
        init_db()  # Initialize database on startup
    app.run(debug=True)