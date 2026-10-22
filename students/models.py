
# import random
# from django.db import models
# from centers.models import Center
# from datetime import datetime
# from django.db import transaction
# from django.db.models import Max
# from decimal import Decimal

# from django.db import models, transaction
# from django.db.models.functions import Substr, Cast
# from django.db.models import IntegerField

# class Student(models.Model):
#     # RESULT_CHOICES = [('Pass', 'Pass'), ('Fail', 'Fail'), ('Supplie', 'Supplie')]
#     RESULT_CHOICES = [
#     ('Pass', 'Pass'),
#     ('Fail', 'Fail'),
#     ('Supply', 'Supply'),
#     ('Absent', 'Absent'),
# ]
#     DIVISION_CHOICES = [('First Division', 'First Division'), ('Second Division', 'Second Division'), ('Third Division', 'Third Division')]
#     GENDER_CHOICES = [('Male', 'Male'), ('Female', 'Female'), ('Other', 'Other')]

#     student_id = models.CharField(max_length=50, blank=True)
#     roll_no = models.CharField(max_length=50, blank=True)
#     enroll_no = models.CharField(max_length=50, blank=True, null=True)
#     student_name = models.CharField(max_length=200)
#     father_husband_name = models.CharField(max_length=200)
#     student_class = models.CharField(max_length=50)
#     session = models.CharField(max_length=50)
#     medium = models.CharField(max_length=50)
#     phone_no = models.CharField(max_length=50, null=True, blank=True)

#     paper1 = models.PositiveIntegerField(null=True, blank=True)
#     paper2 = models.PositiveIntegerField(null=True, blank=True)
#     paper3 = models.PositiveIntegerField(null=True, blank=True)
#     paper4 = models.PositiveIntegerField(null=True, blank=True)
    
#     paper1_absent = models.BooleanField(default=False)
#     paper2_absent = models.BooleanField(default=False)
#     paper3_absent = models.BooleanField(default=False)
#     paper4_absent = models.BooleanField(default=False)

#     total = models.PositiveIntegerField(default=0)
#     grand_total = models.PositiveIntegerField()
#     avg_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)
#     result = models.CharField(max_length=20, choices=RESULT_CHOICES, null=True, blank=True)
#     division = models.CharField(max_length=30, choices=DIVISION_CHOICES, null=True, blank=True)

#     city = models.CharField(max_length=100, null=True, blank=True)
#     # center = models.ForeignKey(Center, on_delete=models.SET_NULL, null=True, blank=True, related_name="students")
#     center = models.ForeignKey(
#     Center,
#     to_field='center_id',   
#     db_column='center_id', 
#     on_delete=models.SET_NULL,
#     null=True,
#     blank=True
# )
    
#     center_new = models.ForeignKey(
#     Center,
#     on_delete=models.SET_NULL,
#     null=True,
#     blank=True,
#     related_name="+"
# )

#     gender = models.CharField(max_length=20, choices=GENDER_CHOICES)
#     place = models.CharField(max_length=100, blank=True, null=True)


#     is_published = models.BooleanField(default=False)
#     is_admit_card_published = models.BooleanField(default=False)

#     created_at = models.DateTimeField(auto_now_add=True)
    
    
#     def save(self, *args, **kwargs):

#         START_NUMBER = 86500

#         with transaction.atomic():

#             # ================= AUTO STUDENT ID =================
#             if not self.student_id:

#                 students = Student.objects.select_for_update().filter(
#                     student_id__startswith="JIB"
#                 )

#                 last_number = START_NUMBER - 1

#                 for s in students:
#                     if s.student_id and len(s.student_id) > 3:
#                         num_part = s.student_id[3:]
#                         if num_part.isdigit():
#                             last_number = max(last_number, int(num_part))

#                 self.student_id = f"JIB{last_number + 1:05d}"


#             # ================= AUTO ROLL NO (GLOBAL UNIQUE SAFE) =================
            
#             if not self.roll_no:

#                 rolls = Student.objects.select_for_update().values_list("roll_no", flat=True)

#                 last_number = START_NUMBER - 1

