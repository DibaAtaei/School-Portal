from django.conf import settings
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator



class Profile(models.Model):
    class Role(models.TextChoices):
        student= "student"
        teacher = "teacher"
        principal = "principal"

    user = (models.OneToOneField
            (settings.AUTH_USER_MODEL,
             on_delete=models.CASCADE ,
             related_name='profile')
            )

    role = (models.CharField
            (max_length=50,
             choices=Role.choices)
            )
    def __str__(self):
        return f"{self.user.username} , {self.role}"

class Student(models.Model):
    profile = (models.OneToOneField
               (Profile,
                on_delete=models.CASCADE,
                related_name='student')
               )
    student_number = models.CharField(max_length=10, unique=True)
    birth_date = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"{self.profile.user.get_full_name()} , {self.student_number}"

class Course(models.Model):
    course_name = models.CharField(max_length=100, unique=True)
    teacher = models.ForeignKey(Profile ,
                                related_name='course',
                                on_delete=models.PROTECT,
                                limit_choices_to={'role':'teacher'} ,
                                null=True , blank=True )
    students = models.ManyToManyField(Student, through='Enrollment', related_name='courses')
    def __str__(self) :
        return f"{self.course_name}"

class Enrollment(models.Model):
    student = models.ForeignKey(Student ,
                                on_delete=models.CASCADE , related_name='enrollment')
    course = models.ForeignKey(Course ,
                               on_delete=models.CASCADE , related_name='enrollment')
    enrollment_at = models.DateField(auto_now_add=True)
    def __str__(self):

        return f"{self.student.profile.user} , {self.course.course_name}"

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['student', 'course'], name='unique_enrollment')
        ]
class Exam(models.Model):
    course = models.ForeignKey(Course , on_delete=models.CASCADE , related_name='exams')
    title = models.CharField(max_length=100)
    date = models.DateField()
    def __str__(self):
        return f"{self.course.course_name} , {self.title}"

class Grade(models.Model):
  exam = models.ForeignKey(Exam , on_delete=models.CASCADE , related_name='grades')
  student = models.ForeignKey(Student , on_delete=models.CASCADE , related_name='grades')
  score=models.FloatField(validators=[MinValueValidator(0) , MaxValueValidator(20)])

  class Meta:
      constraints = [
          models.UniqueConstraint(fields=['exam', 'student'], name='unique_grade')
      ]

  def __str__(self):
      return f"{self.student} , {self.exam} , {self.score}"

