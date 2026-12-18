from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.db import transaction
from rest_framework import serializers
from .models import Profile ,Student , Course , Enrollment ,Exam , Grade

User = get_user_model()

class CourseSerializer(serializers.ModelSerializer):
    teacher_name = serializers.SerializerMethodField()
    class Meta:
        model = Course
        fields = ["id" , "course_name" , "teacher", "teacher_name"]
    def get_teacher_name(self, obj):
        if obj.teacher is None:
            return None
        user=obj.teacher.user
        return user.get_full_name() or user.username

class StudentSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='profile.user.username', read_only=True)
    full_name =serializers.SerializerMethodField()
    class Meta:
            model = Student
            fields = ["id" , "profile" , "student_number" ,"birth_date","username","full_name"]

    def get_full_name(self, obj):
        user=obj.profile.user
        return user.get_full_name() or user.username


class ProfileSerializer(serializers.ModelSerializer):
        class Meta:
            model = Profile
            fields =["id" , "user" ,"role"]

class EnrollmentSerializer(serializers.ModelSerializer):
    student_name = serializers.SerializerMethodField()
    course_name = serializers.CharField(source="course.course_name",read_only=True)
    class Meta:
            model = Enrollment
            fields =["id" , "student" , "course" , "enrollment_at" ,"course_name" , "student_name"]
    def get_student_name(self, obj):
        user = obj.student.profile.user
        return user.get_full_name() or user.username

class ExamSerializer(serializers.ModelSerializer):
    course_name = serializers.CharField(source="course.course_name",read_only=True)
    class Meta:
            model = Exam
            fields =["id" , "course" , "title" ,"date","course_name"]

class GradeSerializer(serializers.ModelSerializer):
    student_name = serializers.SerializerMethodField()
    exam_title = serializers.CharField(source='exam.title', read_only=True)
    course_name = serializers.CharField(source='exam.course.course_name', read_only=True)

    class Meta:
            model = Grade
            fields = ["id" , "exam" , "student" , "score","exam_title","course_name","student_name"]

    def get_student_name(self, obj):
        user = obj.student.profile.user
        return user.get_full_name() or user.username



class RegisterSerializer(serializers.Serializer):

    username = serializers.CharField(max_length = 100)
    password = serializers.CharField(write_only = True , min_length = 8)
    first_name = serializers.CharField(max_length = 100 , required = False , allow_blank = True)
    last_name = serializers.CharField(max_length = 100 , required = False , allow_blank = True)
    student_number = serializers.CharField(max_length = 10 )
    date_birth = serializers.DateField(required=False)

    def validate_username(self, value):
        if User.objects.filter(username= value).exists():
            raise serializers.ValidationError("Username already exists")
        return value
    def validate_student_number(self, value):
        if Student.objects.filter(student_number = value).exists():
            raise serializers.ValidationError("Student number already exists")
        return value

    def validate_password(self, value):
        validate_password(value)
        return value

    @transaction.atomic
    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            password=validated_data['password'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', ''),
        )
        profile = Profile.objects.create(user=user, role=Profile.Role.student)

        return Student.objects.create(
            profile=profile,
            student_number=validated_data['student_number'],
            birth_date=validated_data.get('birth_date'),
        )


class CreateStaffSerializer(serializers.Serializer):
    username = serializers.CharField(max_length = 150)
    password = serializers.CharField(min_length=8,write_only=True)
    first_name = serializers.CharField(max_length = 150, required = False , allow_blank = True)
    last_name = serializers.CharField(max_length = 150, required = False , allow_blank = True)
    role = serializers.ChoiceField(choices =['teacher' , 'principal'])

    def validate_username(self, value):
            if User.objects.filter(username= value).exists():
                raise serializers.ValidationError("Username already exists")
            return value

    def validate_password(self , value):
        validate_password(value)
        return value

    @transaction.atomic
    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            password=validated_data['password'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', ''),
        )
        return Profile.objects.create(user=user, role=validated_data['role'])




