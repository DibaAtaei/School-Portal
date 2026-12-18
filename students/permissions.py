from rest_framework.permissions import BasePermission

class IsPrincipal(BasePermission):
    def has_permission(self,request,view):
        user = request.user
        return (user.is_authenticated
                and hasattr(user,'profile')
                and user.profile.role =='principal'
                )
class IsTeacher(BasePermission):
    def has_permission(self,request,view):
        user = request.user
        return(user.is_authenticated
               and hasattr(user,'profile')
               and user.profile.role =='teacher')

class IsStudent(BasePermission):
    def has_permission(self,request,view):
        user = request.user
        return(user.is_authenticated
               and hasattr(user,'profile')
               and user.profile.role=='student')

class IsCourseOwnerOrPrincipal(BasePermission):
    def has_object_permission(self, request, view, obj):
        user = request.user
        if not (user.is_authenticated and hasattr(user, 'profile')):
            return False
        profile = user.profile
        if profile.role == 'principal':
            return True
        if profile.role != 'teacher':
            return False

        if hasattr(obj, 'teacher'):        # Course
            course = obj
        elif hasattr(obj, 'exam'):         # Grade
            course = obj.exam.course
        elif hasattr(obj, 'course'):       # Exam
            course = obj.course
        else:
            return False
        return course.teacher_id == profile.pk
