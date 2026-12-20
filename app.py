from flask import Flask, render_template, request, redirect, session, url_for, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
import mysql.connector
import json
from functools import wraps
import os
from dotenv import load_dotenv
load_dotenv()
app = Flask(__name__)
app.secret_key = os.environ["SECRET_KEY"]
db = mysql.connector.connect(
    host=os.getenv("DB_HOST"),
    user=os.getenv("DB_USER"),
    password=os.environ["DB_PASSWORD"],
    database=os.getenv("DB_NAME")
)
@app.route('/')
def home():
    return render_template('index.html')
def login_required(view_function):
    @wraps(view_function)
    def wrapped_view(*args, **kwargs):
        if 'user_id' not in session:
            return redirect('/login')
        return view_function(*args, **kwargs)
    return wrapped_view
@app.route("/db-test")
def db_test():

    if db.is_connected():
        return "MySQL Connection Successful!"

    return "MySQL Connection Failed!"

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        cursor = db.cursor()

        sql = "SELECT * FROM users WHERE email = %s"

        cursor.execute(sql, (email,))

        user = cursor.fetchone()

        cursor.close()

        if user is None:
            return "Email not found!"

        stored_password = user[3]

        if check_password_hash(stored_password, password):

            session['user_id'] = user[0]
            session['user_name'] = user[1]
            session['user_email'] = user[2]

            return redirect('/dashboard')
        return "Incorrect password!"

    return render_template('login.html')



# ============================================================
# Overall Placement Readiness (rule-based indicator)
# ============================================================
READINESS_WEIGHTS = {
    'aptitude': 40,
    'resume': 30,
    'interview': 30
}


def _clamp_percent(value):
    """Convert a value to a float between 0 and 100, or None if invalid."""
    try:
        number = float(value)
    
    except (TypeError, ValueError):
        return None
    if number != number:
        return None
    return max(0.0, min(100.0, number))


def _round_half_up(value):
    """Round a non-negative number to a whole number."""
    return int(value + 0.5)


def _is_filled(value):
    """Check whether text is non-empty."""
    return isinstance(value, str) and value.strip() != ''


def _load_json_list(value):
    """Read JSON text or a list safely."""
    if isinstance(value, list):
        return value
    if isinstance(value, str) and value.strip():
        try:
            loaded = json.loads(value)
        except ValueError:
            return []
        if isinstance(loaded, list):
            return loaded
    return []


