from flask import Flask, render_template, request, redirect, url_for, session
import random
import os

app = Flask(__name__)
app.secret_key = "supersecretkey123"

# ===============================
# FILE UPLOAD CONFIGURATION
# ===============================

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# ===============================
# QUESTION BANK (Concept Tagged)
# ===============================

questions = [
    {
        "id": 1,
        "question": "What is a pointer in C?",
        "options": ["A variable storing address", "A loop", "A function", "An array"],
        "answer": "A variable storing address",
        "concept": "Pointers"
    },
    {
        "id": 2,
        "question": "Which is used for string length in C?",
        "options": ["strlen()", "length()", "size()", "count()"],
        "answer": "strlen()",
        "concept": "Strings"
    },
    {
        "id": 3,
        "question": "Which data structure uses LIFO?",
        "options": ["Queue", "Stack", "Array", "Tree"],
        "answer": "Stack",
        "concept": "Data Structures"
    },
    {
        "id": 4,
        "question": "Which function allocates dynamic memory?",
        "options": ["malloc()", "printf()", "scanf()", "sizeof()"],
        "answer": "malloc()",
        "concept": "Memory Management"
    },
    {
        "id": 5,
        "question": "Which symbol is used to access value at address?",
        "options": ["*", "&", "#", "@"],
        "answer": "*",
        "concept": "Pointers"
    }
]

# ===============================
# STUDY RESOURCE DATABASE (RAG)
# ===============================

study_resources = {
    "Pointers": {
        "notes": "Pointers store memory addresses and are essential for dynamic memory allocation.",
        "link": "https://www.geeksforgeeks.org/pointers-in-c-and-c-set-1-introduction-arithmetic-and-array/"
    },
    "Strings": {
        "notes": "Strings are character arrays terminated with a null character.",
        "link": "https://www.geeksforgeeks.org/strings-in-c/"
    },
    "Data Structures": {
        "notes": "Stack follows LIFO while Queue follows FIFO principle.",
        "link": "https://www.geeksforgeeks.org/data-structures/"
    },
    "Memory Management": {
        "notes": "Dynamic memory allocation uses malloc(), calloc(), realloc().",
        "link": "https://www.geeksforgeeks.org/dynamic-memory-allocation-in-c-using-malloc-calloc-free-and-realloc/"
    }
}

# ===============================
# ROUTES
# ===============================

# Home Page
@app.route('/')
def home():
    return render_template('index.html')


# -------------------------------
# Upload Curriculum
# -------------------------------

@app.route('/upload', methods=['GET', 'POST'])
def upload():
    message = None

    if request.method == 'POST':
        file = request.files.get('file')

        if file and file.filename != "":
            filepath = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
            file.save(filepath)
            message = "Curriculum uploaded successfully!"

    return render_template("upload.html", message=message)


# -------------------------------
# Collect Student Profile
# -------------------------------

@app.route('/start', methods=['POST'])
def start():
    session['student'] = {
        "name": request.form.get('name'),
        "department": request.form.get('department'),
        "level": request.form.get('level')
    }
    return redirect(url_for('evaluation'))


# -------------------------------
# Adaptive Evaluation
# -------------------------------

@app.route('/evaluation')
def evaluation():
    selected_questions = random.sample(questions, min(5, len(questions)))

    # Store selected questions in session
    session['current_questions'] = selected_questions

    return render_template('evaluation.html', questions=selected_questions)


# -------------------------------
# Submit & Knowledge Tracing
# -------------------------------

@app.route('/submit', methods=['POST'])
def submit():
    current_questions = session.get('current_questions', [])

    score = 0
    total = len(current_questions)
    concept_mastery = {}

    for q in current_questions:
        selected = request.form.get(str(q["id"]))

        if q["concept"] not in concept_mastery:
            concept_mastery[q["concept"]] = {"correct": 0, "total": 0}

        concept_mastery[q["concept"]]["total"] += 1

        if selected == q["answer"]:
            score += 1
            concept_mastery[q["concept"]]["correct"] += 1

    percentage = int((score / total) * 100) if total > 0 else 0

    weak_concepts = []
    recommended_materials = {}

    for concept, data in concept_mastery.items():
        mastery = data["correct"] / data["total"]

        if mastery < 0.6:
            weak_concepts.append(concept)
            recommended_materials[concept] = study_resources.get(concept)

    return render_template(
        "result.html",
        score=percentage,
        weak_concepts=weak_concepts,
        recommended_materials=recommended_materials
    )


# -------------------------------
# Run Application
# -------------------------------

if __name__ == '__main__':
    app.run(debug=True)