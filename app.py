from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs
from html import escape
import json
import os
import threading
import webbrowser

# =========================================================
# CAREERPATH AI 3.0 - standalone Python application
# No external packages required
# =========================================================

CATEGORIES = {
    "Programming": ["Python", "Java", "C", "C++", "JavaScript"],
    "Data Analytics": ["SQL", "Excel", "Power BI", "Tableau", "Statistics"],
    "Data Science": ["Pandas", "NumPy", "Machine Learning"],
    "Web Development": ["HTML", "CSS", "React"],
    "Database": ["MySQL", "MongoDB", "DBMS"],
    "Computer Science": ["DSA", "OOP", "Operating Systems"],
    "IT & Networking": ["Linux", "Networking", "Cybersecurity"],
    "Professional Skills": ["Communication", "Problem Solving", "Logical Reasoning"]
}

CAREERS = {
    "Data Analyst": ["Python", "SQL", "Excel", "Power BI", "Statistics"],
    "Data Scientist": ["Python", "SQL", "Statistics", "Machine Learning", "Pandas", "NumPy"],
    "Web Developer": ["HTML", "CSS", "JavaScript", "React"],
    "Python Developer": ["Python", "SQL", "OOP", "DSA"],
    "Software Developer": ["Java", "Python", "C++", "DSA", "OOP"],
    "Business Analyst": ["Excel", "SQL", "Power BI", "Communication", "Statistics"],
    "Cybersecurity Analyst": ["Linux", "Networking", "Cybersecurity", "Python"],
    "Database Administrator": ["SQL", "MySQL", "MongoDB", "DBMS"]
}

ALL_SKILLS = [skill for group in CATEGORIES.values() for skill in group]