def calculate_readiness(user_id):
    """Calculate readiness for one student."""

    components = {
        'aptitude': {
            'label': 'Aptitude performance',
            'weight': 40,
            'score': None,
            'status': 'Not started',
            'detail': '',
            'effective_weight': None
        },
        'resume': {
            'label': 'Resume readiness',
            'weight': 30,
            'score': None,
            'status': 'Not started',
            'detail': '',
            'effective_weight': None
        },
        'interview': {
            'label': 'Interview performance',
            'weight': 30,
            'score': None,
            'status': 'Not available yet',
            'detail': 'Interview scores are not saved yet.',
            'effective_weight': None
        }
    }

    tips = []

    # Aptitude score
    cursor = db.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT percentage
            FROM aptitude_results
            WHERE user_id = %s
        """, (user_id,))
        aptitude_rows = cursor.fetchall()
    finally:
        cursor.close()

    valid_percentages = []
    for row in aptitude_rows:
        clean = _clamp_percent(row['percentage'])
        if clean is not None:
            valid_percentages.append(clean)

    if valid_percentages:
        aptitude_avg = sum(valid_percentages) / len(valid_percentages)
        components['aptitude']['score'] = aptitude_avg
        components['aptitude']['status'] = 'Available'
        components['aptitude']['detail'] = (
            'Average of ' + str(len(valid_percentages)) + ' saved test(s).'
        )
        if aptitude_avg < 60:
            tips.append(
                'Your aptitude average is below 60%. Review your wrong '
                'answers and retake a test.'
            )
    else:
        components['aptitude']['detail'] = (
            'No valid aptitude test scores available.'
        )
        tips.append(
            'Complete an aptitude test to measure your current performance.'
        )

    # Resume score: 10 checks, 10 points each
    cursor = db.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT full_name, email, phone, location, linkedin, github,
                   career_objective, technical_skills,
                   education, projects, certifications
            FROM resumes
            WHERE user_id = %s
            ORDER BY id DESC
            LIMIT 1
        """, (user_id,))
        resume = cursor.fetchone()
    finally:
        cursor.close()

    if resume:
        education = _load_json_list(resume.get('education'))
        projects = _load_json_list(resume.get('projects'))
        certifications = _load_json_list(resume.get('certifications'))
        skills_text = resume.get('technical_skills')

        checks = [
            ('full name', _is_filled(resume.get('full_name'))),
            ('email', _is_filled(resume.get('email'))),
            ('phone number', _is_filled(resume.get('phone'))),
            ('location', _is_filled(resume.get('location'))),
            ('career objective', _is_filled(resume.get('career_objective'))),
            (
                'technical skills',
                isinstance(skills_text, str)
                and any(part.strip() for part in skills_text.split(','))
            ),
            (
                'education entry',
                any(
                    isinstance(item, dict)
                    and _is_filled(item.get('degree'))
                    and _is_filled(item.get('institution'))
                    for item in education
                )
            ),
            (
                'project with a title',
                any(
                    isinstance(item, dict) and _is_filled(item.get('title'))
                    for item in projects
                )
            ),
            (
                'certification',
                any(_is_filled(item) for item in certifications)
            ),
            (
                'LinkedIn or GitHub link',
                _is_filled(resume.get('linkedin'))
                or _is_filled(resume.get('github'))
            )
        ]

        passed = sum(1 for _, ok in checks if ok)
        missing = [name for name, ok in checks if not ok]

        components['resume']['score'] = float(passed * 10)
        components['resume']['status'] = 'Available'
        components['resume']['detail'] = (
            str(passed) + ' of 10 resume checks completed.'
        )

        if missing:
            tips.append(
                'Improve your resume. Add: ' + ', '.join(missing[:3]) + '.'
            )
    else:
        components['resume']['detail'] = 'No saved resume found.'
        tips.append('Create and save your resume to assess its completeness.')

    tips.append(
        'Interview scoring is not saved yet, so this component cannot be included.'
    )

    # Calculate overall score using only available components
    included = [
        component for component in components.values()
        if component['score'] is not None
    ]
    excluded = [
        component for component in components.values()
        if component['score'] is None
    ]

    total_weight = sum(component['weight'] for component in included)
    overall = None

    if total_weight > 0:
        weighted_sum = sum(
            component['score'] * component['weight']
            for component in included
        )
        overall = _clamp_percent(weighted_sum / total_weight)

        for component in included:
            component['effective_weight'] = _round_half_up(
                component['weight'] / total_weight * 100
            )

    for component in components.values():
        if component['score'] is not None:
            component['score'] = _round_half_up(
                _clamp_percent(component['score'])
            )

    return {
        'overall': (
            _round_half_up(overall) if overall is not None else None
        ),
        'has_data': overall is not None,
        'message': (
            '' if overall is not None else 'Not enough data yet'
        ),
        'components': components,
        'included': [component['label'] for component in included],
        'excluded': [component['label'] for component in excluded],
        'tips': tips
    }


