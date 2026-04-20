from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Avg, Count
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.http import require_POST
import json, random
from .models import User, Course, Enrollment, Quiz, QuizResult, Feedback, Certificate, Attendance, Lecture, ENote
from .forms import RegisterForm, LoginForm, FeedbackForm, CourseForm, LectureForm, ENoteForm

def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'learning/landing.html')

def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = RegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        colors = ['#4F46E5','#7C3AED','#DB2777','#059669','#D97706','#DC2626','#0891B2']
        user.avatar_color = random.choice(colors)
        user.save()
        Attendance.objects.get_or_create(user=user, date=timezone.now().date())
        login(request, user)
        messages.success(request, f'Welcome, {user.first_name or user.username}! Your account is ready.')
        return redirect('dashboard')
    return render(request, 'learning/register.html', {'form': form})

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = LoginForm(data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        login(request, user)
        Attendance.objects.get_or_create(user=user, date=timezone.now().date())
        messages.success(request, f'Welcome back, {user.first_name or user.username}!')
        return redirect('dashboard')
    return render(request, 'learning/login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def dashboard(request):
    user = request.user
    ctx = {'user': user}
    if user.role == 'student':
        enrollments = Enrollment.objects.filter(student=user).select_related('course')
        results = QuizResult.objects.filter(student=user).order_by('-taken_at')[:5]
        certs = Certificate.objects.filter(student=user).count()
        avg_score = results.aggregate(Avg('score'))['score__avg'] or 0
        attendance_days = Attendance.objects.filter(user=user).count()
        ctx.update({'enrollments': enrollments, 'results': results,
                    'certs': certs, 'avg_score': round(avg_score,1),
                    'attendance_days': attendance_days})
    elif user.role == 'teacher':
        courses = Course.objects.filter(instructor=user)
        feedbacks = Feedback.objects.filter(teacher=user).order_by('-created_at')[:5]
        avg_rating = feedbacks.aggregate(Avg('rating'))['rating__avg'] or 0
        ctx.update({'courses': courses, 'feedbacks': feedbacks, 'avg_rating': round(avg_rating,1)})
    elif user.role == 'admin':
        ctx.update({
            'total_users': User.objects.count(),
            'total_courses': Course.objects.count(),
            'total_enrollments': Enrollment.objects.count(),
            'total_certificates': Certificate.objects.count(),
            'recent_users': User.objects.order_by('-date_joined')[:8],
            'all_courses': Course.objects.all()[:6],
        })
    return render(request, 'learning/dashboard.html', ctx)

@login_required
def courses_list(request):
    category = request.GET.get('category','')
    difficulty = request.GET.get('difficulty','')
    qs = Course.objects.filter(is_active=True).annotate(student_count=Count('enrollments'))
    if category: qs = qs.filter(category=category)
    if difficulty: qs = qs.filter(difficulty=difficulty)
    enrolled_ids = []
    if request.user.role == 'student':
        enrolled_ids = list(Enrollment.objects.filter(student=request.user).values_list('course_id', flat=True))
    return render(request, 'learning/courses.html', {
        'courses': qs, 'enrolled_ids': enrolled_ids,
        'categories': Course.CATEGORY, 'difficulties': Course.DIFFICULTY,
        'selected_cat': category, 'selected_diff': difficulty
    })

@login_required
def course_detail(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    lectures = course.lectures.all()
    enotes = course.enotes.all()
    quizzes = course.quizzes.all()
    is_enrolled = False
    enrollment = None
    if request.user.role == 'student':
        enrollment = Enrollment.objects.filter(student=request.user, course=course).first()
        is_enrolled = enrollment is not None
    can_manage = request.user.role in ['admin','teacher'] and (
        request.user.role == 'admin' or course.instructor == request.user
    )
    return render(request, 'learning/course_detail.html', {
        'course': course, 'lectures': lectures, 'enotes': enotes,
        'quizzes': quizzes, 'is_enrolled': is_enrolled,
        'enrollment': enrollment, 'can_manage': can_manage,
    })

@login_required
def enroll_course(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    if request.user.role == 'student':
        Enrollment.objects.get_or_create(student=request.user, course=course)
        messages.success(request, f'Enrolled in "{course.title}" successfully!')
    return redirect('course_detail', course_id=course_id)

@login_required
def quizzes_view(request):
    if request.user.role == 'student':
        enrolled_course_ids = Enrollment.objects.filter(student=request.user).values_list('course_id', flat=True)
        quizzes = Quiz.objects.filter(course_id__in=enrolled_course_ids).select_related('course')
        taken_ids = QuizResult.objects.filter(student=request.user).values_list('quiz_id', flat=True)
    else:
        quizzes = Quiz.objects.all().select_related('course')
        taken_ids = []
    return render(request, 'learning/quizzes.html', {'quizzes': quizzes, 'taken_ids': list(taken_ids)})

@login_required
def take_quiz(request, quiz_id):
    quiz = get_object_or_404(Quiz, id=quiz_id)
    questions = json.loads(quiz.questions_json)
    if request.method == 'POST':
        score = 0
        for i, q in enumerate(questions):
            ans = request.POST.get(f'q{i}')
            if ans and ans == q.get('answer'):
                score += 1
        QuizResult.objects.create(student=request.user, quiz=quiz, score=score, total=len(questions))
        pct = (score / len(questions) * 100) if questions else 0
        if pct >= 70:
            Certificate.objects.get_or_create(student=request.user, course=quiz.course)
        messages.success(request, f'Quiz submitted! You scored {score}/{len(questions)} ({int(pct)}%)')
        return redirect('quizzes')
    return render(request, 'learning/take_quiz.html', {'quiz': quiz, 'questions': questions})

@login_required
def feedback_view(request):
    form = FeedbackForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        fb = form.save(commit=False)
        fb.student = request.user
        fb.save()
        messages.success(request, 'Feedback submitted. Thank you!')
        return redirect('feedback')
    teachers = User.objects.filter(role='teacher')
    my_feedbacks = Feedback.objects.filter(student=request.user).order_by('-created_at')
    return render(request, 'learning/feedback.html', {'form': form, 'teachers': teachers, 'my_feedbacks': my_feedbacks})

@login_required
def certificates_view(request):
    certs = Certificate.objects.filter(student=request.user).select_related('course')
    return render(request, 'learning/certificates.html', {'certs': certs})

@login_required
def progress_view(request):
    enrollments = Enrollment.objects.filter(student=request.user).select_related('course')
    results = QuizResult.objects.filter(student=request.user).select_related('quiz__course').order_by('-taken_at')
    attendance = Attendance.objects.filter(user=request.user).count()
    return render(request, 'learning/progress.html', {
        'enrollments': enrollments, 'results': results, 'attendance': attendance
    })

@login_required
def manage_users(request):
    if request.user.role != 'admin':
        return redirect('dashboard')
    users = User.objects.all().order_by('-date_joined')
    return render(request, 'learning/manage_users.html', {'users': users})

# ── MANAGE COURSES (with quiz/lecture/enote sub-tabs) ────────────────────────

@login_required
def manage_courses(request):
    if request.user.role not in ['admin','teacher']:
        return redirect('dashboard')
    form = CourseForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        course = form.save(commit=False)
        course.instructor = request.user
        course.save()
        messages.success(request, f'Course "{course.title}" created!')
        return redirect('manage_courses')
    if request.user.role == 'admin':
        courses = Course.objects.all().annotate(student_count=Count('enrollments'))
    else:
        courses = Course.objects.filter(instructor=request.user).annotate(student_count=Count('enrollments'))
    return render(request, 'learning/manage_courses.html', {'form': form, 'courses': courses})

@login_required
def manage_course_content(request, course_id):
    """Central hub to manage quizzes, lectures, e-notes for a specific course."""
    course = get_object_or_404(Course, id=course_id)
    if request.user.role not in ['admin','teacher']:
        return redirect('dashboard')
    if request.user.role == 'teacher' and course.instructor != request.user:
        messages.error(request, 'You can only manage your own courses.')
        return redirect('manage_courses')

    tab = request.GET.get('tab', 'quiz')
    lecture_form = LectureForm()
    enote_form = ENoteForm()

    return render(request, 'learning/manage_course_content.html', {
        'course': course,
        'tab': tab,
        'quizzes': course.quizzes.all(),
        'lectures': course.lectures.all(),
        'enotes': course.enotes.all(),
        'lecture_form': lecture_form,
        'enote_form': enote_form,
    })

# ── QUIZ CRUD ─────────────────────────────────────────────────────────────────

@login_required
def create_quiz(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    if request.user.role not in ['admin','teacher']:
        return redirect('dashboard')
    if request.method == 'POST':
        title = request.POST.get('title','').strip()
        questions_raw = request.POST.get('questions_json','[]')
        try:
            questions = json.loads(questions_raw)
        except Exception:
            questions = []
        if title and questions:
            Quiz.objects.create(course=course, title=title,
                                questions_json=json.dumps(questions),
                                created_by=request.user)
            messages.success(request, f'Quiz "{title}" created with {len(questions)} questions!')
        else:
            messages.error(request, 'Quiz title and at least one question are required.')
    return redirect(f'/courses/{course_id}/manage/?tab=quiz')

@login_required
def delete_quiz(request, quiz_id):
    quiz = get_object_or_404(Quiz, id=quiz_id)
    course_id = quiz.course_id
    if request.user.role in ['admin','teacher']:
        quiz.delete()
        messages.success(request, 'Quiz deleted.')
    return redirect(f'/courses/{course_id}/manage/?tab=quiz')

# ── LECTURE CRUD ──────────────────────────────────────────────────────────────

@login_required
def add_lecture(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    if request.user.role not in ['admin','teacher']:
        return redirect('dashboard')
    if request.method == 'POST':
        form = LectureForm(request.POST)
        if form.is_valid():
            lec = form.save(commit=False)
            lec.course = course
            lec.created_by = request.user
            lec.save()
            messages.success(request, f'Lecture "{lec.title}" added!')
        else:
            messages.error(request, 'Invalid lecture data. Please check the YouTube URL.')
    return redirect(f'/courses/{course_id}/manage/?tab=lecture')

@login_required
def delete_lecture(request, lecture_id):
    lec = get_object_or_404(Lecture, id=lecture_id)
    course_id = lec.course_id
    if request.user.role in ['admin','teacher']:
        lec.delete()
        messages.success(request, 'Lecture deleted.')
    return redirect(f'/courses/{course_id}/manage/?tab=lecture')

# ── ENOTE CRUD ────────────────────────────────────────────────────────────────

@login_required
def add_enote(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    if request.user.role not in ['admin','teacher']:
        return redirect('dashboard')
    if request.method == 'POST':
        form = ENoteForm(request.POST, request.FILES)
        if form.is_valid():
            note = form.save(commit=False)
            note.course = course
            note.created_by = request.user
            note.save()
            messages.success(request, f'E-Note "{note.title}" added!')
        else:
            messages.error(request, 'Please fill in all required fields.')
    return redirect(f'/courses/{course_id}/manage/?tab=enote')

@login_required
def delete_enote(request, enote_id):
    note = get_object_or_404(ENote, id=enote_id)
    course_id = note.course_id
    if request.user.role in ['admin','teacher']:
        note.delete()
        messages.success(request, 'E-Note deleted.')
    return redirect(f'/courses/{course_id}/manage/?tab=enote')

# ── AI ENDPOINTS ──────────────────────────────────────────────────────────────

@login_required
def ai_generate_quiz(request, course_id):
    """Proxy: call Anthropic API from server side to generate quiz questions."""
    if request.method != 'POST':
        return JsonResponse({'error': 'POST only'}, status=405)
    if request.user.role not in ['admin','teacher']:
        return JsonResponse({'error': 'Forbidden'}, status=403)

    course = get_object_or_404(Course, id=course_id)
    data = json.loads(request.body)
    topic = data.get('topic', course.title)
    num_q = min(int(data.get('num_questions', 5)), 10)

    import urllib.request, urllib.error
    payload = {
        "model": "claude-sonnet-4-20250514",
        "max_tokens": 2000,
        "messages": [{
            "role": "user",
            "content": f"""Generate {num_q} multiple-choice quiz questions about "{topic}" for a {course.difficulty} level course on {course.category}.

Return ONLY valid JSON array, no markdown, no explanation:
[
  {{
    "question": "Question text here?",
    "options": ["Option A", "Option B", "Option C", "Option D"],
    "answer": "Correct option text here"
  }}
]

Rules:
- Each question must have exactly 4 options
- The "answer" must exactly match one of the options
- Questions should be clear and educational
- Mix difficulty appropriately for {course.difficulty} level"""
        }]
    }

    req = urllib.request.Request(
        'https://api.anthropic.com/v1/messages',
        data=json.dumps(payload).encode(),
        headers={
            'Content-Type': 'application/json',
            'anthropic-version': '2023-06-01',
        }
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            result = json.loads(resp.read())
        text = result['content'][0]['text'].strip()
        # Strip markdown fences if present
        if text.startswith('```'):
            text = '\n'.join(text.split('\n')[1:])
        if text.endswith('```'):
            text = '\n'.join(text.split('\n')[:-1])
        questions = json.loads(text.strip())
        return JsonResponse({'questions': questions})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

@login_required
def ai_generate_description(request, course_id):
    """Generate a course description using AI. course_id=0 means new course."""
    if request.method != 'POST':
        return JsonResponse({'error': 'POST only'}, status=405)
    if request.user.role not in ['admin','teacher']:
        return JsonResponse({'error': 'Forbidden'}, status=403)

    data = json.loads(request.body)
    title = data.get('title', '')
    category = data.get('category', 'Technology')
    difficulty = data.get('difficulty', 'Beginner')

    import urllib.request
    payload = {
        "model": "claude-sonnet-4-20250514",
        "max_tokens": 500,
        "messages": [{
            "role": "user",
            "content": f"""Write an engaging course description for:
Title: {title}
Category: {category}
Difficulty: {difficulty}

Write 2-3 sentences that:
- Explain what students will learn
- Mention key skills/outcomes
- Sound professional and motivating

Return ONLY the description text, no quotes, no extra formatting."""
        }]
    }

    req = urllib.request.Request(
        'https://api.anthropic.com/v1/messages',
        data=json.dumps(payload).encode(),
        headers={'Content-Type': 'application/json', 'anthropic-version': '2023-06-01'}
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            result = json.loads(resp.read())
        description = result['content'][0]['text'].strip()
        return JsonResponse({'description': description})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

@login_required
def ai_generate_enote(request, course_id):
    """Generate e-note content using AI."""
    if request.method != 'POST':
        return JsonResponse({'error': 'POST only'}, status=405)
    if request.user.role not in ['admin','teacher']:
        return JsonResponse({'error': 'Forbidden'}, status=403)

    course = get_object_or_404(Course, id=course_id)
    data = json.loads(request.body)
    topic = data.get('topic', '')

    import urllib.request
    payload = {
        "model": "claude-sonnet-4-20250514",
        "max_tokens": 1500,
        "messages": [{
            "role": "user",
            "content": f"""Create comprehensive study notes on "{topic}" for a {course.difficulty} level {course.category} course.

Format the notes with:
- A brief introduction paragraph
- 3-5 key concept sections with headings (use ## for headings)
- Bullet points for sub-points
- A summary section at the end

Keep it educational, clear, and appropriate for {course.difficulty} learners.
Return only the note content, no extra commentary."""
        }]
    }

    req = urllib.request.Request(
        'https://api.anthropic.com/v1/messages',
        data=json.dumps(payload).encode(),
        headers={'Content-Type': 'application/json', 'anthropic-version': '2023-06-01'}
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            result = json.loads(resp.read())
        content = result['content'][0]['text'].strip()
        return JsonResponse({'content': content})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

@login_required
def reports_view(request):
    if request.user.role != 'admin':
        return redirect('dashboard')
    data = {
        'users_by_role': list(User.objects.values('role').annotate(count=Count('id'))),
        'top_courses': list(Course.objects.annotate(c=Count('enrollments')).order_by('-c').values('title','c')[:5]),
        'quiz_avg': QuizResult.objects.aggregate(Avg('score'))['score__avg'] or 0,
        'total_certs': Certificate.objects.count(),
    }
    return render(request, 'learning/reports.html', {'data': data})

@login_required
def api_update_progress(request, enrollment_id):
    if request.method == 'POST':
        e = get_object_or_404(Enrollment, id=enrollment_id, student=request.user)
        progress = min(100, e.progress + 10)
        e.progress = progress
        e.save()
        if progress == 100:
            Certificate.objects.get_or_create(student=request.user, course=e.course)
        return JsonResponse({'progress': progress})
    return JsonResponse({'error': 'invalid'}, status=400)