# Five-question quizzes for each domain. The selected skill is shown
# in the report; questions assess foundational knowledge in its domain.
QUIZZES = {
    "Programming": [
        ("What is a variable used for?", ["To store a value", "To print a page", "To connect a monitor", "To delete a program"], 0, "A variable stores data that a program can use."),
        ("What is a loop used for?", ["Repeating instructions", "Styling a webpage", "Storing a picture", "Creating a database"], 0, "Loops repeat a block of instructions."),
        ("What is a function?", ["A reusable block of code", "A computer cable", "A file extension", "A database row"], 0, "Functions package reusable instructions."),
        ("What is debugging?", ["Finding and fixing errors", "Deleting all code", "Changing screen brightness", "Formatting a document"], 0, "Debugging is the process of finding and fixing program errors."),
        ("What is an array or list commonly used for?", ["Storing multiple values", "Displaying only images", "Connecting to Wi-Fi", "Changing fonts"], 0, "Arrays and lists store collections of values.")
    ],
    "Data Analytics": [
        ("What is data cleaning?", ["Finding and correcting data issues", "Deleting every record", "Changing a computer password", "Designing a logo"], 0, "Data cleaning improves data quality."),
        ("Which SQL command retrieves records?", ["SELECT", "INSERT", "UPDATE", "DROP"], 0, "SELECT retrieves data from a database."),
        ("What is a pivot table used for?", ["Summarizing data", "Writing code", "Editing videos", "Sending email"], 0, "Pivot tables summarize and analyze data."),
        ("What does a chart help communicate?", ["Patterns and comparisons", "Computer hardware", "Passwords", "Program syntax"], 0, "Charts communicate patterns and comparisons visually."),
        ("What does an average represent?", ["A measure of central tendency", "The largest value only", "The number of columns", "A data file type"], 0, "The mean is one measure of central tendency.")
    ],
    "Data Science": [
        ("What is a dataset?", ["A collection of data", "A programming keyboard", "A web browser", "A computer cable"], 0, "A dataset is a collection of related data."),
        ("What is a feature in machine learning?", ["An input variable", "A computer screen", "A file extension", "A keyboard shortcut"], 0, "A feature is an input variable used by a model."),
        ("What is a model trained to do?", ["Learn patterns from data", "Replace the operating system", "Create hardware", "Format a document"], 0, "A machine-learning model learns patterns from examples."),
        ("What is a missing value?", ["An absent data entry", "A duplicate chart", "A computer virus", "A file name"], 0, "A missing value is data that has not been recorded."),
        ("Why evaluate a model?", ["To measure its performance", "To change its color", "To rename the computer", "To delete the dataset"], 0, "Evaluation checks how well a model performs.")
    ],
    "Web Development": [
        ("What does HTML mainly define?", ["Webpage structure", "Database backups", "Network routing", "Operating system processes"], 0, "HTML defines the structure and content of a webpage."),
        ("What does CSS control?", ["Webpage appearance", "Database queries", "Server memory", "File permissions"], 0, "CSS controls webpage styling and layout."),
        ("What is JavaScript commonly used for on websites?", ["Interactivity", "Replacing the CPU", "Creating network cables", "Managing disk partitions"], 0, "JavaScript adds behavior and interactivity to webpages."),
        ("What is a hyperlink?", ["A clickable link to a resource", "A database table", "A programming loop", "A font style"], 0, "A hyperlink connects users to another page or resource."),
        ("What is a responsive website?", ["A site that adapts to screen sizes", "A site that only works offline", "A site with no layout", "A site made only of images"], 0, "Responsive design adapts layouts to different devices.")
    ],
    "Database": [
        ("What is a database?", ["An organized collection of data", "A presentation slide", "A computer mouse", "A web browser"], 0, "A database stores and organizes information."),
        ("What is a primary key?", ["A unique row identifier", "A duplicate value", "A chart title", "A file extension"], 0, "A primary key uniquely identifies a record."),
        ("What is a query?", ["A request for data or an operation", "A computer monitor", "A picture format", "A keyboard key"], 0, "A query requests or manipulates database information."),
        ("What is a collection in MongoDB?", ["A group of documents", "A spreadsheet formula", "A network protocol", "A CSS selector"], 0, "A MongoDB collection groups documents."),
        ("Why use a database index?", ["To help retrieve data faster", "To change text color", "To create a video", "To increase screen size"], 0, "Indexes can improve data retrieval speed.")
    ],
    "Computer Science": [
        ("Which data structure follows FIFO?", ["Queue", "Stack", "Tree", "Graph"], 0, "A queue follows First In, First Out."),
        ("Which data structure follows LIFO?", ["Stack", "Queue", "Graph", "Array"], 0, "A stack follows Last In, First Out."),
        ("What is an algorithm?", ["A sequence of steps to solve a problem", "A computer screen", "A file extension", "A network cable"], 0, "An algorithm is a defined sequence of steps."),
        ("What is inheritance in OOP?", ["A class deriving features from another class", "Deleting an object", "Sorting a list", "Changing a variable name"], 0, "Inheritance allows a class to reuse another class's behavior."),
        ("What does an operating system manage?", ["Computer resources", "Only website colors", "Only spreadsheets", "Only email messages"], 0, "An operating system manages hardware and software resources.")
    ],
    "IT & Networking": [
        ("What does an IP address identify?", ["A device interface on a network", "A spreadsheet cell", "A programming function", "A font family"], 0, "An IP address identifies an interface on an IP network."),
        ("What does DNS do?", ["Resolves domain names to IP addresses", "Edits photos", "Creates spreadsheets", "Compiles Java"], 0, "DNS translates domain names into network addresses."),
        ("Which Linux command lists files?", ["ls", "cd", "pwd", "mkdir"], 0, "ls lists directory contents."),
        ("What is phishing?", ["A deceptive attempt to steal information", "A backup strategy", "A data chart", "A programming language"], 0, "Phishing uses deceptive messages to obtain sensitive information."),
        ("Why install security updates?", ["To fix bugs and vulnerabilities", "To remove all files", "To disable passwords", "To reduce screen size"], 0, "Security updates can fix known vulnerabilities.")
    ],
    "Professional Skills": [
        ("What is active listening?", ["Paying attention and responding thoughtfully", "Interrupting often", "Ignoring the speaker", "Changing the subject"], 0, "Active listening involves attention and understanding."),
        ("What makes feedback useful?", ["Specific and actionable suggestions", "Personal attacks", "Vague comments", "No examples"], 0, "Useful feedback gives clear suggestions for improvement."),
        ("What is a good first step in problem-solving?", ["Understand the problem", "Guess randomly", "Ignore the facts", "Choose any answer"], 0, "Understanding the problem helps identify an appropriate solution."),
        ("What is teamwork?", ["Working together toward a shared goal", "Working against colleagues", "Avoiding communication", "Ignoring responsibilities"], 0, "Teamwork involves cooperation toward shared objectives."),
        ("What makes a presentation clear?", ["A structured message and relevant examples", "Tiny text on every slide", "No preparation", "Unrelated details"], 0, "Structure and relevant examples help an audience understand.")
    ]
}

def esc(value):
    return escape(str(value), quote=True)

