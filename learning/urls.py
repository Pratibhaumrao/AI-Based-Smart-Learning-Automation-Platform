from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),

    # Courses
    path('courses/', views.courses_list, name='courses'),
    path('courses/<int:course_id>/', views.course_detail, name='course_detail'),
    path('courses/<int:course_id>/enroll/', views.enroll_course, name='enroll'),

    # Quizzes
    path('quizzes/', views.quizzes_view, name='quizzes'),
    path('quizzes/<int:quiz_id>/take/', views.take_quiz, name='take_quiz'),

    # Feedback, Certs, Progress
    path('feedback/', views.feedback_view, name='feedback'),
    path('certificates/', views.certificates_view, name='certificates'),
    path('progress/', views.progress_view, name='progress'),

    # Admin panel
    path('admin-panel/users/', views.manage_users, name='manage_users'),
    path('admin-panel/courses/', views.manage_courses, name='manage_courses'),
    path('admin-panel/reports/', views.reports_view, name='reports'),

    # Course content management (teacher/admin)
    path('courses/<int:course_id>/manage/', views.manage_course_content, name='manage_course_content'),

    # Quiz CRUD
    path('courses/<int:course_id>/quiz/create/', views.create_quiz, name='create_quiz'),
    path('quiz/<int:quiz_id>/delete/', views.delete_quiz, name='delete_quiz'),

    # Lecture CRUD
    path('courses/<int:course_id>/lecture/add/', views.add_lecture, name='add_lecture'),
    path('lecture/<int:lecture_id>/delete/', views.delete_lecture, name='delete_lecture'),

    # E-Note CRUD
    path('courses/<int:course_id>/enote/add/', views.add_enote, name='add_enote'),
    path('enote/<int:enote_id>/delete/', views.delete_enote, name='delete_enote'),

    # AI endpoints
    path('api/ai/quiz/<int:course_id>/', views.ai_generate_quiz, name='ai_generate_quiz'),
    path('api/ai/description/<int:course_id>/', views.ai_generate_description, name='ai_generate_description'),
    path('api/ai/description/new/', views.ai_generate_description, {'course_id': 0}, name='ai_generate_description_new'),
    path('api/ai/enote/<int:course_id>/', views.ai_generate_enote, name='ai_genegirate_enote'),

    # Progress API
    path('api/progress/<int:enrollment_id>/', views.api_update_progress, name='update_progress'),
]
