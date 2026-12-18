from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from .models import Profile, Student, Course, Enrollment, Exam, Grade

User = get_user_model()
PASSWORD = 'Test12345!x'


def items(response):
    """List response as a plain list (works with or without pagination)."""
    data = response.data
    if isinstance(data, dict) and 'results' in data:
        return data['results']
    return data


class BaseTest(APITestCase):
    def make_user(self, username, role):
        user = User.objects.create_user(username=username, password=PASSWORD)
        Profile.objects.create(user=user, role=role)
        return user

    def login(self, user):
        self.client.force_authenticate(user)

    def setUp(self):
        self.principal = self.make_user('principal', 'principal')
        self.teacher_a = self.make_user('teacher_a', 'teacher')
        self.teacher_b = self.make_user('teacher_b', 'teacher')
        self.stu_user = self.make_user('stu', 'student')
        self.stu_b_user = self.make_user('stu_b', 'student')

        self.stu = Student.objects.create(
            profile=self.stu_user.profile, student_number='1000001')
        self.stu_b = Student.objects.create(
            profile=self.stu_b_user.profile, student_number='1000002')

        self.course_a = Course.objects.create(
            course_name='math', teacher=self.teacher_a.profile)
        self.course_b = Course.objects.create(
            course_name='science', teacher=self.teacher_b.profile)

        Enrollment.objects.create(student=self.stu, course=self.course_a)
        Enrollment.objects.create(student=self.stu_b, course=self.course_b)

        self.exam_a = Exam.objects.create(
            course=self.course_a, title='Midterm A', date='2026-12-25')
        self.exam_b = Exam.objects.create(
            course=self.course_b, title='Midterm B', date='2026-12-26')

        self.grade_stu = Grade.objects.create(
            exam=self.exam_a, student=self.stu, score=18)
        self.grade_stu_b = Grade.objects.create(
            exam=self.exam_b, student=self.stu_b, score=15)


class AuthTests(BaseTest):
    def test_no_token_is_401(self):
        response = self.client.get('/api/courses/')
        self.assertEqual(response.status_code, 401)

    def test_login_returns_access_token(self):
        response = self.client.post(
            '/api/token/',
            {'username': 'stu', 'password': PASSWORD}, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertIn('access', response.data)

    def test_me_student(self):
        self.login(self.stu_user)
        response = self.client.get('/api/me/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['role'], 'student')
        self.assertEqual(response.data['student_id'], self.stu.pk)

    def test_me_without_token_is_401(self):
        response = self.client.get('/api/me/')
        self.assertEqual(response.status_code, 401)

    def test_register_creates_student(self):
        response = self.client.post('/api/register/', {
            'username': 'newstu',
            'password': PASSWORD,
            'student_number': '2000001',
        }, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['role'], 'student')

    def test_register_duplicate_username_is_400(self):
        response = self.client.post('/api/register/', {
            'username': 'stu',
            'password': PASSWORD,
            'student_number': '2000002',
        }, format='json')
        self.assertEqual(response.status_code, 400)

    def test_register_ignores_role_field(self):
        response = self.client.post('/api/register/', {
            'username': 'sneaky',
            'password': PASSWORD,
            'student_number': '2000003',
            'role': 'principal',
        }, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['role'], 'student')
        profile = Profile.objects.get(user__username='sneaky')
        self.assertEqual(profile.role, 'student')


class CourseTests(BaseTest):
    def test_student_can_read(self):
        self.login(self.stu_user)
        self.assertEqual(self.client.get('/api/courses/').status_code, 200)

    def test_courses_include_teacher_name(self):
        self.login(self.stu_user)
        response = self.client.get('/api/courses/')
        self.assertIn('teacher_name', items(response)[0])

    def test_student_cannot_create(self):
        self.login(self.stu_user)
        response = self.client.post('/api/courses/', {
            'course_name': 'x', 'teacher': self.teacher_a.profile.pk,
        }, format='json')
        self.assertEqual(response.status_code, 403)

    def test_teacher_can_create(self):
        self.login(self.teacher_a)
        response = self.client.post('/api/courses/', {
            'course_name': 'physics', 'teacher': self.teacher_a.profile.pk,
        }, format='json')
        self.assertEqual(response.status_code, 201)

    def test_teacher_can_edit_own_course(self):
        self.login(self.teacher_a)
        response = self.client.patch(
            f'/api/courses/{self.course_a.pk}/',
            {'course_name': 'math 2'}, format='json')
        self.assertEqual(response.status_code, 200)

    def test_teacher_cannot_edit_other_teachers_course(self):
        self.login(self.teacher_a)
        response = self.client.patch(
            f'/api/courses/{self.course_b.pk}/',
            {'course_name': 'hacked'}, format='json')
        self.assertEqual(response.status_code, 403)

    def test_teacher_cannot_delete_other_teachers_course(self):
        self.login(self.teacher_a)
        response = self.client.delete(f'/api/courses/{self.course_b.pk}/')
        self.assertEqual(response.status_code, 403)

    def test_principal_can_edit_any_course(self):
        self.login(self.principal)
        response = self.client.patch(
            f'/api/courses/{self.course_b.pk}/',
            {'course_name': 'science 2'}, format='json')
        self.assertEqual(response.status_code, 200)


class EnrollmentTests(BaseTest):
    def test_student_can_enroll(self):
        self.login(self.stu_user)
        response = self.client.post(
            '/api/enrollments/', {'course': self.course_b.pk}, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['student'], self.stu.pk)

    def test_duplicate_enrollment_is_400(self):
        self.login(self.stu_user)
        response = self.client.post(
            '/api/enrollments/', {'course': self.course_a.pk}, format='json')
        self.assertEqual(response.status_code, 400)

    def test_student_cannot_enroll_someone_else(self):
        self.login(self.stu_user)
        response = self.client.post('/api/enrollments/', {
            'course': self.course_b.pk,
            'student': self.stu_b.pk,
        }, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['student'], self.stu.pk)

    def test_student_sees_only_own_enrollments(self):
        self.login(self.stu_user)
        data = items(self.client.get('/api/enrollments/'))
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]['student'], self.stu.pk)

    def test_student_cannot_open_other_enrollment(self):
        other = Enrollment.objects.get(student=self.stu_b)
        self.login(self.stu_user)
        response = self.client.get(f'/api/enrollments/{other.pk}/')
        self.assertEqual(response.status_code, 404)

    def test_student_cannot_delete(self):
        own = Enrollment.objects.get(student=self.stu)
        self.login(self.stu_user)
        response = self.client.delete(f'/api/enrollments/{own.pk}/')
        self.assertEqual(response.status_code, 403)

    def test_teacher_sees_all(self):
        self.login(self.teacher_a)
        data = items(self.client.get('/api/enrollments/'))
        self.assertEqual(len(data), 2)

    def test_teacher_can_delete(self):
        own = Enrollment.objects.get(student=self.stu)
        self.login(self.teacher_a)
        response = self.client.delete(f'/api/enrollments/{own.pk}/')
        self.assertEqual(response.status_code, 204)