def page_template(body, title="CareerPath AI 3.0"):
    return """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
*{box-sizing:border-box}
body{margin:0;background:#080d1b;color:#e8edff;font-family:Arial,sans-serif}
header{padding:24px 6%;background:#101a32;border-bottom:1px solid #293c61}
header h1{margin:0;color:#75e6ff;font-size:30px}
header p{color:#a7b5d4}
nav{display:flex;gap:10px;flex-wrap:wrap;margin-top:16px}
nav a{color:#aeefff;text-decoration:none;background:#192b4b;padding:10px 14px;border-radius:9px}
main{max-width:1150px;margin:28px auto;padding:0 18px}
.hero{padding:30px;border-radius:18px;background:linear-gradient(120deg,#152b50,#29204d);margin-bottom:24px}
.hero h2{font-size:30px;color:#8ceaff}
.panel,.category-card,.result-card{background:#111b31;border:1px solid #263c61;border-radius:15px;padding:21px;margin:17px 0}
.panel h2,.category-card h3{color:#82e7ff;margin-top:0}
label{display:block;margin:13px 0 7px;color:#b8c8e8}
input,select,textarea{width:100%;padding:12px;border:1px solid #334b70;border-radius:8px;background:#091326;color:white;font-size:15px}
textarea{min-height:120px}
button{border:0;border-radius:9px;background:linear-gradient(90deg,#12b8d9,#7565ff);color:white;padding:12px 18px;font-weight:bold;cursor:pointer;margin:7px 5px 7px 0}
button:hover{opacity:.86}
.grid,.category-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:14px}
.skill-grid{display:flex;flex-wrap:wrap;gap:7px}
.skill-btn{background:#1c3153}
.score,.big-score{font-size:38px;color:#9c8cff;font-weight:bold}
.big-score{font-size:50px;color:#7ce9ff}
.small{color:#9cabc9;font-size:13px}
.question{background:#172541;padding:16px;border-radius:10px;margin:13px 0}
.question label{display:flex;gap:10px;align-items:center;margin:10px 0}
.question input{width:auto}
.notice{color:#9eeac4}
footer{text-align:center;padding:28px;color:#8998b9}
a{color:#80eaff}
@media(max-width:600px){header h1{font-size:23px}.hero h2{font-size:24px}}
</style>
</head>
<body>
<header>
<h1>✦ CareerPath AI 3.0</h1>
<p>Your Intelligent Career Companion</p>
<nav>
<a href="/">Dashboard</a><a href="/#assessment">Skill Assessment</a>
<a href="/#twin">Career Twin</a><a href="/#resume">Resume Analyzer</a>
</nav>
</header>
<main>__BODY__</main>
<footer>CareerPath AI 3.0 | Created by Kajal Singh<br>
<span class="small">Educational prototype. Scores are indicative and are not employment guarantees.</span></footer>
</body></html>""".replace("__TITLE__", esc(title)).replace("__BODY__", body)

def section(title, content):
    return '<section class="panel"><h2>' + esc(title) + '</h2>' + content + '</section>'

def dashboard():
    category_html = ""
    for category, skills in CATEGORIES.items():
        buttons = ""
        for skill in skills:
            buttons += '<button class="skill-btn" type="button" onclick="location.href=\'/quiz?skill=' + esc(skill) + '\'">' + esc(skill) + ' →</button>'
        category_html += '<div class="category-card"><h3>' + esc(category) + '</h3><div class="skill-grid">' + buttons + '</div></div>'

    career_options = "".join('<option>' + esc(c) + '</option>' for c in CAREERS)
    skill_options = "".join('<option>' + esc(s) + '</option>' for s in ALL_SKILLS)

    body = """
<div class="hero">
<h2>Discover your potential. Design your future.</h2>
<p>Explore careers, assess your knowledge, identify skill gaps and plan your learning journey.</p>
<p class="small">Explore • Assess • Analyze • Simulate • Grow</p>
</div>
""" + section("01 | Student Profile", """
<form method="post" action="/report">
<label>Your name</label><input name="name" placeholder="Enter your name">
<label>Education</label><input name="education" placeholder="Example: BSc IT">
<label>Current skills (comma separated)</label><input name="skills" placeholder="Python, SQL, Excel">
<label>Interests (comma separated)</label><input name="interests" placeholder="Data, Technology, Business">
<label>Target career</label><select name="target">""" + career_options + """</select>
<label>Learning duration</label><select name="days"><option>30</option><option>60</option></select>
<button type="submit">Analyze My Career →</button></form>
""") + section("02 | Smart Skill Assessment", """
<p>Choose a category and select a skill to begin a knowledge assessment.</p>
<p class="small">Each assessment has five questions, difficulty selection, automatic scoring and answer explanations.</p>
""") + '<div class="category-grid" id="assessment">' + category_html + '</div>' + section("03 | Career Twin – What If Simulator", """
<p>Explore how learning a new skill could change your career readiness score.</p>
<form method="post" action="/simulate">
<label>Target career</label><select name="target">""" + career_options + """</select>
<label>Current skills (comma separated)</label><input name="skills" placeholder="Python, SQL, Excel">
<label>Skill to simulate learning</label><select name="new_skill">""" + skill_options + """</select>
<button type="submit">Simulate Future Profile →</button></form>
<p class="small">Illustrative rule-based simulation. It assumes the selected skill has been learned; it does not verify mastery.</p>
""") + section("04 | Resume Analyzer", """
<form method="post" action="/resume">
<label>Paste resume text</label><textarea name="resume" placeholder="Paste your resume text here"></textarea>
<button type="submit">Analyze Resume →</button></form>
""")
    return page_template(body)