#                 for r in rolls:
#                     if r and str(r).isdigit():
#                         num = int(r)

#                         # 🔥 Only allow 5-digit numbers starting from 86500
#                         if 86500 <= num <= 99999:
#                             last_number = max(last_number, num)

#                 self.roll_no = str(last_number + 1)
                
#             # ================= AUTO ENROLL NO =================
#             if not self.enroll_no:

#                 year_suffix = datetime.now().year % 100

#                 enrolls = Student.objects.select_for_update().filter(
#                     enroll_no__endswith=f"/{year_suffix}"
#                 ).values_list("enroll_no", flat=True)

#                 last_number = START_NUMBER - 1

#                 for e in enrolls:
#                     if e and "/" in e:
#                         number_part = e.split("/")[0]
#                         if number_part.isdigit():
#                             last_number = max(last_number, int(number_part))

#                 self.enroll_no = f"{last_number + 1:06d}/{year_suffix}"


#             # # ====================================================
#             # # ================= CLASS-WISE MARKS LOGIC ===========
#             # # ====================================================

#             # CLASS_PAPER_COUNT = {
#             #     "IBTIDAI SAAL DOAM": 1,
#             #     "IBTIDAI SAAL AWWAL": 1,
#             #     "SANVIYA SAAL DOAM": 2,
#             #     "SANVIYA SAAL AWWAL": 2,
#             #     "ALIYA SAAL DOAM": 4,
#             #     "ALIYA SAAL AWWAL": 4,
#             # }

#             # papers = [self.paper1, self.paper2, self.paper3, self.paper4]

#             # # required_papers = CLASS_PAPER_COUNT.get(self.student_class, 0)
#             # normalized_class = self.student_class.replace("_", " ").strip().upper()
#             # required_papers = CLASS_PAPER_COUNT.get(normalized_class, 0)
#             # required_marks = papers[:required_papers]

#             # # ===== No valid class =====
#             # if required_papers == 0:
#             #     self.total = 0
#             #     self.grand_total = 0
#             #     self.avg_percentage = 0
#             #     self.result = None
#             #     self.division = None

#             # # ===== Required papers not fully entered =====
#             # elif any(mark is None for mark in required_marks):
#             #     self.total = 0
#             #     self.grand_total = required_papers * 100
#             #     self.avg_percentage = 0
#             #     self.result = None
#             #     self.division = None

#             # # ===== Full Calculation =====
#             # else:
#             #     self.total = sum(required_marks)
#             #     self.grand_total = required_papers * 100

#             #     self.avg_percentage = round(
#             #         (Decimal(self.total) / Decimal(self.grand_total)) * 100,
#             #         2
#             #     )

#             #     # Count subjects below passing marks (33)
#             #     failed_subjects = len([m for m in required_marks if m < 33])

#             #     if failed_subjects > 1:
#             #         self.result = "Fail"
#             #         self.division = None

#             #     elif failed_subjects == 1:
#             #         self.result = "Supply"
#             #         self.division = None

#             #     else:
#             #         self.result = "Pass"

#             #         if self.avg_percentage >= 60:
#             #             self.division = "First Division"
#             #         elif self.avg_percentage >= 45:
#             #             self.division = "Second Division"
#             #         else:
#             #             self.division = "Third Division"

#             # super().save(*args, **kwargs)
            
#             # ====================================================
#             # ================= CLASS-WISE RESULT LOGIC ==========
#             # ====================================================

#             CLASS_PAPER_COUNT = {
#                 "IBTIDAI SAAL DOAM": 1,
#                 "IBTIDAI SAAL AWWAL": 1,

#                 "SANVIYA SAAL DOAM": 2,
#                 "SANVIYA SAAL AWWAL": 2,

#                 "ALIYA SAAL DOAM": 4,
#                 "ALIYA SAAL AWWAL": 4,
#             }

#             PASSING_MARKS = 40

#             # ----------------------------------------------------
#             # Normalize class name
#             # ----------------------------------------------------

#             normalized_class = (
#                 self.student_class
#                 .replace("_", " ")
#                 .strip()
#                 .upper()
#             )

