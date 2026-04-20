import json, random
from django.core.management.base import BaseCommand
from django.contrib.auth.hashers import make_password
from learning.models import User, Course, Enrollment, Quiz, Certificate, Attendance
from django.utils import timezone

COURSES = [
    ('Python Programming', 'Master Python from basics to OOP, file I/O, and web scraping.', 'Technology', 'Beginner', '🐍', '6 weeks'),
    ('Machine Learning Basics', 'Supervised, unsupervised learning, neural networks with scikit-learn.', 'AI/ML', 'Intermediate', '🤖', '8 weeks'),
    ('Web Development with Django', 'Build production-grade web apps using Python and Django.', 'Technology', 'Intermediate', '🌐', '10 weeks'),
    ('Data Science & Visualization', 'Pandas, NumPy, Matplotlib, and Seaborn for data analysis.', 'AI/ML', 'Intermediate', '📊', '8 weeks'),
    ('Linear Algebra for ML', 'Vectors, matrices, eigenvalues, and their ML applications.', 'Mathematics', 'Advanced', '📐', '5 weeks'),
    ('Introduction to AI', 'History, philosophy, and foundations of Artificial Intelligence.', 'AI/ML', 'Beginner', '🧠', '4 weeks'),
    ('Database Design with SQL', 'Relational databases, normalization, and advanced SQL queries.', 'Technology', 'Beginner', '🗄️', '5 weeks'),
    ('English Communication', 'Business writing, presentations, and professional communication.', 'Language', 'Beginner', '💬', '6 weeks'),
    ('Statistics & Probability', 'Descriptive stats, hypothesis testing, and Bayesian thinking.', 'Science', 'Intermediate', '📉', '7 weeks'),
    ('Computer Networks', 'OSI model, TCP/IP, DNS, HTTP, and network security basics.', 'Technology', 'Advanced', '🌍', '6 weeks'),
]

QUIZZES = {
    'Python Programming': [
        {'question': 'Which keyword defines a function in Python?', 'options': ['func', 'def', 'function', 'define'], 'answer': 'def'},
        {'question': 'What is the output of type(3.14)?', 'options': ['int', 'float', 'double', 'number'], 'answer': 'float'},
        {'question': 'Which of these is a mutable data type?', 'options': ['tuple', 'string', 'list', 'int'], 'answer': 'list'},
        {'question': 'How do you start a comment in Python?', 'options': ['//', '/*', '#', '--'], 'answer': '#'},
        {'question': 'Which built-in function returns the length of a list?', 'options': ['size()', 'count()', 'len()', 'length()'], 'answer': 'len()'},
    ],
    'Machine Learning Basics': [
        {'question': 'Which algorithm is used for classification tasks?', 'options': ['K-Means', 'Linear Regression', 'Decision Tree', 'PCA'], 'answer': 'Decision Tree'},
        {'question': 'What does overfitting mean?', 'options': ['Model fits training data too well', 'Model is too simple', 'Model has low accuracy', 'Model underfits'], 'answer': 'Model fits training data too well'},
        {'question': 'Which metric is used for regression evaluation?', 'options': ['Accuracy', 'F1-Score', 'RMSE', 'Precision'], 'answer': 'RMSE'},
        {'question': 'What is the purpose of a validation set?', 'options': ['Train the model', 'Test final performance', 'Tune hyperparameters', 'Preprocess data'], 'answer': 'Tune hyperparameters'},
        {'question': 'Which technique reduces overfitting?', 'options': ['Adding more features', 'Regularization', 'Increasing model size', 'Removing validation set'], 'answer': 'Regularization'},
    ],
    'Introduction to AI': [
        {'question': 'Who is considered the father of Artificial Intelligence?', 'options': ['Alan Turing', 'John McCarthy', 'Geoffrey Hinton', 'Yann LeCun'], 'answer': 'John McCarthy'},
        {'question': 'What does NLP stand for?', 'options': ['Neural Learning Protocol', 'Natural Language Processing', 'Numerical Learning Program', 'None'], 'answer': 'Natural Language Processing'},
        {'question': 'Which of these is an example of narrow AI?', 'options': ['General intelligence', 'Chess engine', 'Human brain', 'AGI'], 'answer': 'Chess engine'},
        {'question': 'The Turing Test measures?', 'options': ['Speed of computation', 'Machine intelligence', 'Memory capacity', 'Network speed'], 'answer': 'Machine intelligence'},
        {'question': 'What is a neural network inspired by?', 'options': ['Computer circuits', 'Human brain neurons', 'Database tables', 'Internet topology'], 'answer': 'Human brain neurons'},
    ],
    'Data Science & Visualization': [
        {'question': 'Which Python library is used for data manipulation?', 'options': ['NumPy', 'Pandas', 'Matplotlib', 'Seaborn'], 'answer': 'Pandas'},
        {'question': 'What does df.head() do in Pandas?', 'options': ['Shows last rows', 'Shows first 5 rows', 'Shows all rows', 'Counts rows'], 'answer': 'Shows first 5 rows'},
        {'question': 'Which chart type is best for showing distribution?', 'options': ['Line chart', 'Pie chart', 'Histogram', 'Scatter plot'], 'answer': 'Histogram'},
        {'question': 'What is a DataFrame?', 'options': ['1D array', '2D labeled data structure', '3D tensor', 'SQL table'], 'answer': '2D labeled data structure'},
        {'question': 'Which function removes missing values in Pandas?', 'options': ['df.fill()', 'df.clean()', 'df.dropna()', 'df.remove()'], 'answer': 'df.dropna()'},
    ],
    'Web Development with Django': [
        {'question': 'What does MTV stand for in Django?', 'options': ['Model Template View', 'Module Type Variable', 'Model Type View', 'Meta Tag Variable'], 'answer': 'Model Template View'},
        {'question': 'Which command starts the Django development server?', 'options': ['python run.py', 'django start', 'python manage.py runserver', 'flask run'], 'answer': 'python manage.py runserver'},
        {'question': 'What file defines URL patterns in Django?', 'options': ['views.py', 'models.py', 'urls.py', 'settings.py'], 'answer': 'urls.py'},
        {'question': 'Which ORM method fetches all records?', 'options': ['Model.get()', 'Model.filter()', 'Model.objects.all()', 'Model.select()'], 'answer': 'Model.objects.all()'},
        {'question': 'What is {% csrf_token %} used for?', 'options': ['Styling forms', 'CSRF protection', 'Template inheritance', 'URL routing'], 'answer': 'CSRF protection'},
    ],
}

