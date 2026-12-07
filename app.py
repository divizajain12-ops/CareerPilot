import os, json
from datetime import datetime, date
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-change-this-secret")
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL", "sqlite:///careerpilot.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["UPLOAD_FOLDER"] = os.path.join(app.root_path, "static", "uploads")
app.config["MAX_CONTENT_LENGTH"] = 3 * 1024 * 1024
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(160), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    college = db.Column(db.String(160), default="")
    degree = db.Column(db.String(100), default="B.Tech")
    branch = db.Column(db.String(100), default="Computer Science")
    graduation_year = db.Column(db.Integer, default=2027)
    cgpa = db.Column(db.Float, default=0)
    skills = db.Column(db.Text, default="")
    interests = db.Column(db.Text, default="")
    profile_image = db.Column(db.String(300), default="")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    scores = db.relationship("Score", backref="user", cascade="all,delete-orphan")
    applications = db.relationship("Application", backref="user", cascade="all,delete-orphan")

class Score(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    category = db.Column(db.String(80), nullable=False)
    score = db.Column(db.Float, nullable=False)
    max_score = db.Column(db.Float, default=100)
    assessed_on = db.Column(db.Date, default=date.today)
    notes = db.Column(db.String(300), default="")

class Opportunity(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    company = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(140), nullable=False)
    location = db.Column(db.String(120), default="India")
    job_type = db.Column(db.String(50), default="Full-time")
    min_cgpa = db.Column(db.Float, default=0)
    skills = db.Column(db.String(300), default="")
    deadline = db.Column(db.Date, nullable=True)
    link = db.Column(db.String(500), default="")
    description = db.Column(db.Text, default="")

class Application(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    opportunity_id = db.Column(db.Integer, db.ForeignKey("opportunity.id"), nullable=True)
    company = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(140), nullable=False)
    status = db.Column(db.String(40), default="Applied")
    applied_on = db.Column(db.Date, default=date.today)
    notes = db.Column(db.String(500), default="")
    opportunity = db.relationship("Opportunity")



class Course(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(180), nullable=False)
    provider = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(80), default="Technology")
    level = db.Column(db.String(40), default="Beginner")
    url = db.Column(db.String(500), nullable=False)
    description = db.Column(db.String(500), default="")
    free = db.Column(db.Boolean, default=True)

class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    topic = db.Column(db.String(80), nullable=False)
    difficulty = db.Column(db.String(30), default="Medium")
    prompt = db.Column(db.Text, nullable=False)
    option_a = db.Column(db.String(300), nullable=False)
    option_b = db.Column(db.String(300), nullable=False)
    option_c = db.Column(db.String(300), nullable=False)
    option_d = db.Column(db.String(300), nullable=False)
    correct = db.Column(db.String(1), nullable=False)
    explanation = db.Column(db.Text, default="")