#             required_papers = CLASS_PAPER_COUNT.get(
#                 normalized_class,
#                 0
#             )

#             # ----------------------------------------------------
#             # Papers
#             # ----------------------------------------------------

#             marks = [
#                 self.paper1,
#                 self.paper2,
#                 self.paper3,
#                 self.paper4,
#             ]

#             absent = [
#                 self.paper1_absent,
#                 self.paper2_absent,
#                 self.paper3_absent,
#                 self.paper4_absent,
#             ]

#             marks = marks[:required_papers]
#             absent = absent[:required_papers]


#             # ====================================================
#             # INVALID CLASS
#             # ====================================================

#             if required_papers == 0:

#                 self.total = 0
#                 self.grand_total = 0
#                 self.avg_percentage = 0
#                 self.result = None
#                 self.division = None


#             # ====================================================
#             # CHECK WHETHER MARKS ARE STILL MISSING
#             # ====================================================

#             elif any(
#                 mark is None and not is_absent
#                 for mark, is_absent in zip(marks, absent)
#             ):

#                 # A blank mark is NOT automatically Absent.
#                 # It means marks have not been entered.

#                 self.total = 0
#                 self.grand_total = required_papers * 100
#                 self.avg_percentage = 0
#                 self.result = None
#                 self.division = None


#             else:

#                 # =================================================
#                 # COUNT ABSENT PAPERS
#                 # =================================================

#                 absent_count = sum(absent)

#                 # =================================================
#                 # ALL PAPERS ABSENT
#                 # =================================================

#                 if absent_count == required_papers:

#                     self.total = 0
#                     self.grand_total = required_papers * 100
#                     self.avg_percentage = 0

#                     self.result = "Absent"
#                     self.division = None


#                 else:

#                     # =================================================
#                     # PRESENT MARKS
#                     # =================================================

#                     present_marks = [
#                         mark
#                         for mark, is_absent in zip(marks, absent)
#                         if not is_absent
#                     ]

#                     self.total = sum(present_marks)

#                     self.grand_total = required_papers * 100

#                     self.avg_percentage = round(
#                         (
#                             Decimal(self.total)
#                             / Decimal(self.grand_total)
#                         ) * 100,
#                         2
#                     )

#                     # =================================================
#                     # COUNT FAILED PAPERS
#                     # =================================================
#                     #
#                     # Absent paper = failed paper for determining
#                     # Supply / Fail.
#                     #
#                     # Present paper < 40 = failed paper.
#                     # =================================================

#                     failed_papers = 0

#                     for mark, is_absent in zip(marks, absent):

#                         if is_absent:
#                             failed_papers += 1

#                         elif mark < PASSING_MARKS:
#                             failed_papers += 1


#                     # =================================================
#                     # FINAL RESULT
#                     # =================================================

#                     if failed_papers == 0:

#                         # -------------------------
#                         # PASS
#                         # -------------------------

#                         self.result = "Pass"

#                         if self.avg_percentage >= 60:
#                             self.division = "First Division"

#                         elif self.avg_percentage >= 45:
#                             self.division = "Second Division"

#                         else:
#                             self.division = "Third Division"


#                     elif failed_papers == 1:

#                         # -------------------------
#                         # ONE FAILED/ABSENT PAPER
#                         # -------------------------

#                         if required_papers == 1:

#                             # One-paper class + absent
#                             # was already handled above.
#                             #
#                             # Therefore this is a mark below 40.
#                             self.result = "Fail"

#                         else:

#                             self.result = "Supply"

#                         self.division = None


#                     else:

#                         # -------------------------
#                         # TWO OR MORE FAILED PAPERS
#                         # -------------------------

#                         self.result = "Fail"
#                         self.division = None



# from datetime import datetime
# from decimal import Decimal

# from django.db import models, transaction

# from centers.models import Center


# class Student(models.Model):

#     # ============================================================
#     # CHOICES
#     # ============================================================

