from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

# celery aur redis ke liye imports
from celery import Celery
import redis
import json
import csv
import io

app = Flask(__name__)
CORS(app)

# db aur jwt ki config
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config["JWT_SECRET_KEY"] = "this-is-a-very-strong-secret-key-123456"

# celery config - redis broker use kr rha h
app.config['CELERY_BROKER_URL'] = 'redis://localhost:6379/0'
app.config['CELERY_RESULT_BACKEND'] = 'redis://localhost:6379/0'

db = SQLAlchemy(app)
jwt = JWTManager(app)
app.secret_key = "123"

# celery instance banana
celery = Celery(
    app.name,
    broker=app.config['CELERY_BROKER_URL'],
    backend=app.config['CELERY_RESULT_BACKEND']
)
celery.conf.update(app.config)

# redis connection - caching ke liye
try:
    redis_client = redis.Redis(host='localhost', port=6379, db=1, decode_responses=True)
    redis_client.ping()  # check kro connected h ya nhi

except:
    redis_client = None  # redis nhi mila toh None rakhdo

# cache ka time kitni der tak rhega seconds mein
CACHE_TIME = 300   # 5 min


#models

class SystemUser(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)

    email_address = db.Column(db.String(120), unique=True, nullable=False)

    password = db.Column(db.String(200), nullable=False)
    contact = db.Column(db.String(15))

    gender = db.Column(db.String(20))
    system_user_role = db.Column(db.String(20), nullable=False)

    approve = db.Column(db.Boolean, default=False)
    is_blacklisted = db.Column(db.Boolean, default=False)

    create = db.Column(db.DateTime, default=datetime.utcnow)

    stu_profile = db.relationship("StudentProfile", back_populates="user")

    comp_profile = db.relationship("CompanyProfile", back_populates="user")


class StudentProfile(db.Model):
    __tablename__ = "student_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    department = db.Column(db.String(100))

    studentName = db.Column(db.String(150))
    cgpa = db.Column(db.Float)

    resume = db.Column(db.String(200))

    education = db.Column(db.String(200))
    skills = db.Column(db.Text)

    user = db.relationship("SystemUser", back_populates="stu_profile")

    applications = db.relationship("Application", back_populates="student")

    placement = db.relationship("Placement", back_populates="student", uselist=False)


class CompanyProfile(db.Model):

    __tablename__ = "company_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    company_name = db.Column(db.String(150))
    industry = db.Column(db.String(100))

    website = db.Column(db.String(150))
    des = db.Column(db.Text)

    location = db.Column(db.String(100))
    comp_size = db.Column(db.String(50))

    user = db.relationship("SystemUser", back_populates="comp_profile")
    jobs = db.relationship("Job", back_populates="company")
    placements = db.relationship("Placement", back_populates="company")


class Job(db.Model):

    __tablename__ = "jobs"
    id = db.Column(db.Integer, primary_key=True)

    company_id = db.Column(db.Integer, db.ForeignKey("company_profiles.id"))

    title = db.Column(db.String(150))

    desc = db.Column(db.Text)
    skills_req = db.Column(db.String(200))

    salary = db.Column(db.String(50))
    job_type = db.Column(db.String(50))

    eligibility = db.Column(db.Text)
    deadline = db.Column(db.Date)
    approve = db.Column(db.Boolean, default=False)

    closed = db.Column(db.Boolean, default=False)
    create = db.Column(db.DateTime, default=datetime.utcnow)

    company = db.relationship("CompanyProfile", back_populates="jobs")
    applications = db.relationship("Application", back_populates="job")


class Application(db.Model):
    __tablename__ = "applications"

    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey("jobs.id"))

    student_id = db.Column(db.Integer, db.ForeignKey("student_profiles.id"))
    status = db.Column(db.String(50), default="Applied")

    apply = db.Column(db.DateTime, default=datetime.utcnow)

    job = db.relationship("Job", back_populates="applications")
    student = db.relationship("StudentProfile", back_populates="applications")

    placement = db.relationship("Placement", back_populates="application", uselist=False)


class Placement(db.Model):

    __tablename__ = "placements"

    id = db.Column(db.Integer, primary_key=True)

    student_id = db.Column(db.Integer, db.ForeignKey("student_profiles.id"), nullable=False)

    company_id = db.Column(db.Integer, db.ForeignKey("company_profiles.id"), nullable=False)

    job_id = db.Column(db.Integer, db.ForeignKey("jobs.id"))

    application_id = db.Column(db.Integer, db.ForeignKey("applications.id"))
    position = db.Column(db.String(150))
    salary = db.Column(db.String(50))

    joining_date = db.Column(db.Date)
    placed_at = db.Column(db.DateTime, default=datetime.utcnow)

    student = db.relationship("StudentProfile", back_populates="placement")
    company = db.relationship("CompanyProfile", back_populates="placements")

    application = db.relationship("Application", back_populates="placement")


# interview schedule ka model - celery task isko use krega reminder bhejne ke liye
class InterviewSchedule(db.Model):

    __tablename__ = "interview_schedules"

    id = db.Column(db.Integer, primary_key=True)
    application_id = db.Column(db.Integer, db.ForeignKey("applications.id"), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey("student_profiles.id"), nullable=False)
    job_id = db.Column(db.Integer, db.ForeignKey("jobs.id"), nullable=False)

    interview_date = db.Column(db.Date, nullable=False)
    interview_time = db.Column(db.String(20))  # "10:30 AM" string rakhna easy h
    interview_mode = db.Column(db.String(20), default="Online")  # Online ya Offline

    venue = db.Column(db.String(200))  # offline ho toh venue
    meet_link = db.Column(db.String(300))  # online ho toh link

    salary_offered = db.Column(db.String(50))  # offer letter mein jo salary ho

    reminder_sent = db.Column(db.Boolean, default=False)  # reminder bheja ya nhi
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    application = db.relationship("Application", backref="interview")