@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')
@app.route('/dashboard')
@login_required
def dashboard():

    if 'user_id' not in session:
        return redirect('/login')

    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT
            COUNT(*) AS total_tests,
            COALESCE(ROUND(AVG(percentage), 2), 0) AS avg_score,
            COALESCE(MAX(percentage), 0) AS best_score,
            COALESCE(SUM(correct_answers), 0) AS correct,
            COALESCE(SUM(wrong_answers), 0) AS wrong
        FROM aptitude_results
        WHERE user_id = %s
    """, (session['user_id'],))

    analytics = cursor.fetchone()
    cursor.close()

    return render_template(
    'dashboard.html',
    user_name=session.get('user_name', 'Student'),
    username=session.get('user_name', 'Student'),
    total_tests=analytics['total_tests'],
    avg_score=analytics['avg_score'],
    best_score=analytics['best_score'],
    correct=analytics['correct'],
    wrong=analytics['wrong'],
    readiness=calculate_readiness(session['user_id'])
)


@app.route('/aptitude')
@login_required
def aptitude():
    return render_template('aptitude.html')
@app.route('/resume-builder', methods=['GET', 'POST'])
@login_required
def resume_builder():

    if request.method == 'POST':

        full_name = request.form.get('full_name', '')
        email = request.form.get('email', '')
        phone = request.form.get('phone', '')
        location = request.form.get('location', '')
        linkedin = request.form.get('linkedin', '')
        github = request.form.get('github', '')

        career_objective = request.form.get(
            'career_objective', ''
        )

        education = []

        degrees = request.form.getlist('degree[]')
        institutions = request.form.getlist('institution[]')
        years = request.form.getlist('edu_year[]')
        scores = request.form.getlist('edu_score[]')

        for i in range(len(degrees)):

            education.append({
                'degree': degrees[i],
                'institution': institutions[i]
                    if i < len(institutions) else '',
                'year': years[i]
                    if i < len(years) else '',
                'cgpa': scores[i]
                    if i < len(scores) else ''
            })


        technical_skills = request.form.get(
            'technical_skills', ''
        ).split(',')

        technical_skills = [
            skill.strip()
            for skill in technical_skills
            if skill.strip()
        ]


        projects = []

        project_titles = request.form.getlist(
            'project_title[]'
        )

        project_descriptions = request.form.getlist(
            'project_desc[]'
        )

        project_tech = request.form.getlist(
            'project_tech[]'
        )

        for i in range(len(project_titles)):

            projects.append({
                'title': project_titles[i],
                'description':
                    project_descriptions[i]
                    if i < len(project_descriptions)
                    else '',
                'tech':
                    project_tech[i]
                    if i < len(project_tech)
                    else ''
            })


        certifications = []

        cert_names = request.form.getlist(
            'cert_name[]'
        )

        cert_issuers = request.form.getlist(
            'cert_issuer[]'
        )

        cert_years = request.form.getlist(
            'cert_year[]'
        )

        for i in range(len(cert_names)):

            certification_text = cert_names[i]

            if i < len(cert_issuers) and cert_issuers[i]:
                certification_text += (
                    ' — ' + cert_issuers[i]
                )

            if i < len(cert_years) and cert_years[i]:
                certification_text += (
                    ' (' + cert_years[i] + ')'
                )

            certifications.append(
                certification_text
            )


        interests = request.form.get(
            'areas_of_interest', ''
        ).split(',')

        interests = [
            interest.strip()
            for interest in interests
            if interest.strip()
        ]


                # Save basic resume details to MySQL
        cursor = db.cursor()

        cursor.execute("""
    INSERT INTO resumes (
        user_id,
        full_name,
        email,
        phone,
        location,
        linkedin,
        github,
        career_objective,
        technical_skills,
        areas_of_interest,
        education,
        projects,
        certifications
    )
    VALUES (
        %s, %s, %s, %s, %s, %s, %s,
        %s, %s, %s, %s, %s, %s
    )
""", (
    session['user_id'],
    full_name,
    email,
    phone,
    location,
    linkedin,
    github,
    career_objective,
    ', '.join(technical_skills),
    ', '.join(interests),
    json.dumps(education),
    json.dumps(projects),
    json.dumps(certifications)
))

        db.commit()
        cursor.close()
        return render_template(
            'resume_preview.html',
            full_name=full_name,
            email=email,
            phone=phone,
            location=location,
            linkedin=linkedin,
            github=github,
            career_objective=career_objective,
            education=education,
            technical_skills=technical_skills,
            projects=projects,
            certifications=certifications,
            interests=interests
        )


    return render_template(
        'resume_builder.html'
    )

@app.route('/ats-checker')
@login_required
def ats_checker():
    return render_template('ats_checker.html')

@app.route('/resume-preview')
def resume_preview():

    if 'user_id' not in session:
        return redirect('/login')

    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT *
        FROM resumes
        WHERE user_id = %s
        ORDER BY id DESC
        LIMIT 1
    """, (session['user_id'],))

    resume = cursor.fetchone()
    cursor.close()

    if not resume:
        return "No saved resume found. Please create a resume first."

    # Convert saved JSON data into Python lists
    for field in ['education', 'projects', 'certifications']:
        if resume.get(field):
            if isinstance(resume[field], str):
                resume[field] = json.loads(resume[field])
        else:
            resume[field] = []

    # Convert comma-separated fields into lists
    resume['technical_skills'] = [
        item.strip()
        for item in (resume.get('technical_skills') or '').split(',')
        if item.strip()
    ]

    resume['interests'] = [
        item.strip()
        for item in (resume.get('areas_of_interest') or '').split(',')
        if item.strip()
    ]

    return render_template(
        'resume_preview.html',
        full_name=resume.get('full_name') or '',
        email=resume.get('email') or '',
        phone=resume.get('phone') or '',
        location=resume.get('location') or '',
        linkedin=resume.get('linkedin') or '',
        github=resume.get('github') or '',
        career_objective=resume.get('career_objective') or '',
        education=resume['education'],
        technical_skills=resume['technical_skills'],
        projects=resume['projects'],
        certifications=resume['certifications'],
        interests=resume['interests']
    )
