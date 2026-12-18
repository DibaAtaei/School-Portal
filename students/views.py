from rest_framework.authentication import TokenAuthentication
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework import viewsets, status, serializers
from rest_framework.response import Response
from .permissions import IsPrincipal, IsTeacher, IsStudent ,IsCourseOwnerOrPrincipal
from .models import Profile, Student, Course, Enrollment, Exam, Grade
from .serializers import (
    ProfileSerializer, StudentSerializer, CourseSerializer,
    EnrollmentSerializer, ExamSerializer, GradeSerializer,RegisterSerializer , CreateStaffSerializer
)

class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer

    def get_permissions(self):
        if self.action in ['list' , 'retrieve']:
            permission_classes = [IsPrincipal | IsTeacher | IsStudent]
        else:
            permission_classes = [(IsPrincipal | IsTeacher), IsCourseOwnerOrPrincipal]
        return [permission() for permission in permission_classes]

class ProfileViewSet(viewsets.ModelViewSet):
    queryset = Profile.objects.all()
    serializer_class = ProfileSerializer


    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            permission_classes = [IsPrincipal | IsTeacher | IsStudent]
        else:
            permission_classes = [IsPrincipal]
        return [permission() for permission in permission_classes]

    def get_queryset(self):
        qs = Profile.objects.all()
        profile = self.request.user.profile
        if profile.role == 'principal':
            return qs
        return qs.filter(pk=profile.pk)


class StudentViewSet(viewsets.ModelViewSet):
    queryset = Student.objects.all()
    serializer_class = StudentSerializer


class StudentViewSet(viewsets.ModelViewSet):
    queryset = Student.objects.all()
    serializer_class = StudentSerializer

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            permission_classes = [IsPrincipal | IsTeacher | IsStudent]
        else:
            permission_classes = [IsPrincipal]
        return [permission() for permission in permission_classes]

    def get_queryset(self):
        qs = Student.objects.all()
        profile = self.request.user.profile
        if profile.role == 'student':
            return qs.filter(profile=profile)
        return qs

class EnrollmentViewSet(viewsets.ModelViewSet):
    queryset = Enrollment.objects.all()
    serializer_class = EnrollmentSerializer

    def get_permissions(self):
        if self.action in ['create','retrieve' , 'list']:
            permission_classes = [IsPrincipal | IsTeacher | IsStudent]
        else:
            permission_classes = [IsPrincipal | IsTeacher]
        return [permission() for permission in permission_classes]

    def get_queryset(self):
        qs = Enrollment.objects.all()
        profile =self.request.user.profile
        if profile.role == 'student':
            return qs.filter(student__profile = profile)
        return qs

    def create(self, request, *args, **kwargs):
        profile = request.user.profile
        if profile.role == 'student':
            if not hasattr(profile,'student'):
                return Response({'Details':"Student Profile does not exist"}
                                ,status=status.HTTP_400_BAD_REQUEST)

            data=request.data.copy()
            data['student'] = profile.student.pk
            serializer =self.get_serializer(data=data)
            serializer.is_valid(raise_exception=True)
            self.perform_create(serializer)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return super().create(request, *args, **kwargs)


class ExamViewSet(viewsets.ModelViewSet):
    queryset = Exam.objects.all()
    serializer_class = ExamSerializer

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            permission_classes = [IsPrincipal | IsTeacher | IsStudent]
        else:
            permission_classes = [(IsPrincipal | IsTeacher), IsCourseOwnerOrPrincipal]
        return [permission() for permission in permission_classes]


    def get_queryset(self):
        qs = Exam.objects.all()
        profile = self.request.user.profile
        if profile.role == 'student':
            return qs.filter(course__enrollment__student__profile=profile)
        return qs


class GradeViewSet(viewsets.ModelViewSet):
    queryset = Grade.objects.all()
    serializer_class = GradeSerializer

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            permission_classes = [IsPrincipal | IsTeacher | IsStudent]
        else:
            permission_classes = [(IsPrincipal | IsTeacher), IsCourseOwnerOrPrincipal]
        return [permission() for permission in permission_classes]

    def get_queryset(self):
        qs = Grade.objects.all()
        profile = self.request.user.profile
        if profile.role == 'student':
            return qs.filter(student__profile=profile)
        return qs

class RegisterView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        student = serializer.save()
        return Response(
            {
                'username': student.profile.user.username,
                'role': student.profile.role,
                'student_id': student.pk,
            },
            status=status.HTTP_201_CREATED,
        )

class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        profile = getattr(user, 'profile', None)
        return Response({
            'id': user.pk,
            'username': user.username,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'role': profile.role if profile else None,
            'profile_id': profile.pk if profile else None,
            'student_id': profile.student.pk if profile and hasattr(profile, 'student') else None,})

class CreateStaffView(APIView):
    permission_classes = [IsPrincipal]
    def post(self, request):
        serializer = CreateStaffSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        profile = serializer.save()
        return Response(
            {
                "username": profile.user.username,
                "role":request.user.profile.role,
                "profile_id": profile.pk,
            },
            status=status.HTTP_201_CREATED,

        )