# export jobs ka status track krne ke liye
class ExportJob(db.Model):

    __tablename__ = "export_jobs"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    task_id = db.Column(db.String(200))  # celery task id store hoga yahan
    export_type = db.Column(db.String(50))  # "applications" ya "placements"
    status = db.Column(db.String(20), default="pending")  # pending processing done failed
    file_path = db.Column(db.String(300))  # generated csv ka path
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


# =============== CELERY TASKS ===============

# interview reminder bhejne ka task
@celery.task(name="send_interview_reminder")
def send_interview_reminder(interview_id):
    with app.app_context():
        interview = InterviewSchedule.query.get(interview_id)

        if not interview:
            return {"status": "failed", "msg": "interview not found"}

        student = StudentProfile.query.get(interview.student_id)
        user = SystemUser.query.get(student.user_id) if student else None
        job = Job.query.get(interview.job_id)

        if not user or not job:
            return {"status": "failed", "msg": "user ya job nhi mila"}

        # yahan actual email/sms code aayega
        # abhi sirf print kar rha hu testing ke liye
        print(f"[REMINDER] {user.name} ko reminder bheja - Interview: {job.title}")
        print(f"  Date: {interview.interview_date}, Time: {interview.interview_time}")
        print(f"  Mode: {interview.interview_mode}")

        if interview.interview_mode == "Online" and interview.meet_link:
            print(f"  Link: {interview.meet_link}")

        elif interview.interview_mode == "Offline" and interview.venue:
            print(f"  Venue: {interview.venue}")

        # reminder sent mark kro
        interview.reminder_sent = True
        db.session.commit()

        return {"status": "ok", "msg": f"reminder sent to {user.email_address}"}


# monthly placement report generate krna - company ke liye
@celery.task(name="generate_placement_report")
def generate_placement_report(company_id, month, year):
    with app.app_context():
        company = CompanyProfile.query.get(company_id)

        if not company:
            return {"status": "failed"}

        # us month ki saari applications nikalo
        jobs = Job.query.filter_by(company_id=company_id).all()
        job_ids = [j.id for j in jobs]

        apps = Application.query.filter(
            Application.job_id.in_(job_ids)
        ).all()

        total = len(apps)
        shortlisted = len([a for a in apps if a.status == "Shortlisted"])
        rejected = len([a for a in apps if a.status == "Rejected"])
        placed = Placement.query.filter_by(company_id=company_id).count()

        # html report banana - basic h abhi
        html = f"""
        <html><body>
        <h2>Placement Report - {company.company_name}</h2>
        <p>Month: {month}/{year}</p>
        <hr>
        <p>Total Applications: {total}</p>
        <p>Shortlisted: {shortlisted}</p>
        <p>Rejected: {rejected}</p>
        <p>Placed: {placed}</p>
        </body></html>
        """

        print(f"[REPORT] {company.company_name} ka report generate hua")
        return {"status": "ok", "html": html, "total": total}


# CSV export task - student ya company trigger krega
@celery.task(name="export_csv_task")
def export_csv_task(export_job_id, user_id, export_type):
    with app.app_context():
        export_job = ExportJob.query.get(export_job_id)

        if not export_job:
            return {"status": "failed"}

        # status processing pe set kro
        export_job.status = "processing"
        db.session.commit()

        try:
            output = io.StringIO()
            writer = csv.writer(output)

            if export_type == "applications":
                # applications export kro
                student = StudentProfile.query.filter_by(user_id=user_id).first()

                if not student:
                    raise Exception("student nhi mila")

                apps = Application.query.filter_by(student_id=student.id).all()

                # csv header
                writer.writerow(["Sr", "Job Title", "Company", "Status", "Applied On"])

                for i, ap in enumerate(apps, 1):
                    job = Job.query.get(ap.job_id)
                    comp = CompanyProfile.query.get(job.company_id) if job else None
                    writer.writerow([
                        i,
                        job.title if job else "",
                        comp.company_name if comp else "",
                        ap.status,
                        ap.apply.strftime("%d-%m-%Y") if ap.apply else ""
                    ])

            elif export_type == "placements":
                # placements export kro - company ke liye
                company = CompanyProfile.query.filter_by(user_id=user_id).first()

                if not company:
                    raise Exception("company nhi mili")

                placements = Placement.query.filter_by(company_id=company.id).all()

                writer.writerow(["Sr", "Student Name", "Position", "Salary", "Joining Date"])

                for i, pl in enumerate(placements, 1):
                    stu = StudentProfile.query.get(pl.student_id)
                    stu_user = SystemUser.query.get(stu.user_id) if stu else None
                    writer.writerow([
                        i,
                        stu_user.name if stu_user else "",
                        pl.position or "",
                        pl.salary or "",
                        pl.joining_date.strftime("%d-%m-%Y") if pl.joining_date else ""
                    ])

            # csv content save kro
            csv_content = output.getvalue()
            file_path = f"/tmp/export_{export_job_id}_{export_type}.csv"

            with open(file_path, 'w') as f:
                f.write(csv_content)

            # done mark kro
            export_job.status = "done"
            export_job.file_path = file_path
            db.session.commit()

            print(f"[CSV] Export complete: {file_path}")
            return {"status": "done", "file": file_path}

        except Exception as e:
            # kuch gadbad ho gayi
            export_job.status = "failed"
            db.session.commit()
            print(f"[CSV] Export fail: {e}")
            return {"status": "failed", "error": str(e)}


# =============== CACHE HELPER FUNCTIONS ===============

def get_cache(key):
    # redis se data lena
    if not redis_client:
        return None

    try:
        data = redis_client.get(key)

        if data:
            return json.loads(data)

    except:
        pass  # redis error aaye toh ignore kro

    return None


def set_cache(key, data, ttl=CACHE_TIME):
    # redis mein data store kro
    if not redis_client:
        return

    try:
        redis_client.setex(key, ttl, json.dumps(data))

    except:
        pass