class MockAttempt(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    topic = db.Column(db.String(80), nullable=False)
    total = db.Column(db.Integer, nullable=False)
    correct = db.Column(db.Integer, nullable=False)
    attempted_on = db.Column(db.DateTime, default=datetime.utcnow)

class ChatMessage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


def current_user():
    uid = session.get("user_id")
    return db.session.get(User, uid) if uid else None

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not current_user():
            flash("Please sign in to continue.", "info")
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

@app.context_processor
def inject_user():
    return {"current_user": current_user()}

def career_recommendations(user):
    skills = {s.strip().lower() for s in (user.skills or "").split(",") if s.strip()}
    interests = (user.interests or "").lower()
    paths = [
        ("Software Engineer", {"python","java","c++","javascript","sql","dsa","git"}, "Build applications, APIs and reliable software. Strengthen DSA, OOP, databases and one deployable project.", "Problem solving, coding, systems"),
        ("Data Analyst", {"sql","python","excel","power bi","tableau","statistics"}, "Turn raw data into useful decisions. Practise SQL, spreadsheets, statistics and dashboards.", "Data, business questions, visualisation"),
        ("AI / ML Engineer", {"python","machine learning","pandas","numpy","tensorflow","pytorch"}, "Develop and evaluate intelligent systems. Build foundations in Python, maths, ML and model evaluation.", "AI, experimentation, mathematics"),
        ("Cloud / DevOps Engineer", {"linux","aws","azure","docker","kubernetes","git","python"}, "Automate delivery and operate cloud infrastructure. Learn Linux, networking, containers and CI/CD.", "Infrastructure, automation, reliability"),
        ("Cybersecurity Analyst", {"linux","networking","python","security","sql"}, "Help protect systems and investigate risks. Learn networking, operating systems and defensive security.", "Security, investigation, systems"),
        ("Product / Business Analyst", {"excel","sql","communication","power bi","figma"}, "Connect user needs, data and product decisions. Practise requirements, metrics and clear communication.", "Products, people, strategy"),
    ]
    results=[]
    for title, required, desc, fit in paths:
        overlap = len(skills & required)
        interest_bonus = 2 if any(w in interests for w in title.lower().split() if len(w)>3) else 0
        score = min(98, 25 + overlap*13 + interest_bonus*5)
        results.append({"title":title,"match":score,"description":desc,"fit":fit,"missing":sorted(required-skills)[:5]})
    return sorted(results,key=lambda x:x["match"],reverse=True)

@app.route("/")
def index():
    if current_user(): return redirect(url_for("dashboard"))
    return render_template("landing.html")

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method=="POST":
        name=request.form.get("name","").strip(); email=request.form.get("email","").strip().lower()
        password=request.form.get("password","")
        if not name or not email or len(password)<8:
            flash("Enter your name, a valid email and a password with at least 8 characters.", "error")
        elif User.query.filter_by(email=email).first():
            flash("An account with that email already exists.", "error")
        else:
            user=User(name=name,email=email,password_hash=generate_password_hash(password))
            db.session.add(user); db.session.commit(); session["user_id"]=user.id
            flash("Account created. Complete your profile to get better recommendations.", "success")
            return redirect(url_for("profile"))
    return render_template("auth.html", mode="register")

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method=="POST":
        user=User.query.filter_by(email=request.form.get("email","").strip().lower()).first()
        if user and check_password_hash(user.password_hash,request.form.get("password","")):
            session["user_id"]=user.id; return redirect(url_for("dashboard"))
        flash("Incorrect email or password.", "error")
    return render_template("auth.html", mode="login")

@app.route("/logout")
def logout():
    session.clear(); return redirect(url_for("index"))

@app.route("/dashboard")
@login_required
def dashboard():
    u=current_user(); scores=Score.query.filter_by(user_id=u.id).order_by(Score.assessed_on.desc()).all()
    apps=Application.query.filter_by(user_id=u.id).order_by(Application.applied_on.desc()).limit(5).all()
    opportunities=Opportunity.query.order_by(Opportunity.deadline.asc().nullslast()).limit(4).all()
    avg=round(sum((s.score/s.max_score*100) for s in scores if s.max_score)/len([s for s in scores if s.max_score]),1) if scores else 0
    return render_template("dashboard.html", user=u,scores=scores[:5],apps=apps,opportunities=opportunities,avg=avg,recommendations=career_recommendations(u)[:3])

@app.route("/profile", methods=["GET","POST"])
@login_required
def profile():
    u=current_user()
    if request.method=="POST":
        u.name=request.form.get("name","").strip() or u.name
        u.college=request.form.get("college","").strip()
        u.degree=request.form.get("degree","").strip()
        u.branch=request.form.get("branch","").strip()
        u.graduation_year=int(request.form.get("graduation_year") or 2027)
        try: u.cgpa=float(request.form.get("cgpa") or 0)
        except ValueError: u.cgpa=0
        u.skills=request.form.get("skills","").strip()
        u.interests=request.form.get("interests","").strip()
        db.session.commit(); flash("Profile saved.", "success"); return redirect(url_for("profile"))
    return render_template("profile.html",user=u)

@app.route("/scores", methods=["GET","POST"])
@login_required
def scores():
    if request.method=="POST":
        try:
            score=float(request.form["score"]); maximum=float(request.form.get("max_score") or 100)
            if maximum<=0 or score<0 or score>maximum: raise ValueError()
            item=Score(user_id=current_user().id,category=request.form["category"].strip(),score=score,max_score=maximum,notes=request.form.get("notes","").strip())
            db.session.add(item); db.session.commit(); flash("Assessment score added.", "success")
        except (ValueError,KeyError): flash("Check the score and maximum score values.", "error")
        return redirect(url_for("scores"))
    items=Score.query.filter_by(user_id=current_user().id).order_by(Score.assessed_on.desc()).all()
    return render_template("scores.html",scores=items)

@app.post("/scores/<int:item_id>/delete")
@login_required
def delete_score(item_id):
    item=Score.query.filter_by(id=item_id,user_id=current_user().id).first_or_404()
    db.session.delete(item); db.session.commit(); flash("Score removed.", "success"); return redirect(url_for("scores"))

@app.route("/careers")
@login_required
def careers():
    return render_template("careers.html",recommendations=career_recommendations(current_user()),user=current_user())

@app.route("/opportunities")
@login_required
def opportunities():
    q=request.args.get("q","").strip()
    query=Opportunity.query
    if q: query=query.filter(db.or_(Opportunity.company.ilike(f"%{q}%"),Opportunity.role.ilike(f"%{q}%"),Opportunity.skills.ilike(f"%{q}%")))
    return render_template("opportunities.html",opportunities=query.order_by(Opportunity.deadline.asc().nullslast()).all(),q=q)

@app.post("/opportunities/<int:opp_id>/apply")
@login_required
def apply(opp_id):
    opp=Opportunity.query.get_or_404(opp_id)
    exists=Application.query.filter_by(user_id=current_user().id,opportunity_id=opp.id).first()
    if not exists:
        db.session.add(Application(user_id=current_user().id,opportunity_id=opp.id,company=opp.company,role=opp.role))
        db.session.commit(); flash("Added to your application tracker.", "success")
    else: flash("This opportunity is already in your tracker.", "info")
    return redirect(url_for("applications"))

@app.route("/applications", methods=["GET","POST"])
@login_required
def applications():
    if request.method=="POST":
        db.session.add(Application(user_id=current_user().id,company=request.form["company"].strip(),role=request.form["role"].strip(),status=request.form.get("status","Applied"),notes=request.form.get("notes","").strip()))
        db.session.commit(); flash("Application added.", "success"); return redirect(url_for("applications"))
    items=Application.query.filter_by(user_id=current_user().id).order_by(Application.applied_on.desc()).all()
    return render_template("applications.html",applications=items)

@app.post("/applications/<int:item_id>/update")
@login_required
def update_application(item_id):
    item=Application.query.filter_by(id=item_id,user_id=current_user().id).first_or_404()
    status=request.form.get("status","Applied")
    if status in ["Interested","Applied","Assessment","Interview","Offer","Rejected"]:
        item.status=status; db.session.commit(); flash("Application status updated.", "success")
    return redirect(url_for("applications"))

@app.post("/applications/<int:item_id>/delete")
@login_required
def delete_application(item_id):
    item=Application.query.filter_by(id=item_id,user_id=current_user().id).first_or_404()
    db.session.delete(item); db.session.commit(); return redirect(url_for("applications"))

@app.route("/api/recommendations")
@login_required
def api_recommendations():
    return jsonify(career_recommendations(current_user()))



@app.route("/courses")
@login_required
def courses():
    category = request.args.get("category", "").strip()
    query = Course.query
    if category:
        query = query.filter_by(category=category)
    categories = [r[0] for r in db.session.query(Course.category).distinct().all()]
    return render_template("courses.html", courses=query.order_by(Course.provider, Course.title).all(), categories=categories, selected=category)

@app.route("/practice")
@login_required
def practice():
    topics = [r[0] for r in db.session.query(Question.topic).distinct().all()]
    selected = request.args.get("topic", topics[0] if topics else "")
    questions = Question.query.filter_by(topic=selected).all()
    return render_template("practice.html", topics=topics, selected=selected, questions=questions)

@app.post("/mock-test/submit")
@login_required
def submit_mock():
    topic = request.form.get("topic", "").strip()
    questions = Question.query.filter_by(topic=topic).all()
    correct = 0
    for q in questions:
        if request.form.get(str(q.id)) == q.correct:
            correct += 1
    if questions:
        attempt = MockAttempt(user_id=current_user().id, topic=topic, total=len(questions), correct=correct)
        db.session.add(attempt)
        db.session.commit()
        flash(f"Mock test completed: {correct}/{len(questions)} correct ({round(correct/len(questions)*100)}%). Review explanations below.", "success")
    return redirect(url_for("practice", topic=topic))

@app.route("/mock-history")
@login_required
def mock_history():
    attempts = MockAttempt.query.filter_by(user_id=current_user().id).order_by(MockAttempt.attempted_on.desc()).all()
    return render_template("mock_history.html", attempts=attempts)

@app.route("/chat", methods=["GET", "POST"])
@login_required
def chat():
    if request.method == "POST":
        message = request.form.get("message", "").strip()
        if message:
            db.session.add(ChatMessage(user_id=current_user().id, role="user", content=message[:2000]))
            answer = careerpilot_reply(message, current_user())
            db.session.add(ChatMessage(user_id=current_user().id, role="assistant", content=answer))
            db.session.commit()
        return redirect(url_for("chat"))
    history = ChatMessage.query.filter_by(user_id=current_user().id).order_by(ChatMessage.created_at.asc()).limit(80).all()
    return render_template("chat.html", history=history)

@app.post("/profile/photo")
@login_required
def upload_profile_photo():
    from werkzeug.utils import secure_filename
    file = request.files.get("photo")
    if not file or not file.filename:
        flash("Choose an image first.", "error")
        return redirect(url_for("profile"))
    ext = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if ext not in {"png", "jpg", "jpeg", "webp"}:
        flash("Use a PNG, JPG or WEBP image.", "error")
        return redirect(url_for("profile"))
    filename = secure_filename(f"user_{current_user().id}.{ext}")
    file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))
    current_user().profile_image = f"uploads/{filename}"
    db.session.commit()
    flash("Profile photo updated.", "success")
    return redirect(url_for("profile"))