#     RESULT_CHOICES = [
#         ("Pass", "Pass"),
#         ("Fail", "Fail"),
#         ("Supply", "Supply"),
#         ("Absent", "Absent"),
#     ]

#     DIVISION_CHOICES = [
#         ("First Division", "First Division"),
#         ("Second Division", "Second Division"),
#         ("Third Division", "Third Division"),
#     ]

#     GENDER_CHOICES = [
#         ("Male", "Male"),
#         ("Female", "Female"),
#         ("Other", "Other"),
#     ]

#     # ============================================================
#     # BASIC STUDENT INFORMATION
#     # ============================================================

#     student_id = models.CharField(
#         max_length=50,
#         blank=True
#     )

#     roll_no = models.CharField(
#         max_length=50,
#         blank=True
#     )

#     enroll_no = models.CharField(
#         max_length=50,
#         blank=True,
#         null=True
#     )

#     student_name = models.CharField(
#         max_length=200
#     )

#     father_husband_name = models.CharField(
#         max_length=200
#     )

#     student_class = models.CharField(
#         max_length=50
#     )

#     session = models.CharField(
#         max_length=50
#     )

#     medium = models.CharField(
#         max_length=50
#     )

#     phone_no = models.CharField(
#         max_length=50,
#         null=True,
#         blank=True
#     )

#     # ============================================================
#     # MARKS
#     # ============================================================

#     paper1 = models.PositiveIntegerField(
#         null=True,
#         blank=True
#     )

#     paper2 = models.PositiveIntegerField(
#         null=True,
#         blank=True
#     )

#     paper3 = models.PositiveIntegerField(
#         null=True,
#         blank=True
#     )

#     paper4 = models.PositiveIntegerField(
#         null=True,
#         blank=True
#     )

#     # ============================================================
#     # ABSENT STATUS
#     #
#     # False + mark=None  = marks not entered
#     # True  + mark=None  = absent
#     # False + mark=value = present
#     # ============================================================

#     paper1_absent = models.BooleanField(
#         default=False
#     )

#     paper2_absent = models.BooleanField(
#         default=False
#     )

#     paper3_absent = models.BooleanField(
#         default=False
#     )

#     paper4_absent = models.BooleanField(
#         default=False
#     )

#     # ============================================================
#     # RESULT FIELDS
#     # ============================================================

#     total = models.PositiveIntegerField(
#         default=0
#     )

#     grand_total = models.PositiveIntegerField(
#         default=0
#     )

#     avg_percentage = models.DecimalField(
#         max_digits=5,
#         decimal_places=2,
#         default=0
#     )

#     result = models.CharField(
#         max_length=20,
#         choices=RESULT_CHOICES,
#         null=True,
#         blank=True
#     )

#     division = models.CharField(
#         max_length=30,
#         choices=DIVISION_CHOICES,
#         null=True,
#         blank=True
#     )

#     # ============================================================
#     # OTHER INFORMATION
#     # ============================================================

#     city = models.CharField(
#         max_length=100,
#         null=True,
#         blank=True
#     )

#     center = models.ForeignKey(
#         Center,
#         to_field="center_id",
#         db_column="center_id",
#         on_delete=models.SET_NULL,
#         null=True,
#         blank=True
#     )

#     center_new = models.ForeignKey(
#         Center,
#         on_delete=models.SET_NULL,
#         null=True,
#         blank=True,
#         related_name="+"
#     )

#     gender = models.CharField(
#         max_length=20,
#         choices=GENDER_CHOICES
#     )

#     place = models.CharField(
#         max_length=100,
#         blank=True,
#         null=True
#     )

#     # ============================================================
#     # PUBLISHING
#     # ============================================================

#     is_published = models.BooleanField(
#         default=False
#     )

#     is_admit_card_published = models.BooleanField(
#         default=False
#     )

#     created_at = models.DateTimeField(
#         auto_now_add=True
#     )

#     # ============================================================
#     # SAVE
#     # ============================================================

#     def save(self, *args, **kwargs):

#         START_NUMBER = 86500

#         with transaction.atomic():

#             # ====================================================
#             # AUTO STUDENT ID
#             # ====================================================

