from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Course, Enrollment, Quiz, QuizResult, Feedback, Certificate, Attendance, Lecture, ENote

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ['username','email','role','date_joined']
    list_filter = ['role']
    fieldsets = UserAdmin.fieldsets + (('Role', {'fields': ('role','bio','avatar_color')}),)

admin.site.register(Course)
admin.site.register(Enrollment)
admin.site.register(Quiz)
admin.site.register(QuizResult)
admin.site.register(Feedback)
admin.site.register(Certificate)
admin.site.register(Attendance)
admin.site.register(Lecture)
admin.site.register(ENote)