class ExamTests(BaseTest):
    def test_teacher_can_create_exam(self):
        self.login(self.teacher_a)
        response = self.client.post('/api/exams/', {
            'course': self.course_a.pk,
            'title': 'Final',
            'date': '2027-01-10',
        }, format='json')
        self.assertEqual(response.status_code, 201)

    def test_student_cannot_create_exam(self):
        self.login(self.stu_user)
        response = self.client.post('/api/exams/', {
            'course': self.course_a.pk,
            'title': 'Final',
            'date': '2027-01-10',
        }, format='json')
        self.assertEqual(response.status_code, 403)

    def test_teacher_can_edit_own_exam(self):
        self.login(self.teacher_a)
        response = self.client.patch(
            f'/api/exams/{self.exam_a.pk}/',
            {'title': 'Midterm A2'}, format='json')
        self.assertEqual(response.status_code, 200)

    def test_teacher_cannot_edit_other_teachers_exam(self):
        self.login(self.teacher_a)
        response = self.client.patch(
            f'/api/exams/{self.exam_b.pk}/',
            {'title': 'hacked'}, format='json')
        self.assertEqual(response.status_code, 403)

    def test_student_sees_only_enrolled_course_exams(self):
        self.login(self.stu_user)
        data = items(self.client.get('/api/exams/'))
        self.assertEqual([e['id'] for e in data], [self.exam_a.pk])

    def test_teacher_sees_all_exams(self):
        self.login(self.teacher_a)
        self.assertEqual(len(items(self.client.get('/api/exams/'))), 2)