def careerpilot_reply(message, user):
    """Offline helper. Add a server-side LLM provider later via an environment key."""
    q = message.lower()
    if any(k in q for k in ["resume", "cv"]):
        return "For a stronger resume, keep it to one page if you are early-career. Lead with projects and measurable outcomes, list your technical skills honestly, and tailor keywords to each role. If you share a role description, I can help you map your experience to it."
    if any(k in q for k in ["interview", "hr round"]):
        return "Try this structure: (1) introduce yourself in 45–60 seconds, (2) explain one project and your exact contribution, (3) give a specific example of solving a problem, and (4) explain why the role fits your interests. Practise aloud and keep answers evidence-based."
    if any(k in q for k in ["cgpa", "backlog", "marks", "score"]):
        return f"Your saved profile CGPA is {user.cgpa or 'not added yet'}. Focus on meeting each employer's published eligibility criteria, while building demonstrable projects and interview skills. Add your latest scores in the Scores & Progress section so you can track trends."
    if any(k in q for k in ["roadmap", "learn", "start", "study"]):
        return "A practical 4-week starting plan: Week 1—choose one target role and revise fundamentals; Week 2—practise DSA or role-specific exercises for 45 minutes daily; Week 3—build or improve one portfolio project; Week 4—revise your resume and complete two timed mock interviews. Track your progress in CareerPilot."
    if any(k in q for k in ["career", "role", "job"]):
        top = career_recommendations(user)[:3]
        return "Based on the skills currently in your profile, explore: " + "; ".join(f"{x['title']} ({x['match']}% indicative match)" for x in top) + ". These are starting points, not a formal aptitude assessment. Add more skills and interests to improve the suggestions."
    return "I’m CareerPilot’s study and career helper. I can help with career paths, placement preparation, resumes, interviews, DSA practice and learning plans. Tell me your target role, current skills and what you’re stuck on. Note: this starter version uses an offline helper, not a live LLM yet."