class Command(BaseCommand):
    help = 'Seed the database with sample data'

    def handle(self, *args, **kwargs):
        self.stdout.write('🌱 Seeding database...')

        # Users
        colors = ['#4F46E5','#7C3AED','#DB2777','#059669','#D97706','#0891B2','#DC2626']
        admin, _ = User.objects.get_or_create(username='admin', defaults={
            'email': 'admin@smartlearn.ai', 'password': make_password('admin123'),
            'role': 'admin', 'first_name': 'Admin', 'last_name': 'User',
            'is_staff': True, 'is_superuser': True, 'avatar_color': '#DC2626'
        })
        teacher, _ = User.objects.get_or_create(username='teacher', defaults={
            'email': 'teacher@smartlearn.ai', 'password': make_password('teacher123'),
            'role': 'teacher', 'first_name': 'Dr. Priya', 'last_name': 'Mehta',
            'avatar_color': '#0891B2'
        })
        student, _ = User.objects.get_or_create(username='student', defaults={
            'email': 'student@smartlearn.ai', 'password': make_password('student123'),
            'role': 'student', 'first_name': 'Aarav', 'last_name': 'Sharma',
            'avatar_color': '#4F46E5'
        })

        # Extra students
        for i in range(1, 6):
            User.objects.get_or_create(username=f'student{i}', defaults={
                'email': f'student{i}@smartlearn.ai', 'password': make_password('pass123'),
                'role': 'student', 'first_name': f'Student{i}', 'last_name': 'Demo',
                'avatar_color': random.choice(colors)
            })

        # Courses
        created_courses = []
        for title, desc, cat, diff, emoji, dur in COURSES:
            c, _ = Course.objects.get_or_create(title=title, defaults={
                'description': desc, 'category': cat, 'difficulty': diff,
                'emoji': emoji, 'instructor': teacher, 'duration': dur
            })
            created_courses.append(c)

        # Enroll student in some courses
        for c in created_courses[:5]:
            e, _ = Enrollment.objects.get_or_create(student=student, course=c)
            e.progress = random.choice([20, 40, 60, 80, 100])
            e.save()

        # Enroll extra students
        all_students = list(User.objects.filter(role='student'))
        for s in all_students:
            for c in random.sample(created_courses, k=random.randint(2, 5)):
                Enrollment.objects.get_or_create(student=s, course=c)

        # Quizzes
        for title, questions in QUIZZES.items():
            course = Course.objects.filter(title=title).first()
            if course:
                Quiz.objects.get_or_create(course=course, title=f'{title} — Final Quiz', defaults={
                    'questions_json': json.dumps(questions)
                })

        # Attendance for main student
        for i in range(15):
            date = (timezone.now() - timezone.timedelta(days=i)).date()
            Attendance.objects.get_or_create(user=student, date=date)

        self.stdout.write(self.style.SUCCESS('✅ Database seeded successfully!'))
        self.stdout.write('   👤 admin / admin123')
        self.stdout.write('   👨‍🏫 teacher / teacher123')
        self.stdout.write('   🎓 student / student123')