def clear_cache(pattern):
    # pattern se matching saari keys delete kro
    if not redis_client:
        return

    try:
        keys = redis_client.keys(pattern)

        if keys:
            redis_client.delete(*keys)

    except:
        pass


#routes

@app.route("/registration", methods=["POST"])
def registration():
    data = request.get_json()

    if not data:

        return jsonify({"message": "No data provided"}), 400

    name = data.get("name")
    email = data.get("email_address")
    password = data.get("password")

    contact = data.get("contact")
    gender = data.get("gender")

    role = data.get("system_user_role")

    # saare requirad fields check kro

    if not name or not email or not password or not role:

        return jsonify({"message": "All required fields are needed"}), 400

    # admin khud register nhi kr skta
    if role.lower() == "admin":

        return jsonify({"message": "Admin registration not allowed"}), 403

    # pehle se exist krta h kya

    user = SystemUser.query.filter_by(email_address=email).first()

    if user:
        return jsonify({"message": "User already exists"}), 400

    new_user = SystemUser(
        name=name,
        email_address=email,
        password=password,
        contact=contact,
        gender=gender,
        system_user_role=role.lower(),

        approve=False if role.lower() == "company"
        else True       # company ko admin approve krega
    )
    db.session.add(new_user)
    db.session.commit()

    # student ka profile bhi bna do registretion pe hi
    if role.lower() == "student":

        student_profile = StudentProfile(user_id=new_user.id, studentName=new_user.name)
        db.session.add(student_profile)
        db.session.commit()

    return jsonify({"message": "Registration successful"}), 201


@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()

    if not data:
        return jsonify({"msg": "No data provided"}), 400

    user = SystemUser.query.filter_by(email_address=data.get("email_address")).first()

    if not user:
        return jsonify({"msg": "User not found"}), 404

    # password match krna
    if user.password != data.get("password"):
        return jsonify({"msg": "Wrong password"}), 401

    if user.is_blacklisted:
        return jsonify({"msg": "Your account has been blacklisted"}), 403

    # company approved h ya nhi
    if user.system_user_role == "company" and not user.approve:
        return jsonify({"msg": "Company not approved by admin yet"}), 403

    access_token = create_access_token(
        identity=str(user.id),

        additional_claims={"role": user.system_user_role, "email": user.email_address}
    )

    return jsonify({
        "msg": "Login successful",
        "token": access_token,

        "role": user.system_user_role,
        "user_id": user.id,
        "name": user.name
    }), 200



# comp

@app.route("/company_dashboard/company_profile", methods=["POST"])

@jwt_required()
def create_company_profile():
    user_id = int(get_jwt_identity())
    data = request.get_json()

    # agar pehle se profile h toh update krdo

    existing = CompanyProfile.query.filter_by(user_id=user_id).first()

    if existing:
        existing.company_name = data.get("company_name", existing.company_name)
        existing.industry = data.get("industry", existing.industry)

        existing.website = data.get("website", existing.website)

        existing.location = data.get("location", existing.location)
        existing.comp_size = data.get("comp_size", existing.comp_size)

        existing.des = data.get("des", existing.des)
        db.session.commit()

        # profile update pe cache clear kro
        clear_cache("company_profile_*")

        return jsonify({"message": "Company profile updated"}), 200

    company = CompanyProfile(
        user_id=user_id,
        company_name=data.get("company_name"),
        industry=data.get("industry"),
        website=data.get("website"),
        location=data.get("location"),
        comp_size=data.get("comp_size"),
        des=data.get("des")
    )
    db.session.add(company)
    db.session.commit()
    return jsonify({"message": "Company profile created"}), 201


@app.route("/company/profile", methods=["GET"])
@jwt_required()
def get_company_profile():
    user_id = int(get_jwt_identity())

    # cache check kro pehle
    cache_key = f"company_profile_{user_id}"
    cached = get_cache(cache_key)

    if cached:
        return jsonify(cached), 200

    user = SystemUser.query.get(user_id)

    company = CompanyProfile.query.filter_by(user_id=user_id).first()

    # pro nhi bni abhi
    if not company:
        return jsonify({
            "company_name": user.name if user else "",
            "industry": "",
            "location": "",

            "website": "",
            "des": "",
            "comp_size": "",

            "has_profile": False
        }), 200

    result = {
        "company_name": company.company_name or "",
        "industry": company.industry or "",
        "location": company.location or "",
        "website": company.website or "",
        "des": company.des or "",
        "comp_size": company.comp_size or "",
        "has_profile": True
    }

    # cache mein store kro
    set_cache(cache_key, result)

    return jsonify(result), 200


@app.route("/company/jobs", methods=["GET"])
@jwt_required()
def get_company_jobs():
    user_id = int(get_jwt_identity())
    company = CompanyProfile.query.filter_by(user_id=user_id).first()

    if not company:
        return jsonify({"jobs": [], "company_name": "", "has_profile": False}), 200

    # latest jobs pehle dikhao
    jobs = Job.query.filter_by(company_id=company.id).order_by(Job.create.desc()).all()
    jobs_data = []

    for job in jobs:
        apps_count = Application.query.filter_by(job_id=job.id).count()
        jobs_data.append({
            "id": job.id,
            "title": job.title,

            "desc": job.desc,
            "skills_req": job.skills_req,
            "salary": job.salary,

            "job_type": job.job_type,
            "eligibility": job.eligibility,

            "deadline": job.deadline.strftime("%Y-%m-%d")
            if job.deadline

            else "",
            "approve": job.approve,

            "closed": job.closed,
            "created_at": job.create.strftime("%d-%m-%Y")
            if job.create else "",
            "applications_count": apps_count
        })

    return jsonify({
        "jobs": jobs_data,
        "company_name": company.company_name or "",
        "has_profile": True
    }), 200


