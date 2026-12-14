from django.contrib import admin
from .models import Profile ,Student , Course , Enrollment ,Exam , Grade

admin.site.register(Profile)
admin.site.register(Student)
admin.site.register(Course)
admin.site.register(Enrollment)
admin.site.register(Exam)
admin.site.register(Grade)