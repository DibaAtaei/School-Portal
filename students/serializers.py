from rest_framework import serializers
from .models import Profile ,Student , Course , Enrollment ,Exam , Grade

class CourseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = ["id" , "course_name" , "teacher"]

class StudentSerializer(serializers.ModelSerializer):
        class Meta:
            model = Student
            fields = ["id" , "profile" , "student_number" ,"birth_date"]

class ProfileSerializer(serializers.ModelSerializer):
        class Meta:
            model = Profile
            fields =["id" , "user" ,"role"]

class EnrollmentSerializer(serializers.ModelSerializer):
        class Meta:
            model = Enrollment
            fields =["id" , "student" , "course" , "enrollment_at"]

class ExamSerializer(serializers.ModelSerializer):
        class Meta:
            model = Exam
            fields =["id" , "course" , "title" ,"date"]

class GradeSerializer(serializers.ModelSerializer):
        class Meta:
            model = Grade
            fields = ["id" , "exam" , "student" , "score"]