@app.route("/health")
def health(): return jsonify({"status":"ok","service":"CareerPilot AI"})

def seed():
    if Opportunity.query.count(): return
    samples=[
        ("TCS","Ninja / Digital Trainee","India","Full-time",6.0,"Java, Python, SQL, DSA","2027-01-15","https://www.tcs.com/careers","Illustrative sample listing. Verify eligibility and dates on the official careers page."),
        ("Infosys","Systems Engineer","India","Full-time",6.0,"Java, Python, SQL, communication","2027-01-20","https://career.infosys.com/","Illustrative sample listing. Verify eligibility and dates on the official careers page."),
        ("Deloitte","Analyst - Technology","India","Full-time",6.5,"SQL, Python, problem solving","2027-02-01","https://www.deloitte.com/global/en/careers.html","Illustrative sample listing. Verify eligibility and dates on the official careers page."),
        ("Amazon","Software Development Engineer Intern","India","Internship",7.0,"DSA, Java, Python, OOP","2027-02-10","https://www.amazon.jobs/","Illustrative sample listing. Verify eligibility and dates on the official careers page."),
    ]
    for c,r,l,t,g,s,d,link,desc in samples:
        db.session.add(Opportunity(company=c,role=r,location=l,job_type=t,min_cgpa=g,skills=s,deadline=date.fromisoformat(d),link=link,description=desc))
    db.session.commit()