@app.route("/create_job", methods=["POST"])
@jwt_required()
def create_job():
    data = request.get_json()
    user_id = int(get_jwt_identity())

    company = CompanyProfile.query.filter_by(user_id=user_id).first()

    if not company:
        return jsonify({"msg": "Company profile not found. Please create profile first."}), 404

    # ye teeno fields mandatory h
    if not data.get("title") or not data.get("job_type") or not data.get("deadline"):
        return jsonify({"msg": "Title, Job Type and Deadline are required"}), 400

    try:
        deadline = datetime.strptime(data["deadline"], "%Y-%m-%d").date()

    except:
        return jsonify({"msg": "Deadline format should be YYYY-MM-DD"}), 400

    new_job = Job(
        company_id=company.id,
        title=data.get("title"),
        desc=data.get("desc", ""),
        skills_req=data.get("skills_req", ""),

        salary=data.get("salary", ""),
        job_type=data.get("job_type"),
        eligibility=data.get("eligibility", ""),
        deadline=deadline
    )
    db.session.add(new_job)
    db.session.commit()

    # naya job aaya toh jobs cache clear kro
    clear_cache("student_jobs_*")
    clear_cache("student_companies_*")

    return jsonify({"message": "Job posted successfully! Waiting for admin approval."}), 201


@app.route("/company/drive/<int:drive_id>/applications", methods=["GET"])
@jwt_required()
def company_drive_applications(drive_id):
    user_id = int(get_jwt_identity())
    company = CompanyProfile.query.filter_by(user_id=user_id).first()

    if not company:
        return jsonify({"msg": "Company not found"}), 404

    job = Job.query.get(drive_id)

    # dusri company ka drive nhi dekh skte
    if not job or job.company_id != company.id:
        return jsonify({"msg": "Unauthorized"}), 403

    apps = Application.query.filter_by(job_id=drive_id).all()
    result = []

    for app in apps:
        student = StudentProfile.query.get(app.student_id)
        student_user = SystemUser.query.get(student.user_id) if student else None

        # interview schedule h is student ka iske liye
        interview = InterviewSchedule.query.filter_by(
            application_id=app.id
        ).first()

        result.append({
            "id": app.id,
            "student_name": student_user.name if student_user
            else "Unknown",
            "student_email": student_user.email_address
            if student_user
              else "",
            "department": student.department or "",
            "cgpa": student.cgpa or "",
            "skills": student.skills
              or "",
            "resume": student.resume
              or "",
            "status": app.status,

            "apply_date": app.apply.strftime("%d/%m/%Y") if app.apply else "",

            # interview info bhi attach kro agar schedule h
            "interview_date": interview.interview_date.strftime("%d/%m/%Y")
            if interview and interview.interview_date else None,
            "interview_time": interview.interview_time if interview else None,
            "interview_mode": interview.interview_mode if interview else None,
            "salary_offered": interview.salary_offered if interview else None,
        })

    return jsonify({"applications": result, "job_title": job.title}), 200


@app.route("/company/application/<int:app_id>/status", methods=["POST"])
@jwt_required()
def update_application_status(app_id):
    user_id = int(get_jwt_identity())
    company = CompanyProfile.query.filter_by(user_id=user_id).first()

    if not company:
        return jsonify({"msg": "Unauthorized"}), 403

    data = request.get_json()
    new_status = data.get("status")

    # sirf yahi 4 status valid h
    if new_status not in ["Applied", "Shortlisted", "Waitlisted", "Rejected"]:
        return jsonify({"msg": "Invalid status"}), 400

    app = Application.query.get(app_id)

    if not app:
        return jsonify({"msg": "Application not found"}), 404

    job = Job.query.get(app.job_id)

    if not job or job.company_id != company.id:
        return jsonify({"msg": "Unauthorized"}), 403

    app.status = new_status
    db.session.commit()
    return jsonify({"message": f"Status updated to {new_status}"}), 200


# interview schedule karne ka route - company set kregi
@app.route("/company/application/<int:app_id>/schedule-interview", methods=["POST"])
@jwt_required()
def schedule_interview(app_id):
    user_id = int(get_jwt_identity())
    company = CompanyProfile.query.filter_by(user_id=user_id).first()

    if not company:
        return jsonify({"msg": "Unauthorized"}), 403

    data = request.get_json()

    app = Application.query.get(app_id)

    if not app:
        return jsonify({"msg": "Application not found"}), 404

    job = Job.query.get(app.job_id)

    if not job or job.company_id != company.id:
        return jsonify({"msg": "Unauthorized"}), 403

    # date parse kro
    try:
        int_date = datetime.strptime(data.get("interview_date"), "%Y-%m-%d").date()

    except:
        return jsonify({"msg": "Date format YYYY-MM-DD hona chahiye"}), 400

    # pehle se schedule h kya
    existing = InterviewSchedule.query.filter_by(application_id=app_id).first()

    if existing:
        # update krdo
        existing.interview_date = int_date
        existing.interview_time = data.get("interview_time", existing.interview_time)
        existing.interview_mode = data.get("interview_mode", existing.interview_mode)
        existing.venue          = data.get("venue", existing.venue)
        existing.meet_link      = data.get("meet_link", existing.meet_link)
        existing.salary_offered = data.get("salary_offered", existing.salary_offered)
        existing.reminder_sent  = False  # dobara reminder bhejne ke liye reset
        db.session.commit()

    else:
        # naya schedule banana
        new_schedule = InterviewSchedule(
            application_id=app_id,
            student_id=app.student_id,
            job_id=app.job_id,
            interview_date=int_date,
            interview_time=data.get("interview_time", ""),
            interview_mode=data.get("interview_mode", "Online"),
            venue=data.get("venue", ""),
            meet_link=data.get("meet_link", ""),
            salary_offered=data.get("salary_offered", "")
        )
        db.session.add(new_schedule)
        db.session.commit()

        existing = new_schedule

    # celery task schedule kro reminder ke liye
    # 1 din pehle reminder jayega - abhi turant bhej rha testing ke liye
    send_interview_reminder.delay(existing.id)

    return jsonify({"message": "Interview scheduled! Student ko reminder bheja jayega."}), 200