#             if not self.student_id:

#                 students = (
#                     Student.objects
#                     .select_for_update()
#                     .filter(
#                         student_id__startswith="JIB"
#                     )
#                 )

#                 last_number = START_NUMBER - 1

#                 for student in students:

#                     if (
#                         student.student_id
#                         and len(student.student_id) > 3
#                     ):

#                         number_part = student.student_id[3:]

#                         if number_part.isdigit():

#                             last_number = max(
#                                 last_number,
#                                 int(number_part)
#                             )

#                 self.student_id = (
#                     f"JIB{last_number + 1:05d}"
#                 )

#             # ====================================================
#             # AUTO ROLL NUMBER
#             # ====================================================

#             if not self.roll_no:

#                 rolls = (
#                     Student.objects
#                     .select_for_update()
#                     .values_list(
#                         "roll_no",
#                         flat=True
#                     )
#                 )

#                 last_number = START_NUMBER - 1

#                 for roll in rolls:

#                     if roll and str(roll).isdigit():

#                         number = int(roll)

#                         if 86500 <= number <= 99999:

#                             last_number = max(
#                                 last_number,
#                                 number
#                             )

#                 self.roll_no = str(
#                     last_number + 1
#                 )

#             # ====================================================
#             # AUTO ENROLLMENT NUMBER
#             # ====================================================

#             if not self.enroll_no:

#                 year_suffix = (
#                     datetime.now().year % 100
#                 )

#                 enrolls = (
#                     Student.objects
#                     .select_for_update()
#                     .filter(
#                         enroll_no__endswith=(
#                             f"/{year_suffix}"
#                         )
#                     )
#                     .values_list(
#                         "enroll_no",
#                         flat=True
#                     )
#                 )

#                 last_number = START_NUMBER - 1

#                 for enroll in enrolls:

#                     if enroll and "/" in enroll:

#                         number_part = enroll.split("/")[0]

#                         if number_part.isdigit():

#                             last_number = max(
#                                 last_number,
#                                 int(number_part)
#                             )

#                 self.enroll_no = (
#                     f"{last_number + 1:06d}"
#                     f"/{year_suffix}"
#                 )

#             # ====================================================
#             # CLASS → NUMBER OF PAPERS
#             # ====================================================

#             CLASS_PAPER_COUNT = {

#                 "IBTIDAI SAAL AWWAL": 1,
#                 "IBTIDAI SAAL DOAM": 1,

#                 "SANVIYA SAAL AWWAL": 2,
#                 "SANVIYA SAAL DOAM": 2,

#                 "ALIYA SAAL AWWAL": 4,
#                 "ALIYA SAAL DOAM": 4,
#             }

#             # ====================================================
#             # PASSING MARKS
#             # ====================================================

#             PASSING_MARKS = 40

#             # ====================================================
#             # NORMALIZE CLASS
#             # ====================================================

#             normalized_class = (
#                 self.student_class
#                 .replace("_", " ")
#                 .strip()
#                 .upper()
#             )

#             required_papers = (
#                 CLASS_PAPER_COUNT.get(
#                     normalized_class,
#                     0
#                 )
#             )

#             # ====================================================
#             # MARKS
#             # ====================================================

#             marks = [
#                 self.paper1,
#                 self.paper2,
#                 self.paper3,
#                 self.paper4,
#             ]

#             # ====================================================
#             # ABSENT FLAGS
#             # ====================================================

#             absent_flags = [
#                 self.paper1_absent,
#                 self.paper2_absent,
#                 self.paper3_absent,
#                 self.paper4_absent,
#             ]

#             required_marks = marks[
#                 :required_papers
#             ]

#             required_absent = absent_flags[
#                 :required_papers
#             ]

#             # ====================================================
#             # INVALID CLASS
#             # ====================================================

#             if required_papers == 0:

#                 self.total = 0
#                 self.grand_total = 0
#                 self.avg_percentage = Decimal("0.00")
#                 self.result = None
#                 self.division = None

#             # ====================================================
#             # MARKS NOT COMPLETELY ENTERED
#             # ====================================================

