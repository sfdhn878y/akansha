from flask import Flask,request,jsonify,session
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime


app = Flask(__name__)
print("Flask app initalize ho gya")
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
app.secret_key = "123"

#har user ka data stire krta h (patient, doctor, admin)
#Login ke liye username and assword yahi se check hota hai

class SystemUser(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100), nullable=False)
    email_address = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    contact = db.Column(db.String(15))
    gender = db.Column(db.String(20))

    # admin / student / company
    system_user_role = db.Column(db.String(20), nullable=False)

    # company approval
    approve = db.Column(db.Boolean, default=False)

    create = db.Column(db.DateTime, default=datetime.utcnow)

    stu_profile = db.relationship(
        "StudentProfile", back_populates="user",
    )
    
    comp_profile = db.relationship(
        "CompanyProfile", back_populates="user", 
    )


class StudentProfile(db.Model):
    __tablename__ = "student_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    department = db.Column(db.String(100))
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
    skills = db.Column(db.String(200))
    salary = db.Column(db.String(50))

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


# ROUTES
@app.route('/register', methods=['POST'])
def register():

    data = request.json

    name = data['name']
    email = data['email_address']
    password = data['password']
    contact = data['contact']     # phone ki jagah contact
    gender = data['gender']

    role = data['system_user_role']

    # check if email already exists
    user = SystemUser.query.filter_by(email_address=email).first()
    if user:
        return {"message": "User already exist"}, 400

    new_user = SystemUser(
        name=name,
        email_address=email,
        password=password,
        contact=contact,     # phone ki jagah contact
        gender=gender,
        system_user_role=role
    )

    db.session.add(new_user)
    db.session.commit()

    return {"message": "Registration successful"}, 201

@app.route('/sign_in', methods=['POST'])
def sign_in():

    data = request.json

    email = data['email_address']
    password = data['password']

    user = SystemUser.query.filter_by(email_address=email).first()

    if not user:
        return {"message": "User not found"}, 404

    if user.password == password:
        return {
            "message": "Login successful",
            "role": user.system_user_role
        }, 200
    else:
        return {"message": "Wrong password"}, 401





if __name__ == '__main__': #Agar ye file direct run ho rhi h
    print("App start hone wala h")
    with app.app_context(): #Applicatin ke special area mein jao
        print("Database  chal gaya")
        db.create_all()     
        existing_admin = SystemUser.query.filter_by(name="admin").first()# admin naam ka user dhundho
        
        if not existing_admin:
            admin_db = SystemUser( #Nya admin user bnao
                name="admin",
                password="admin",
                email_address="11d@gmail.com",
                system_user_role="admin"
            )
            
            db.session.add(admin_db) #Admin user ko database mein add karo
            db.session.commit() #Database mein changes save karo
    app.run(debug=True)#Applic chlao or erors dikhao