# company apne placements ka csv export trigger krega
@app.route("/company/export-placements", methods=["POST"])
@jwt_required()
def company_export_placements():
    user_id = int(get_jwt_identity())

    # export job create kro db mein
    exp_job = ExportJob(
        user_id=user_id,
        export_type="placements",
        status="pending"
    )
    db.session.add(exp_job)
    db.session.commit()

    # celery task trigger kro
    task = export_csv_task.delay(exp_job.id, user_id, "placements")

    # task id save kro
    exp_job.task_id = task.id
    db.session.commit()

    return jsonify({
        "msg": "Export shuru ho gaya! Thodi der mein taiyar hoga.",
        "export_id": exp_job.id
    }), 202


# export status check krna
@app.route("/export-status/<int:export_id>", methods=["GET"])
@jwt_required()
def check_export_status(export_id):
    user_id = int(get_jwt_identity())

    exp_job = ExportJob.query.get(export_id)

    if not exp_job or exp_job.user_id != user_id:
        return jsonify({"msg": "Export nhi mila"}), 404

    return jsonify({
        "status": exp_job.status,
        "export_id": exp_job.id,
        "file_ready": exp_job.status == "done",
        "created_at": exp_job.created_at.strftime("%d/%m/%Y %H:%M") if exp_job.created_at else ""
    }), 200


@app.route("/company/drive/<int:drive_id>/complete", methods=["POST"])
@jwt_required()
def company_complete_drive(drive_id):
    user_id = int(get_jwt_identity())
    company = CompanyProfile.query.filter_by(user_id=user_id).first()

    if not company:
        return jsonify({"msg": "Company profile not found"}), 404

    job = Job.query.get(drive_id)

    if not job or job.company_id != company.id:
        return jsonify({"msg": "Unauthorized"}), 403

    job.closed = True
    db.session.commit()
    return jsonify({"message": "Drive marked complete"}), 200


@app.route("/company/dashboard_stats", methods=["GET"])
@jwt_required()
def company_dashboard_stats():
    user_id = int(get_jwt_identity())
    company = CompanyProfile.query.filter_by(user_id=user_id).first()

    if not company:
        return jsonify({"total_jobs": 0, "total_applications": 0, "shortlisted": 0}), 200

    total_jobs = Job.query.filter_by(company_id=company.id).count()
    job_ids = [job.id for job in company.jobs]
    total_applications = Application.query.filter(Application.job_id.in_(job_ids)).count()

    shortlisted = Application.query.filter(
        Application.job_id.in_(job_ids), Application.status == "Shortlisted"
    ).count()

    return jsonify({
        "total_jobs": total_jobs,
        "total_applications": total_applications,
        "shortlisted": shortlisted
    })


# STU

@app.route("/student/jobs", methods=["GET"])
@jwt_required()
def get_jobs():
    # cache check kro pehle - yeh endpoint bahut zyada call hota h
    cache_key = "student_jobs_all"
    cached = get_cache(cache_key)

    if cached:
        return jsonify(cached), 200

    # sirf open aur approved jobs dikhao
    jobs = Job.query.filter_by(closed=False, approve=True).all()
    result = []

    for job in jobs:
        company = CompanyProfile.query.get(job.company_id)

        if not company:
            continue

        company_user = SystemUser.query.get(company.user_id)

        # blacklisted company ki jobs nhi dikhani
        if company_user and company_user.is_blacklisted:
            continue

        result.append({
            "job_id": job.id,
            "title": job.title,
            "salary": job.salary,
            "deadline": job.deadline.strftime("%Y-%m-%d")
              if job.deadline
              else "",
            "company_id": company.id,
            "company_name": company.company_name,
            "location": company.location or "",
            "skills_req": job.skills_req or "",
            "job_type": job.job_type or "",
        })

    # cache mein store kro
    set_cache(cache_key, result)

    return jsonify(result), 200


@app.route("/student/companies", methods=["GET"])
@jwt_required()
def get_companies():
    # companies bhi cache krna h - bahut hit hoti h ye endpoint
    cache_key = "student_companies_all"
    cached = get_cache(cache_key)

    if cached:
        return jsonify(cached), 200

    companies = CompanyProfile.query.all()
    result = []

    for company in companies:
        user = SystemUser.query.get(company.user_id)

        if not user or not user.approve or user.is_blacklisted:
            continue

        # sirf wahi company dikhao jiske active drives h
        active_jobs = Job.query.filter_by(company_id=company.id,
                                           approve=True, closed=False).count()

        if active_jobs > 0:
            result.append(
                {
                "company_id": company.id,
                "company_name": company.company_name or "Unknown",
                "industry": company.industry
                  or "",
                "location": company.location
                 or "",
            })

    set_cache(cache_key, result)

    return jsonify(result), 200


@app.route("/student/company/<int:id>", methods=["GET"])
@jwt_required()
def company_details(id):
    # individual company bhi cache ho
    cache_key = f"company_detail_{id}"
    cached = get_cache(cache_key)

    if cached:
        return jsonify(cached), 200

    company = CompanyProfile.query.get(id)

    if not company:
        return jsonify({"msg": "Company not found"}), 404

    jobs = Job.query.filter_by(company_id=id, closed=False, approve=True).all()
    job_list = []

    for job in jobs:
        job_list.append({
            "id": job.id,
            "title": job.title,
            "desc": job.desc,
            "skills_req": job.skills_req,
            "salary": job.salary,
            "job_type": job.job_type,
            "eligibility": job.eligibility,
            "deadline": job.deadline.strftime("%Y-%m-%d")
            if job.deadline
              else "",
            "location": company.location,
        }
        )

    result = {
        "company_name": company.company_name,
        "industry": company.industry,
        "location": company.location,

        "website": company.website,
        "des": company.des,
        "comp_size": company.comp_size,

        "jobs": job_list
    }

    set_cache(cache_key, result, ttl=180)  # 3 min cache company detail ke liye

    return jsonify(result)