with app.app_context():
    db.create_all()
    # Lightweight SQLite schema migration for existing local installs.
    try:
        columns = [row[1] for row in db.session.execute(db.text("PRAGMA table_info(user)")).fetchall()]
        if "profile_image" not in columns:
            db.session.execute(db.text("ALTER TABLE user ADD COLUMN profile_image VARCHAR(300) DEFAULT ''"))
            db.session.commit()
    except Exception:
        db.session.rollback()
    seed()
    if Course.query.count() == 0:
        courses = [
            ("Python for Everybody","freeCodeCamp","Programming","Beginner","https://www.freecodecamp.org/learn/scientific-computing-with-python/","Free interactive Python curriculum."),
            ("CS50x: Introduction to Computer Science","Harvard / edX","Computer Science","Beginner","https://cs50.harvard.edu/x/","Free to study; paid certificate optional."),
            ("Java Programming","Oracle","Programming","Beginner","https://dev.java/learn/","Official Java learning resources."),
            ("SQL Tutorial","SQLBolt","Databases","Beginner","https://sqlbolt.com/","Interactive SQL lessons and exercises."),
            ("Machine Learning Crash Course","Google","AI & Data","Intermediate","https://developers.google.com/machine-learning/crash-course","Free practical introduction to machine learning."),
            ("Git and GitHub","GitHub Skills","Tools","Beginner","https://skills.github.com/","Hands-on GitHub learning paths."),
            ("Problem Solving","HackerRank","DSA & Practice","Beginner","https://www.hackerrank.com/domains/algorithms","Free coding practice challenges."),
            ("Networking Basics","Cisco Networking Academy","Computer Science","Beginner","https://www.netacad.com/","Free learning resources; course availability may vary.")
        ]
        for title, provider, category, level, url, desc in courses:
            db.session.add(Course(title=title, provider=provider, category=category, level=level, url=url, description=desc))
    if Question.query.count() == 0:
        qs = [
            ("Python","Easy","What is the output of len([2, 4, 6])?","2","3","4","Error","B","The list contains three elements."),
            ("Python","Easy","Which keyword defines a function in Python?","func","define","def","function","C","The def keyword begins a function definition."),
            ("Python","Medium","What does a Python dictionary store?","Only values","Key-value pairs","Only keys","Ordered sets","B","Dictionaries map unique keys to values."),
            ("DSA","Easy","Which data structure follows FIFO?","Stack","Queue","Tree","Graph","B","A queue is first-in, first-out."),
            ("DSA","Easy","What is the time complexity of binary search on a sorted array?","O(n)","O(log n)","O(n²)","O(1) always","B","Binary search halves the search interval each step."),
            ("DSA","Medium","Which traversal of a BST returns values in sorted order?","Preorder","Postorder","Inorder","Level order","C","Inorder traversal visits left, root, then right."),
            ("SQL","Easy","Which SQL clause filters rows?","ORDER BY","WHERE","GROUP BY","JOIN","B","WHERE filters rows before grouping."),
            ("SQL","Medium","Which function counts rows?","SUM()","AVG()","COUNT()","TOTAL()","C","COUNT() returns the number of rows or non-null values."),
            ("Aptitude","Easy","A product costs ₹800 after a 20% discount. What was its original price?","₹900","₹960","₹1,000","₹1,200","C","800 is 80% of the original, so 800 / 0.8 = 1000."),
            ("Aptitude","Medium","If 5 workers finish a task in 12 days, how many days would 10 workers take at the same rate?","3","6","10","24","B","Doubling workers halves the time: 12 × 5 / 10 = 6.")
        ]
        for topic, diff, prompt, a, b, c, d, correct, explanation in qs:
            db.session.add(Question(topic=topic, difficulty=diff, prompt=prompt, option_a=a, option_b=b, option_c=c, option_d=d, correct=correct, explanation=explanation))
    db.session.commit()

if __name__=="__main__":
    app.run(debug=os.getenv("FLASK_DEBUG","false").lower()=="true",host="127.0.0.1",port=int(os.getenv("PORT",5000)))