@app.route('/interview')
@login_required
def interview():
    return render_template('interview.html')
@app.route('/career-finder')
@login_required
def career_finder():
    return render_template('career_finder.html')
@app.route('/my-resume')
def my_resume():

    if 'user_id' not in session:
        return redirect('/login')

    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT *
        FROM resumes
        WHERE user_id = %s
        ORDER BY id DESC
        LIMIT 1
    """, (session['user_id'],))

    resume = cursor.fetchone()

    cursor.close()

    if not resume:
        return "No saved resume found."

    return jsonify(resume)



@app.route('/analytics')
@login_required
def analytics():
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT
            COUNT(*) AS total_tests,
            COALESCE(ROUND(AVG(percentage), 2), 0) AS avg_score,
            COALESCE(MAX(percentage), 0) AS best_score,
            COALESCE(SUM(correct_answers), 0) AS correct,
            COALESCE(SUM(wrong_answers), 0) AS wrong
        FROM aptitude_results
        WHERE user_id = %s
    """, (session['user_id'],))

    analytics_data = cursor.fetchone()

    cursor.execute("""
        SELECT id, score, total_questions, percentage, completed_at
        FROM aptitude_results
        WHERE user_id = %s
        ORDER BY completed_at ASC, id ASC
    """, (session['user_id'],))

    test_history = cursor.fetchall()
    cursor.close()

    return render_template(
        'analytics.html',
        analytics=analytics_data,
        test_history=test_history
    )

@app.route('/update-resume', methods=['POST'])
def update_resume():

    if 'user_id' not in session:
        return jsonify({
            "success": False,
            "message": "Please login first."
        }), 401

    resume_id = request.form.get('resume_id')

    if not resume_id or not resume_id.isdigit():
        return jsonify({
            "success": False,
            "message": "Valid Resume ID is required."
        }), 400

    full_name = request.form.get('full_name', '')
    email = request.form.get('email', '')
    phone = request.form.get('phone', '')
    location = request.form.get('location', '')
    linkedin = request.form.get('linkedin', '')
    github = request.form.get('github', '')
    career_objective = request.form.get('career_objective', '')

    technical_skills = request.form.get('technical_skills', '')
    areas_of_interest = request.form.get('areas_of_interest', '')

    degrees = request.form.getlist('degree[]')
    institutions = request.form.getlist('institution[]')
    years = request.form.getlist('edu_year[]')
    scores = request.form.getlist('edu_score[]')

    education = []

    for i in range(len(degrees)):
        education.append({
            'degree': degrees[i],
            'institution': institutions[i] if i < len(institutions) else '',
            'year': years[i] if i < len(years) else '',
            'cgpa': scores[i] if i < len(scores) else ''
        })

    titles = request.form.getlist('project_title[]')
    descriptions = request.form.getlist('project_desc[]')
    technologies = request.form.getlist('project_tech[]')
    links = request.form.getlist('project_link[]')

    projects = []

    for i in range(len(titles)):
        projects.append({
            'title': titles[i],
            'description': descriptions[i] if i < len(descriptions) else '',
            'tech': technologies[i] if i < len(technologies) else '',
            'link': links[i] if i < len(links) else ''
        })

    cert_names = request.form.getlist('cert_name[]')
    cert_issuers = request.form.getlist('cert_issuer[]')
    cert_years = request.form.getlist('cert_year[]')

    certifications = []

    for i in range(len(cert_names)):
        cert_text = cert_names[i]

        if i < len(cert_issuers) and cert_issuers[i]:
            cert_text += ' — ' + cert_issuers[i]

        if i < len(cert_years) and cert_years[i]:
            cert_text += ' (' + cert_years[i] + ')'

        certifications.append(cert_text)

    try:
        cursor = db.cursor()

        cursor.execute("""
            UPDATE resumes
            SET
                full_name = %s,
                email = %s,
                phone = %s,
                location = %s,
                linkedin = %s,
                github = %s,
                career_objective = %s,
                technical_skills = %s,
                areas_of_interest = %s,
                education = %s,
                projects = %s,
                certifications = %s
            WHERE id = %s AND user_id = %s
        """, (
            full_name,
            email,
            phone,
            location,
            linkedin,
            github,
            career_objective,
            technical_skills,
            areas_of_interest,
            json.dumps(education),
            json.dumps(projects),
            json.dumps(certifications),
            int(resume_id),
            session['user_id']
        ))

        updated_rows = cursor.rowcount
        db.commit()
        cursor.close()

        if updated_rows == 0:
            check_cursor = db.cursor()

            check_cursor.execute("""
                SELECT id FROM resumes
                WHERE id = %s AND user_id = %s
            """, (int(resume_id), session['user_id']))

            resume_exists = check_cursor.fetchone()
            check_cursor.close()

            if not resume_exists:
                return jsonify({
                    "success": False,
                    "message": "Resume not found."
                }), 404

        return jsonify({
            "success": True,
            "message": "Resume updated successfully."
        })

    except Exception:
        db.rollback()

        return jsonify({
            "success": False,
            "message": "Unable to update resume. Please check the Flask terminal."
        }), 500