@app.route("/student/apply/<int:job_id>", methods=["POST"])
@jwt_required()
def apply(job_id):
    user_id = int(get_jwt_identity())
    student = StudentProfile.query.filter_by(user_id=user_id).first()

    if not student:
        return jsonify({"msg": "Student profile not found"}), 404

    # pehle se apply kiya h kya iske liye
    already = Application.query.filter_by(job_id=job_id, student_id=student.id).first()

    if already:
        return jsonify({"msg": "Already Applied"}), 400

    new_app = Application(job_id=job_id, student_id=student.id, status="Applied")
    db.session.add(new_app)
    db.session.commit()
    return jsonify({"msg": "Applied Successfully"}), 201


@app.route("/student/applications", methods=["GET"])
@jwt_required()
def my_applications():
    user_id = int(get_jwt_identity())
    student = StudentProfile.query.filter_by(user_id=user_id).first()

    if not student:
        return jsonify([]), 200

    # latest application pehle
    apps = Application.query.filter_by(student_id=student.id).order_by(Application.apply.desc()).all()
    result = []

    for app in apps:
        job = Job.query.get(app.job_id)
        company = CompanyProfile.query.get(job.company_id) if job else None

        # interview info bhi attach kro agar schedule h
        interview = InterviewSchedule.query.filter_by(application_id=app.id).first()

        result.append({
            "app_id": app.id,
            "job_title": job.title if job else "Unknown",
            "job_id": app.job_id,
            "company_name": company.company_name
            if company else "Unknown",
            "status": app.status,
            "date": app.apply.strftime("%d-%m-%Y") if app.apply
              else "",

            # interview details
            "interview_date": interview.interview_date.strftime("%d/%m/%Y")
            if interview and interview.interview_date else None,
            "interview_time": interview.interview_time if interview else None,
            "interview_mode": interview.interview_mode if interview else None,
            "salary_offered": interview.salary_offered if interview else None,
        })

    return jsonify(result)


@app.route("/student/profile", methods=["GET"])
@jwt_required()
def student_profile():
    user_id = int(get_jwt_identity())
    user = SystemUser.query.get(user_id)
    student = StudentProfile.query.filter_by(user_id=user_id).first()

    if not user or not student:
        return jsonify({"msg": "Student not found"}), 404

    return jsonify({
        "name": user.name,
        "email": user.email_address,
        "studentName": student.studentName
          or user.name,
        "department": student.department or "",
        "cgpa": student.cgpa or "",
        "skills": student.skills
          or "",
        "education": student.education or "",
        "resume": student.resume
        or ""
    }), 200


@app.route("/student/profile", methods=["PUT"])
@jwt_required()
def update_student_profile():
    user_id = int(get_jwt_identity())
    data = request.get_json()
    student = StudentProfile.query.filter_by(user_id=user_id).first()

    if not student:
        return jsonify({"msg": "Student not found"}), 404

    # jo bhi bheja h woh update krdo
    student.department = data.get("department", student.department)
    student.cgpa = data.get("cgpa", student.cgpa)
    student.skills = data.get("skills", student.skills)
    student.education = data.get("education", student.education)
    student.resume = data.get("resume", student.resume)
    db.session.commit()
    return jsonify({"message": "Profile updated successfully"}), 200


# student apni applications ka csv export krega
@app.route("/student/export-applications", methods=["POST"])
@jwt_required()
def student_export_applications():
    user_id = int(get_jwt_identity())

    exp_job = ExportJob(
        user_id=user_id,
        export_type="applications",
        status="pending"
    )
    db.session.add(exp_job)
    db.session.commit()

    # celery task trigger kro
    task = export_csv_task.delay(exp_job.id, user_id, "applications")

    exp_job.task_id = task.id
    db.session.commit()

    return jsonify({
        "msg": "Export shuru ho gaya! Thodi der mein taiyar hoga.",
        "export_id": exp_job.id
    }), 202


# ADMIN

@app.route("/admin/profile", methods=["GET"])
@jwt_required()
def admin_profile():
    user_id = int(get_jwt_identity())
    user = SystemUser.query.get(user_id)

    if user.system_user_role != "admin":
        return jsonify({"msg": "Admin access required"}), 403

    return jsonify({"name": user.name, "email": user.email_address})


@app.route("/admin/stats", methods=["GET"])
@jwt_required()
def admin_stats():
    user_id = int(get_jwt_identity())
    admin = SystemUser.query.get(user_id)

    if admin.system_user_role != "admin":
        return jsonify({"msg": "Admin access required"}), 403

    # stats bhi cache krlo - bar bar hit hoti h
    cache_key = "admin_stats"
    cached = get_cache(cache_key)

    if cached:
        return jsonify(cached), 200

    result = {
        "total_companies": SystemUser.query.filter_by(system_user_role="company").count(),
        "total_students": SystemUser.query.filter_by(system_user_role="student").count(),
        "total_drives": Job.query.filter_by(closed=False).count(),

        "total_applications": Application.query.count(),
        "total_pending_jobs": Job.query.filter_by(approve=False, closed=False).count()
    }

    set_cache(cache_key, result, ttl=120)  # 2 min cache stats ke liye

    return jsonify(result)


@app.route("/admin/companies", methods=["GET"])
@jwt_required()
def get_all_companies():
    user_id = int(get_jwt_identity())
    admin = SystemUser.query.get(user_id)

    if admin.system_user_role != "admin":
        return jsonify({"msg": "Admin access required"}), 403

    companies_users = SystemUser.query.filter_by(system_user_role="company").all()
    result = []

    for user in companies_users:
        company = CompanyProfile.query.filter_by(user_id=user.id).first()
        result.append({
            "id": company.id if company else None,
            "user_id": user.id,
            "company_name": company.company_name if company else user.name,
            "email": user.email_address,
            "industry": company.industry
            if company else "",
            "location": company.location
              if company else "",
            "approved": user.approve,
            "blacklisted": user.is_blacklisted
        })

    return jsonify(result)


