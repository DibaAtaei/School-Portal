from .views import (
 ProfileViewSet, StudentViewSet, CourseViewSet,
    EnrollmentViewSet, ExamViewSet, GradeViewSet,
)
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register('profiles', ProfileViewSet)
router.register('students', StudentViewSet)
router.register('courses', CourseViewSet)
router.register('enrollments', EnrollmentViewSet)
router.register('exams', ExamViewSet)
router.register('grades',GradeViewSet)
urlpatterns = router.urls