#             elif any(
#                 mark is None and not absent
#                 for mark, absent
#                 in zip(
#                     required_marks,
#                     required_absent
#                 )
#             ):

#                 # None + False means:
#                 # MARKS HAVE NOT BEEN ENTERED.
#                 #
#                 # This is NOT Absent.

#                 self.total = 0

#                 self.grand_total = (
#                     required_papers * 100
#                 )

#                 self.avg_percentage = Decimal(
#                     "0.00"
#                 )

#                 self.result = None
#                 self.division = None

#             # ====================================================
#             # RESULT CALCULATION
#             # ====================================================

#             else:

#                 # =================================================
#                 # COUNT ABSENT PAPERS
#                 # =================================================

#                 absent_count = sum(
#                     required_absent
#                 )

#                 # =================================================
#                 # ALL PAPERS ABSENT
#                 # =================================================

#                 if absent_count == required_papers:

#                     self.total = 0

#                     self.grand_total = (
#                         required_papers * 100
#                     )

#                     self.avg_percentage = Decimal(
#                         "0.00"
#                     )

#                     self.result = "Absent"
#                     self.division = None

#                 else:

#                     # =============================================
#                     # PRESENT MARKS
#                     # =============================================

#                     present_marks = [
#                         mark
#                         for mark, absent
#                         in zip(
#                             required_marks,
#                             required_absent
#                         )
#                         if not absent
#                     ]

#                     self.total = sum(
#                         present_marks
#                     )

#                     self.grand_total = (
#                         required_papers * 100
#                     )

#                     self.avg_percentage = round(
#                         (
#                             Decimal(self.total)
#                             /
#                             Decimal(self.grand_total)
#                         ) * Decimal("100"),
#                         2
#                     )

#                     # =============================================
#                     # COUNT FAILED PAPERS
#                     #
#                     # Absent = failed paper for Supply/Fail
#                     # Mark < 40 = failed paper
#                     # =============================================

#                     failed_papers = 0

#                     for mark, absent in zip(
#                         required_marks,
#                         required_absent
#                     ):

#                         if absent:

#                             failed_papers += 1

#                         elif mark < PASSING_MARKS:

#                             failed_papers += 1

#                     # =============================================
#                     # PASS
#                     # =============================================

#                     if failed_papers == 0:

#                         self.result = "Pass"

#                         if self.avg_percentage >= 60:

#                             self.division = (
#                                 "First Division"
#                             )

#                         elif self.avg_percentage >= 45:

#                             self.division = (
#                                 "Second Division"
#                             )

#                         else:

#                             self.division = (
#                                 "Third Division"
#                             )

#                     # =============================================
#                     # ONE FAILED PAPER
#                     # =============================================

#                     elif failed_papers == 1:

#                         if required_papers == 1:

#                             self.result = "Fail"

#                         else:

#                             self.result = "Supply"

#                         self.division = None

#                     # =============================================
#                     # TWO OR MORE FAILED PAPERS
#                     # =============================================

#                     else:

#                         self.result = "Fail"
#                         self.division = None

#             # ====================================================
#             # SAVE
#             # ====================================================

#             super().save(*args, **kwargs)



from datetime import datetime
from decimal import Decimal

from django.db import models, transaction

from centers.models import Center