@app.route("/admin/students", methods=["GET"])
@jwt_required()
def get_all_students():
    user_id = int(get_jwt_identity())
    admin = SystemUser.query.get(user_id)

    if admin.system_user_role != "admin":
        return jsonify({"msg": "Admin access required"}), 403

    students = StudentProfile.query.all()
    result = []

    for stu in students:
        user = SystemUser.query.get(stu.user_id)
        result.append({
            "id": stu.id,
            "user_id": stu.user_id,
            "name": user.name
            if user
              else "",
            "email": user.email_address if user
              else "",
            "department": stu.department or "",
            "cgpa": stu.cgpa or "",
            "skills": stu.skills or "",
            "blacklisted": user.is_blacklisted
            if user else False
        })

    return jsonify(result)


@app.route("/admin/pending-companies", methods=["GET"])
@jwt_required()
def get_pending_companies():
    user_id = int(get_jwt_identity())
    admin = SystemUser.query.get(user_id)

    if admin.system_user_role != "admin":
        return jsonify({"msg": "Admin access required"}), 403

    # jinhe abhi approve nhi kiya
    pending_users = SystemUser.query.filter_by(system_user_role="company", approve=False).all()
    result = []

    for user in pending_users:
        company = CompanyProfile.query.filter_by(user_id=user.id).first()
        result.append({
            "id": user.id,
            "company_name": company.company_name if company else user.name,
            "email": user.email_address,
            "industry": company.industry if company else "",
            "location": company.location if company else ""
        })

    return jsonify(result)


@app.route("/admin/approve-company/<int:user_id>", methods=["POST"])
@jwt_required()
def approve_company(user_id):
    admin_id = int(get_jwt_identity())
    admin = SystemUser.query.get(admin_id)

    if admin.system_user_role != "admin":
        return jsonify({"msg": "Admin access required"}), 403

    user = SystemUser.query.get(user_id)

    if not user or user.system_user_role != "company":
        return jsonify({"msg": "Company not found"}), 404

    user.approve = True
    db.session.commit()

    # approve ke baad stats cache clear kro
    clear_cache("admin_stats")

    return jsonify({"message": "Company approved successfully"})


@app.route("/admin/toggle-blacklist/<int:user_id>", methods=["POST"])
@jwt_required()
def toggle_blacklist(user_id):
    admin_id = int(get_jwt_identity())
    admin = SystemUser.query.get(admin_id)

    if admin.system_user_role != "admin":
        return jsonify({"msg": "Admin access required"}), 403

    user = SystemUser.query.get(user_id)

    if not user:
        return jsonify({"msg": "User not found"}), 404

    user.is_blacklisted = not user.is_blacklisted

    # agar company blacklist hui toh uske saare drives band krdo

    if user.system_user_role == "company" and user.is_blacklisted:
        company = CompanyProfile.query.filter_by(user_id=user.id).first()

        if company:
            Job.query.filter_by(company_id=company.id, closed=False).update({"closed": True})

    db.session.commit()

    # blacklist pe cache bhi clear kro
    clear_cache("student_jobs_*")
    clear_cache("student_companies_*")
    clear_cache("admin_stats")

    status = "blacklisted" if user.is_blacklisted else "removed from blacklist"
    return jsonify({"message": f"User {status} successfully", "blacklisted": user.is_blacklisted})


@app.route("/admin/pending-jobs", methods=["GET"])
@jwt_required()
def get_pending_jobs():
    user_id = int(get_jwt_identity())
    admin = SystemUser.query.get(user_id)

    if admin.system_user_role != "admin":
        return jsonify({"msg": "Admin access required"}), 403

    # jo jobs abhi approve nhi hui
    jobs = Job.query.filter_by(approve=False, closed=False).all()
    result = []

    for job in jobs:
        company = CompanyProfile.query.get(job.company_id)
        result.append({
            "id": job.id,
            "title": job.title,
            "salary": job.salary
            or "",
            "job_type": job.job_type or "",
            "company_name": company.company_name if company
            else "Unknown",
            "created_at": job.create.strftime("%d-%m-%Y") if job.create
              else ""
        })

    return jsonify(result), 200


@app.route("/admin/approve-job/<int:job_id>", methods=["POST"])
@jwt_required()

def approve_job(job_id):
    user_id = int(get_jwt_identity())

    admin = SystemUser.query.get(user_id)

    if admin.system_user_role != "admin":
        return jsonify({"msg": "Admin access required"}), 403

    job = Job.query.get(job_id)

    if not job:
        return jsonify({"msg": "Job not found"}), 404

    job.approve = True
    db.session.commit()

    # approve ke baad student wala cache refresh kro
    clear_cache("student_jobs_*")
    clear_cache("student_companies_*")
    clear_cache("admin_stats")

    return jsonify({"message": "Job approved"}), 200


@app.route("/admin/reject-job/<int:job_id>", methods=["DELETE"])
@jwt_required()
def reject_job(job_id):
    user_id = int(get_jwt_identity())
    admin = SystemUser.query.get(user_id)

    if admin.system_user_role != "admin":
        return jsonify({"msg": "Admin access required"}), 403

    job = Job.query.get(job_id)

    if not job:
        return jsonify({"msg": "Job not found"}), 404

    # job delete krne se pehle uski applications bhi hatao
    Application.query.filter_by(job_id=job_id).delete()
    db.session.delete(job)
    db.session.commit()

    clear_cache("student_jobs_*")
    clear_cache("admin_stats")

    return jsonify({"message": "Job rejected and deleted"}), 200


@app.route("/admin/ongoing-drives", methods=["GET"])
@jwt_required()
def get_ongoing_drives():
    user_id = int(get_jwt_identity())
    admin = SystemUser.query.get(user_id)

    if admin.system_user_role != "admin":
        return jsonify({"msg": "Admin access required"}), 403

    drives = Job.query.filter_by(closed=False).all()
    result = []

    for idx, drive in enumerate(drives, 1001):
        company = CompanyProfile.query.get(drive.company_id)
        apps_count = Application.query.filter_by(job_id=drive.id).count()
        result.append({
            "sr_no": idx,
            "id": drive.id,
            "drive_name": drive.title,
            "company_name": company.company_name
            if company else "Unknown",
            "applications": apps_count,
            "approved": drive.approve
        })

    return jsonify(result)