def career_report(data):
    skills = [x.strip() for x in data.get("skills", [""])[0].split(",") if x.strip()]
    target = data.get("target", ["Data Analyst"])[0]
    days = data.get("days", ["30"])[0]
    if target not in CAREERS:
        target = "Data Analyst"

    cards = ""
    for career, required in CAREERS.items():
        matched = [s for s in required if s.lower() in [x.lower() for x in skills]]
        missing = [s for s in required if s not in matched]
        score = round(len(matched) / len(required) * 100)
        cards += '<div class="result-card"><h3>' + esc(career) + '</h3><div class="score">' + str(score) + '%</div><p>Matched: ' + esc(", ".join(matched) or "None") + '</p><p>Missing: ' + esc(", ".join(missing) or "None") + '</p></div>'

    required = CAREERS[target]
    matched = [s for s in required if s.lower() in [x.lower() for x in skills]]
    missing = [s for s in required if s not in matched]
    score = round(len(matched) / len(required) * 100)
    tasks = missing[:] or ["Build a practical project", "Practice interview questions"]
    tasks += ["Complete a portfolio project", "Update your resume"]
    task_html = "".join("<li>" + esc(task) + "</li>" for task in tasks)
    body = '<h1>Career Analysis Report</h1>' + section("Career Recommendations", '<div class="grid">' + cards + '</div>') + section("Career Readiness", '<div class="big-score">' + str(score) + '%</div><p>Target: ' + esc(target) + '</p><p>Matched skills: ' + esc(", ".join(matched) or "None") + '</p><p>Missing skills: ' + esc(", ".join(missing) or "None") + '</p><h3>' + esc(days) + '-Day Learning Roadmap</h3><ol>' + task_html + '</ol>') + '<p><a href="/">← Back to dashboard</a></p>'
    return page_template(body, "Career Analysis Report")

def quiz_page(skill):
    category = next((cat for cat, skills in CATEGORIES.items() if skill in skills), None)
    if not category:
        return page_template(section("Skill not found", '<p>Please choose a skill from the dashboard.</p><a href="/">Back</a>'))
    body = '<h1>' + esc(skill) + ' Skill Assessment</h1>' + section("Instructions", """
<p>Choose a difficulty level and answer all five questions.</p>
<p class="small">This prototype uses domain-foundation questions for the selected skill category.</p>
<label>Difficulty level</label>
<select id="difficulty"><option>Beginner</option><option>Intermediate</option><option>Advanced</option></select>
<form method="post" action="/quiz-result" id="quizForm">
<input type="hidden" name="skill" value="""" + esc(skill) + """">
<input type="hidden" name="difficulty" id="difficultyHidden" value="Beginner">
""")
    questions = QUIZZES[category]
    for i, q in enumerate(questions):
        body += '<div class="question"><h3>Q' + str(i+1) + '. ' + esc(q[0]) + '</h3>'
        for j, option in enumerate(q[1]):
            body += '<label><input required type="radio" name="q' + str(i) + '" value="' + str(j) + '"> ' + esc(option) + '</label>'
        body += '</div>'
    body += '<button type="submit">Submit Assessment →</button></form><script>document.getElementById("difficulty").addEventListener("change",function(){document.getElementById("difficultyHidden").value=this.value;});</script>'
    body += '<p><a href="/">← Back to dashboard</a></p>'
    return page_template(body, skill + " Assessment")