class GradeTests(BaseTest):
    def test_teacher_can_create_grade(self):
        exam = Exam.objects.create(
            course=self.course_a, title='Quiz', date='2027-01-05')
        self.login(self.teacher_a)
        response = self.client.post('/api/grades/', {
            'exam': exam.pk, 'student': self.stu.pk, 'score': 18.5,
        }, format='json')
        self.assertEqual(response.status_code, 201)

    def test_score_above_20_is_400(self):
        exam = Exam.objects.create(
            course=self.course_a, title='Quiz', date='2027-01-05')
        self.login(self.teacher_a)
        response = self.client.post('/api/grades/', {
            'exam': exam.pk, 'student': self.stu.pk, 'score': 25,
        }, format='json')
        self.assertEqual(response.status_code, 400)

    def test_duplicate_grade_is_400(self):
        self.login(self.teacher_a)
        response = self.client.post('/api/grades/', {
            'exam': self.exam_a.pk, 'student': self.stu.pk, 'score': 10,
        }, format='json')
        self.assertEqual(response.status_code, 400)

    def test_teacher_cannot_edit_grade_of_other_teachers_exam(self):
        self.login(self.teacher_a)
        response = self.client.patch(
            f'/api/grades/{self.grade_stu_b.pk}/',
            {'score': 20}, format='json')
        self.assertEqual(response.status_code, 403)

    def test_student_cannot_create_grade(self):
        exam = Exam.objects.create(
            course=self.course_a, title='Quiz', date='2027-01-05')
        self.login(self.stu_user)
        response = self.client.post('/api/grades/', {
            'exam': exam.pk, 'student': self.stu.pk, 'score': 20,
        }, format='json')
        self.assertEqual(response.status_code, 403)

    def test_student_sees_only_own_grades(self):
        self.login(self.stu_user)
        data = items(self.client.get('/api/grades/'))
        self.assertEqual([g['id'] for g in data], [self.grade_stu.pk])

    def test_teacher_sees_all_grades(self):
        self.login(self.teacher_a)
        self.assertEqual(len(items(self.client.get('/api/grades/'))), 2)


class ProfileAndStudentTests(BaseTest):
    def test_student_cannot_promote_self(self):
        self.login(self.stu_user)
        response = self.client.patch(
            f'/api/profiles/{self.stu_user.profile.pk}/',
            {'role': 'principal'}, format='json')
        self.assertEqual(response.status_code, 403)
        self.stu_user.profile.refresh_from_db()
        self.assertEqual(self.stu_user.profile.role, 'student')

    def test_student_sees_only_own_profile(self):
        self.login(self.stu_user)
        data = items(self.client.get('/api/profiles/'))
        self.assertEqual([p['id'] for p in data], [self.stu_user.profile.pk])

    def test_teacher_sees_only_own_profile(self):
        self.login(self.teacher_a)
        data = items(self.client.get('/api/profiles/'))
        self.assertEqual([p['id'] for p in data], [self.teacher_a.profile.pk])

    def test_principal_sees_all_profiles(self):
        self.login(self.principal)
        self.assertEqual(len(items(self.client.get('/api/profiles/'))), 5)

    def test_student_sees_only_own_student_record(self):
        self.login(self.stu_user)
        data = items(self.client.get('/api/students/'))
        self.assertEqual([s['id'] for s in data], [self.stu.pk])

    def test_teacher_sees_all_students(self):
        self.login(self.teacher_a)
        self.assertEqual(len(items(self.client.get('/api/students/'))), 2)

    def test_student_cannot_create_student(self):
        self.login(self.stu_user)
        response = self.client.post('/api/students/', {
            'profile': self.stu_user.profile.pk,
            'student_number': '3000001',
        }, format='json')
        self.assertEqual(response.status_code, 403)

    def test_principal_can_create_student(self):
        new_user = self.make_user('fresh', 'student')
        self.login(self.principal)
        response = self.client.post('/api/students/', {
            'profile': new_user.profile.pk,
            'student_number': '3000002',
            'birth_date': '2005-01-01',
        }, format='json')
        self.assertEqual(response.status_code, 201)

        class StaffTests(BaseTest):
            payload = {'username': 't3', 'password': PASSWORD, 'role': 'teacher'}

            def test_principal_can_create_teacher(self):
                self.login(self.principal)
                response = self.client.post('/api/staff/', self.payload, format='json')
                self.assertEqual(response.status_code, 201)
                self.assertEqual(response.data['role'], 'teacher')

            def test_student_role_is_rejected(self):
                self.login(self.principal)
                response = self.client.post(
                    '/api/staff/', {**self.payload, 'role': 'student'}, format='json')
                self.assertEqual(response.status_code, 400)

            def test_teacher_gets_403(self):
                self.login(self.teacher_a)
                response = self.client.post('/api/staff/', self.payload, format='json')
                self.assertEqual(response.status_code, 403)

            def test_student_gets_403(self):
                self.login(self.stu_user)
                response = self.client.post('/api/staff/', self.payload, format='json')
                self.assertEqual(response.status_code, 403)

            def test_no_token_gets_401(self):
                response = self.client.post('/api/staff/', self.payload, format='json')
                self.assertEqual(response.status_code, 401)