@app.route('/save-aptitude-result', methods=['POST'])
def save_aptitude_result():

    if 'user_id' not in session:
        return jsonify({
            "success": False,
            "message": "Please login first."
        }), 401

    data = request.get_json()

    score = data['score']
    total_questions = data['total_questions']
    percentage = data['percentage']
    correct_answers = data['correct_answers']
    wrong_answers = data['wrong_answers']

    cursor = db.cursor()

    query = """
        INSERT INTO aptitude_results
        (user_id, score, total_questions, percentage, correct_answers, wrong_answers)
        VALUES (%s, %s, %s, %s, %s, %s)
    """

    values = (
        session['user_id'],
        score,
        total_questions,
        percentage,
        correct_answers,
        wrong_answers
    )

    cursor.execute(query, values)
    db.commit()
    cursor.close()

    return jsonify({
        "success": True,
        "message": "Aptitude result saved successfully."
    })
@app.route('/aptitude-results')
def aptitude_results():

    if 'user_id' not in session:
        return redirect('/login')

    cursor = db.cursor()

    query = """
        SELECT score, total_questions, percentage,
        correct_answers, wrong_answers, completed_at
        FROM aptitude_results
        WHERE user_id = %s
        ORDER BY completed_at DESC
    """

    cursor.execute(query, (session['user_id'],))

    results = cursor.fetchall()

    cursor.close()

    return render_template(
        'aptitude_results.html',
        results=results
    )


@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']

        if password != confirm_password:
            return "Passwords do not match!"

        hashed_password = generate_password_hash(password)

        cursor = db.cursor()

        sql = """
        INSERT INTO users (name, email, password)
        VALUES (%s, %s, %s)
        """

        values = (name, email, hashed_password)

        cursor.execute(sql, values)
        db.commit()

        session['user_id'] = cursor.lastrowid
        session['user_name'] = name
        session['user_email'] = email

        cursor.close()

        return redirect('/dashboard')

    return render_template('register.html')


@app.route('/aptitude/submit', methods=['POST'])
def submit_aptitude():
    if 'user_id' not in session:
        return jsonify({'error': 'Please log in first'}), 401

    data = request.get_json(silent=True) or {}
    answers = data.get('answers')

    # Correct answer indexes
    answer_key = [1, 2, 2, 1, 1, 1, 2, 2, 0, 1]
    total = len(answer_key)

    # Validate submitted answers
    if not isinstance(answers, list) or len(answers) != total:
        return jsonify({'error': 'Invalid answers submitted'}), 400

    if any(
        answer is not None and
        (type(answer) is not int or answer < 0 or answer > 3)
        for answer in answers
    ):
        return jsonify({'error': 'Invalid answer option'}), 400

    correct = sum(
        1 for answer, expected in zip(answers, answer_key)
        if answer == expected
    )

    skipped = sum(1 for answer in answers if answer is None)
    wrong = total - correct - skipped
    percentage = round((correct / total) * 100, 2)

    cursor = None

    try:
        cursor = db.cursor()

        cursor.execute(
            """
            INSERT INTO aptitude_results
            (user_id, score, correct_answers, total_questions,
             wrong_answers, skipped_answers, percentage)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (
                session['user_id'],
                correct,
                correct,
                total,
                wrong,
                skipped,
                percentage
            )
        )

        db.commit()

        return jsonify({
            'message': 'Result saved successfully',
            'correct': correct,
            'wrong': wrong,
            'skipped': skipped,
            'percentage': percentage
        }), 200

    except mysql.connector.Error:
        db.rollback()
        app.logger.exception('Failed to save aptitude result')
        return jsonify({'error': 'Could not save result'}), 500

    finally:
        if cursor is not None:
            cursor.close()


if __name__ == '__main__':
    app.run(debug=True)