def quiz_result(data):
    skill = data.get("skill", [""])[0]
    category = next((cat for cat, skills in CATEGORIES.items() if skill in skills), None)
    if not category:
        return page_template(section("Error", "<p>Unknown skill.</p><a href='/'>Back</a>"))
    questions = QUIZZES[category]
    correct = 0
    review = ""
    for i, q in enumerate(questions):
        try:
            selected = int(data.get("q" + str(i), ["-1"])[0])
        except ValueError:
            selected = -1
        is_correct = selected == q[2]
        if is_correct:
            correct += 1
        review += '<div class="question"><b>Q' + str(i+1) + ': ' + ("✓ Correct" if is_correct else "✗ Incorrect") + '</b><p>' + esc(q[3]) + '</p></div>'
    percentage = round(correct / len(questions) * 100)
    if percentage >= 80:
        level, advice = "Strong Foundation", "Great work. Practice advanced topics and build a project."
    elif percentage >= 60:
        level, advice = "Developing Skills", "Good progress. Review the explanations and practice."
    elif percentage >= 40:
        level, advice = "Beginner Level", "Revise the fundamentals and try practical exercises."
    else:
        level, advice = "Needs More Practice", "Start with introductory lessons and build gradually."
    difficulty = data.get("difficulty", ["Beginner"])[0]
    body = '<h1>Assessment Report</h1>' + section(skill + " | " + difficulty, '<div class="big-score">' + str(percentage) + '%</div><h3>' + level + '</h3><p>' + str(correct) + ' out of 5 correct</p><p>' + advice + '</p>') + section("Answer Review", review) + '<p><a href="/">← Back to dashboard</a></p>'
    return page_template(body, "Assessment Results")

def simulation(data):
    target = data.get("target", ["Data Analyst"])[0]
    if target not in CAREERS:
        target = "Data Analyst"
    skills = [x.strip() for x in data.get("skills", [""])[0].split(",") if x.strip()]
    new_skill = data.get("new_skill", [""])[0]
    required = CAREERS[target]
    before = round(sum(1 for s in required if s.lower() in [x.lower() for x in skills]) / len(required) * 100)
    future = skills + ([new_skill] if new_skill and new_skill.lower() not in [x.lower() for x in skills] else [])
    after = round(sum(1 for s in required if s.lower() in [x.lower() for x in future]) / len(required) * 100)
    remaining = [s for s in required if s.lower() not in [x.lower() for x in future]]
    body = '<h1>✦ Career Twin Simulation</h1>' + section("Your simulated future", '<div class="grid"><div class="result-card"><h3>Current readiness</h3><div class="score">' + str(before) + '%</div></div><div class="result-card"><h3>Simulated readiness</h3><div class="score">' + str(after) + '%</div></div></div><h3>Change: +' + str(after-before) + '%</h3><p>Target career: ' + esc(target) + '</p><p>Simulated skill: ' + esc(new_skill) + '</p><p>Remaining skill gaps: ' + esc(", ".join(remaining) or "None") + '</p><p class="small">This rule-based simulation assumes the selected skill has been learned. It does not test mastery or guarantee employment.</p>') + '<p><a href="/">← Back to dashboard</a></p>'
    return page_template(body, "Career Twin")

def resume_report(data):
    resume = data.get("resume", [""])[0]
    found = [skill for skill in ALL_SKILLS if skill.lower() in resume.lower()]
    body = '<h1>Resume Keyword Analysis</h1>' + section("Recognized skills (" + str(len(found)) + ")", '<p>' + esc(", ".join(found) or "No recognized skills found") + '</p><p class="small">This is a basic keyword scan, not a full ATS score.</p>') + '<p><a href="/">← Back to dashboard</a></p>'
    return page_template(body, "Resume Analysis")

class CareerHandler(BaseHTTPRequestHandler):
    def send_html(self, html):
        payload = html.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def read_form(self):
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length).decode("utf-8")
        return parse_qs(raw)

    def do_GET(self):
        if self.path == "/" or self.path.startswith("/?"):
            self.send_html(dashboard())
        elif self.path.startswith("/quiz?"):
            from urllib.parse import urlparse, parse_qs
            params = parse_qs(urlparse(self.path).query)
            skill = params.get("skill", [""])[0]
            self.send_html(quiz_page(skill))
        else:
            self.send_html(dashboard())

    def do_POST(self):
        data = self.read_form()
        if self.path == "/report":
            self.send_html(career_report(data))
        elif self.path == "/quiz-result":
            self.send_html(quiz_result(data))
        elif self.path == "/simulate":
            self.send_html(simulation(data))
        elif self.path == "/resume":
            self.send_html(resume_report(data))
        else:
            self.send_html(dashboard())

    def log_message(self, format, *args):
        print("%s - %s" % (self.address_string(), format % args))

PORT = int(os.environ.get("PORT", "8000"))

if __name__ == "__main__":
    server = HTTPServer(("0.0.0.0", PORT), CareerHandler)
    print("=" * 48)
    print("             CAREERPATH AI 3.0")
    print("=" * 48)
    print("Server listening on port " + str(PORT))
    print("Press CTRL + C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nCareerPath AI stopped.")
        server.server_close()