@app.route("/admin/drive/<int:drive_id>", methods=["GET"])
@jwt_required()
def get_drive_details(drive_id):
    user_id = int(get_jwt_identity())
    admin = SystemUser.query.get(user_id)

    if admin.system_user_role != "admin":
        return jsonify({"msg": "Admin access required"}), 403

    drive = Job.query.get(drive_id)

    if not drive:
        return jsonify({"msg": "Drive not found"}), 404

    company = CompanyProfile.query.get(drive.company_id)

    return jsonify({
        "drive_name": drive.title,
        "job_title": drive.title,
        "description": drive.desc,
        "skills_required": drive.skills_req,
        "salary": drive.salary,
        "job_type": drive.job_type,
        "eligibility": drive.eligibility,
        "location": company.location
        if company
          else "N/A",
        "company_name": company.company_name
        if company
        else "Unknown",
        "posted_date": drive.create.strftime("%d/%m/%Y")
        if drive.create else "N/A",
        "deadline": drive.deadline.strftime("%d/%m/%Y") if drive.deadline else "N/A"
    })


@app.route("/admin/complete-drive/<int:drive_id>", methods=["POST"])
@jwt_required()
def complete_drive(drive_id):
    user_id = int(get_jwt_identity())
    admin = SystemUser.query.get(user_id)

    if admin.system_user_role != "admin":
        return jsonify({"msg": "Admin access required"}), 403

    drive = Job.query.get(drive_id)

    if not drive:
        return jsonify({"msg": "Drive not found"}), 404

    drive.closed = True
    db.session.commit()

    clear_cache("admin_stats")

    return jsonify({"message": "Drive marked as completed"})


@app.route("/admin/applications", methods=["GET"])
@jwt_required()
def get_all_applications():
    user_id = int(get_jwt_identity())
    admin = SystemUser.query.get(user_id)

    if admin.system_user_role != "admin":
        return jsonify({"msg": "Admin access required"}), 403

    applications = Application.query.order_by(Application.apply.desc()).all()
    result = []

    for idx, app in enumerate(applications, 1):
        student = StudentProfile.query.get(app.student_id)
        student_user = SystemUser.query.get(student.user_id) if student else None
        job = Job.query.get(app.job_id)
        company = CompanyProfile.query.get(job.company_id) if job else None
        result.append({
            "sr_no": idx,
            "id": app.id,
            "student_name": student_user.name if student_user

              else "Unknown",
            "drive_name": job.title if job else "Unknown",
            "company_name": company.company_name if company
            else "Unknown",
            "date": app.apply.strftime("%d/%m/%Y")
            if app.apply else "",
            "status": app.status
        })

    return jsonify(result)


@app.route("/admin/application/<int:app_id>", methods=["GET"])
@jwt_required()
def get_application_details(app_id):
    user_id = int(get_jwt_identity())
    admin = SystemUser.query.get(user_id)

    if admin.system_user_role != "admin":
        return jsonify({"msg": "Admin access required"}), 403

    app = Application.query.get(app_id)

    if not app:
        return jsonify({"msg": "Application not found"}), 404

    student = StudentProfile.query.get(app.student_id)
    student_user = SystemUser.query.get(student.user_id) if student else None
    job = Job.query.get(app.job_id)
    company = CompanyProfile.query.get(job.company_id) if job else None

    # interview schedule bhi attach kro agar h
    interview = InterviewSchedule.query.filter_by(application_id=app_id).first()

    return jsonify({
        "student_name": student_user.name
        if student_user
        else "Unknown",
        "student_email": student_user.email_address
          if student_user else "",
        "department": student.department if student else "",
        "cgpa": student.cgpa
        if student else "",
        "skills": student.skills if student else "",
        "resume": student.resume if student else "",
        "drive_name": job.title
        if job else "",
        "job_title": job.title if job
          else "",
        "company_name": company.company_name if company
          else "",
        "apply_date": app.apply.strftime("%d/%m/%Y") if app.apply else "",
        "status": app.status,

        # interview details agar schedule h
        "interview_date": interview.interview_date.strftime("%d/%m/%Y")
        if interview and interview.interview_date else None,
        "interview_time": interview.interview_time if interview else None,
        "interview_mode": interview.interview_mode if interview else None,
        "venue": interview.venue if interview else None,
        "meet_link": interview.meet_link if interview else None,
        "salary_offered": interview.salary_offered if interview else None,
    })


# admin monthly placement report trigger krega
@app.route("/admin/generate-report/<int:company_id>", methods=["POST"])
@jwt_required()
def trigger_placement_report(company_id):
    user_id = int(get_jwt_identity())
    admin = SystemUser.query.get(user_id)

    if admin.system_user_role != "admin":
        return jsonify({"msg": "Admin access required"}), 403

    data = request.get_json() or {}
    month = data.get("month", datetime.now().month)
    year  = data.get("year", datetime.now().year)

    # celery task trigger kro
    task = generate_placement_report.delay(company_id, month, year)

    return jsonify({
        "msg": "Report generate ho rha h background mein",
        "task_id": task.id
    }), 202


if __name__ == '__main__':
    with app.app_context():
        db.create_all()

        # agar admin nhi h toh bna do
        existing_admin = SystemUser.query.filter_by(system_user_role="admin").first()

        if not existing_admin:
            admin_db = SystemUser(
                name="admin",
                password="admin",
                email_address="11d@gmail.com",
                system_user_role="admin",
                approve=True
            )
            db.session.add(admin_db)
            db.session.commit()
            print("Admin created: admin@placement.com / admin123")
            #
#
    app.run(debug=True, use_reloader=False, port=5001)