class Student(models.Model):

    # =========================================================
    # CHOICES
    # =========================================================

    RESULT_CHOICES = [
        ("Pass", "Pass"),
        ("Fail", "Fail"),
        ("Supply", "Supply"),
        ("Absent", "Absent"),
    ]

    DIVISION_CHOICES = [
        ("First Division", "First Division"),
        ("Second Division", "Second Division"),
        ("Third Division", "Third Division"),
    ]

    GENDER_CHOICES = [
        ("Male", "Male"),
        ("Female", "Female"),
        ("Other", "Other"),
    ]

    # =========================================================
    # STUDENT INFORMATION
    # =========================================================

    student_id = models.CharField(
        max_length=50,
        blank=True
    )

    roll_no = models.CharField(
        max_length=50,
        blank=True
    )

    enroll_no = models.CharField(
        max_length=50,
        blank=True,
        null=True
    )

    student_name = models.CharField(
        max_length=200
    )

    father_husband_name = models.CharField(
        max_length=200
    )

    student_class = models.CharField(
        max_length=50
    )

    session = models.CharField(
        max_length=50
    )

    medium = models.CharField(
        max_length=50
    )

    phone_no = models.CharField(
        max_length=50,
        null=True,
        blank=True
    )

    # =========================================================
    # PAPERS
    #
    # NULL means:
    # The mark has not been entered / student was absent.
    #
    # We do NOT need paper1_absent, paper2_absent, etc.
    # =========================================================

    paper1 = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    paper2 = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    paper3 = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    paper4 = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    # =========================================================
    # RESULT INFORMATION
    # =========================================================

    total = models.PositiveIntegerField(
        default=0
    )

    grand_total = models.PositiveIntegerField(
        default=0
    )

    avg_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0
    )

    result = models.CharField(
        max_length=20,
        choices=RESULT_CHOICES,
        null=True,
        blank=True
    )

    division = models.CharField(
        max_length=30,
        choices=DIVISION_CHOICES,
        null=True,
        blank=True
    )

    # =========================================================
    # OTHER INFORMATION
    # =========================================================

    city = models.CharField(
        max_length=100,
        null=True,
        blank=True
    )

    center = models.ForeignKey(
        Center,
        to_field="center_id",
        db_column="center_id",
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    center_new = models.ForeignKey(
        Center,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="+"
    )

    gender = models.CharField(
        max_length=20,
        choices=GENDER_CHOICES
    )

    place = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )

    is_published = models.BooleanField(
        default=False
    )

    is_admit_card_published = models.BooleanField(
        default=False
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    # =========================================================
    # RESULT CONFIGURATION
    # =========================================================

    CLASS_PAPER_COUNT = {
        "IBTIDAI SAAL AWWAL": 1,
        "IBTIDAI SAAL DOAM": 1,

        "SANVIYA SAAL AWWAL": 2,
        "SANVIYA SAAL DOAM": 2,

        "ALIYA SAAL AWWAL": 4,
        "ALIYA SAAL DOAM": 4,
    }

    PASS_MARK = 40

    # =========================================================
    # NORMALIZE CLASS
    # =========================================================

    def get_normalized_class(self):
        """
        Converts:

        IBTIDAI_SAAL_AWWAL
        IBTIDAI SAAL AWWAL
        ibtidai_saal_awwal

        into:

        IBTIDAI SAAL AWWAL
        """

        if not self.student_class:
            return ""

        return (
            self.student_class
            .replace("_", " ")
            .strip()
            .upper()
        )

    # =========================================================
    # GET REQUIRED PAPER COUNT
    # =========================================================

    def get_required_paper_count(self):
        normalized_class = self.get_normalized_class()

        return self.CLASS_PAPER_COUNT.get(
            normalized_class,
            0
        )

    # =========================================================
    # SAVE
    # =========================================================

    def save(self, *args, **kwargs):

        START_NUMBER = 86500

        with transaction.atomic():

            # =================================================
            # AUTO STUDENT ID
            # =================================================

            if not self.student_id:

                students = (
                    Student.objects
                    .select_for_update()
                    .filter(
                        student_id__startswith="JIB"
                    )
                )

                last_number = START_NUMBER - 1

                for student in students:

                    if (
                        student.student_id
                        and len(student.student_id) > 3
                    ):

                        number_part = student.student_id[3:]

                        if number_part.isdigit():

                            last_number = max(
                                last_number,
                                int(number_part)
                            )

                self.student_id = (
                    f"JIB{last_number + 1:05d}"
                )

            # =================================================
            # AUTO ROLL NUMBER
            # =================================================

            if not self.roll_no:

                rolls = (
                    Student.objects
                    .select_for_update()
                    .values_list(
                        "roll_no",
                        flat=True
                    )
                )

                last_number = START_NUMBER - 1

                for roll in rolls:

                    if roll and str(roll).isdigit():

                        number = int(roll)

                        if 86500 <= number <= 99999:

                            last_number = max(
                                last_number,
                                number
                            )

                self.roll_no = str(
                    last_number + 1
                )

            # =================================================
            # AUTO ENROLL NUMBER
            # =================================================

            if not self.enroll_no:

                year_suffix = (
                    datetime.now().year % 100
                )

                enrolls = (
                    Student.objects
                    .select_for_update()
                    .filter(
                        enroll_no__endswith=(
                            f"/{year_suffix}"
                        )
                    )
                    .values_list(
                        "enroll_no",
                        flat=True
                    )
                )

                last_number = START_NUMBER - 1

                for enroll in enrolls:

                    if enroll and "/" in enroll:

                        number_part = enroll.split("/")[0]

                        if number_part.isdigit():

                            last_number = max(
                                last_number,
                                int(number_part)
                            )

                self.enroll_no = (
                    f"{last_number + 1:06d}/{year_suffix}"
                )

            # =================================================
            # RESULT CALCULATION
            # =================================================

            required_papers = (
                self.get_required_paper_count()
            )

            papers = [
                self.paper1,
                self.paper2,
                self.paper3,
                self.paper4,
            ]

            required_marks = papers[:required_papers]

            # =================================================
            # INVALID CLASS
            # =================================================

            if required_papers == 0:

                self.total = 0

                self.grand_total = 0

                self.avg_percentage = Decimal("0.00")

                self.result = None

                self.division = None

            # =================================================
            # ABSENT
            #
            # If ANY required paper is NULL,
            # student is considered absent.
            #
            # Examples:
            #
            # P1 = NULL
            #       -> Absent
            #
            # P1 = 50
            # P2 = NULL
            #       -> Absent
            #
            # P1 = NULL
            # P2 = NULL
            #       -> Absent
            # =================================================

            elif any(
                mark is None
                for mark in required_marks
            ):

                # Keep entered marks in total.
                self.total = sum(
                    mark
                    for mark in required_marks
                    if mark is not None
                )

                self.grand_total = (
                    required_papers * 100
                )

                self.avg_percentage = Decimal("0.00")

                self.result = "Absent"

                self.division = None

            # =================================================
            # ALL PAPERS PRESENT
            # =================================================

            else:

                self.total = sum(
                    required_marks
                )

                self.grand_total = (
                    required_papers * 100
                )

                self.avg_percentage = round(
                    (
                        Decimal(self.total)
                        /
                        Decimal(self.grand_total)
                    ) * Decimal("100"),
                    2
                )

                
                # =============================================
                # COUNT PAPERS BELOW 40
                # =============================================

                failed_subjects = sum(
                    1
                    for mark in required_marks
                    if mark < self.PASS_MARK
                )

                normalized_class = self.get_normalized_class()

                # =============================================
                # IBTIDAI AWWAL / DOAM
                # ONLY PASS OR FAIL
                # =============================================

                if normalized_class in [
                    "IBTIDAI SAAL AWWAL",
                    "IBTIDAI SAAL DOAM",
                ]:

                    if failed_subjects >= 1:
                        self.result = "Fail"
                        self.division = None

                    else:
                        self.result = "Pass"

                        if self.avg_percentage >= 60:
                            self.division = "First Division"

                        elif self.avg_percentage >= 50:
                            self.division = "Second Division"

                        else:
                            self.division = "Third Division"

                # =============================================
                # OTHER CLASSES
                # KEEP EXISTING SUPPLY LOGIC
                # =============================================

                else:

                    if failed_subjects >= 2:
                        self.result = "Fail"
                        self.division = None

                    elif failed_subjects == 1:
                        self.result = "Supply"
                        self.division = None

                    else:
                        self.result = "Pass"

                        if self.avg_percentage >= 60:
                            self.division = "First Division"

                        elif self.avg_percentage >= 50:
                            self.division = "Second Division"

                        else:
                            self.division = "Third Division"


            # =================================================
            # FINAL SAVE
            # =================================================

            super().save(*args, **kwargs)