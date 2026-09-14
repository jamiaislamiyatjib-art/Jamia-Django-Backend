
from rest_framework import serializers
from .models import Student
from rest_framework.pagination import PageNumberPagination
from num2words import num2words
from django.db import transaction
from .models import Center




# class StudentSerializer(serializers.ModelSerializer):
#     paper1 = serializers.IntegerField(allow_null=True, required=False)
#     paper2 = serializers.IntegerField(allow_null=True, required=False)
#     paper3 = serializers.IntegerField(allow_null=True, required=False)
#     paper4 = serializers.IntegerField(allow_null=True, required=False)

#     admission_type = serializers.CharField(read_only=True)

#     center = serializers.PrimaryKeyRelatedField(
#         queryset=Center.objects.all(),
#         required=False,
#         allow_null=True
#     )

#     center_id = serializers.SerializerMethodField()
#     center_name = serializers.SerializerMethodField()

#     class Meta:
#         model = Student
#         fields = [
#             "id",
#             "student_id",
#             "roll_no",
#             "enroll_no",
#             "student_name",
#             "father_husband_name",
#             "phone_no",
#             "gender",
#             "student_class",
#             "session",
#             "medium",
#             "city",
#             "place",
#             "paper1",
#             "paper2",
#             "paper3",
#             "paper4",
#             "center",
#             "center_id",
#             "center_name",
#             "admission_type",
#             "total",
#             "avg_percentage",
#             "result",
#             "division",
#             "grand_total",
#             "is_published", 
#         ]
#         read_only_fields = (
#                 "total",
#                 "avg_percentage",
#                 "result",
#                 "division",
#                 "grand_total",
#             )

#     # 🔍 DEBUG CENTER ID
#     def get_center_id(self, obj):
#         print("------ CENTER DEBUG START ------")
#         print("Student:", obj.student_name)
#         print("Center object:", obj.center)

#         if obj.center:
#             print("Center ID:", obj.center.center_id)
#             print("Center Name:", obj.center.center_name)
#             print("------ CENTER DEBUG END ------")
#             return obj.center.center_id

#         print("Center is NULL")
#         print("------ CENTER DEBUG END ------")
#         return None

#     # 🔍 DEBUG CENTER NAME
#     def get_center_name(self, obj):
#         if obj.center:
#             return obj.center.center_name
#         return None

#     # 🔍 FULL SERIALIZER DEBUG
#     def to_representation(self, instance):
#         data = super().to_representation(instance)

#         print("\n========= STUDENT SERIALIZER DEBUG =========")
#         print("Student Name:", instance.student_name)
#         print("Center:", instance.center)
#         print("Center ID:", getattr(instance.center, "center_id", None))
#         print("Center Name:", getattr(instance.center, "center_name", None))
#         print("Serialized Data:", data)
#         print("===========================================\n")

#         return data


# from rest_framework import serializers

# from .models import Student
# from centers.models import Center


# class StudentSerializer(serializers.ModelSerializer):

#     # ============================================================
#     # MARKS
#     # ============================================================

#     paper1 = serializers.IntegerField(
#         allow_null=True,
#         required=False
#     )

#     paper2 = serializers.IntegerField(
#         allow_null=True,
#         required=False
#     )

#     paper3 = serializers.IntegerField(
#         allow_null=True,
#         required=False
#     )

#     paper4 = serializers.IntegerField(
#         allow_null=True,
#         required=False
#     )

#     # ============================================================
#     # ABSENT FLAGS
#     # ============================================================

#     paper1_absent = serializers.BooleanField(
#         required=False,
#         default=False
#     )

#     paper2_absent = serializers.BooleanField(
#         required=False,
#         default=False
#     )

#     paper3_absent = serializers.BooleanField(
#         required=False,
#         default=False
#     )

#     paper4_absent = serializers.BooleanField(
#         required=False,
#         default=False
#     )

#     # ============================================================
#     # OTHER
#     # ============================================================

#     admission_type = serializers.CharField(
#         read_only=True
#     )

#     center = serializers.PrimaryKeyRelatedField(
#         queryset=Center.objects.all(),
#         required=False,
#         allow_null=True
#     )

#     center_id = serializers.SerializerMethodField()

#     center_name = serializers.SerializerMethodField()

#     # ============================================================
#     # META
#     # ============================================================

#     class Meta:

#         model = Student

#         fields = [

#             "id",

#             # Student information
#             "student_id",
#             "roll_no",
#             "enroll_no",
#             "student_name",
#             "father_husband_name",
#             "phone_no",
#             "gender",

#             # Academic information
#             "student_class",
#             "session",
#             "medium",
#             "city",
#             "place",

#             # Marks
#             "paper1",
#             "paper2",
#             "paper3",
#             "paper4",

#             # Absent
#             "paper1_absent",
#             "paper2_absent",
#             "paper3_absent",
#             "paper4_absent",

#             # Center
#             "center",
#             "center_id",
#             "center_name",

#             "admission_type",

#             # Result
#             "total",
#             "avg_percentage",
#             "result",
#             "division",
#             "grand_total",

#             "is_published",
#         ]

#         read_only_fields = (
#             "total",
#             "avg_percentage",
#             "result",
#             "division",
#             "grand_total",
#         )

#     # ============================================================
#     # CENTER ID
#     # ============================================================

#     def get_center_id(self, obj):

#         if obj.center:

#             return obj.center.center_id

#         return None

#     # ============================================================
#     # CENTER NAME
#     # ============================================================

#     def get_center_name(self, obj):

#         if obj.center:

#             return obj.center.center_name

#         return None

#     # ============================================================
#     # DEBUG
#     # ============================================================

#     def to_representation(self, instance):

#         data = super().to_representation(
#             instance
#         )

#         print(
#             "\n========= STUDENT SERIALIZER ========="
#         )

#         print(
#             "Student:",
#             instance.student_name
#         )

#         print(
#             "Class:",
#             instance.student_class
#         )

#         print(
#             "Paper 1:",
#             instance.paper1,
#             "Absent:",
#             instance.paper1_absent
#         )

#         print(
#             "Paper 2:",
#             instance.paper2,
#             "Absent:",
#             instance.paper2_absent
#         )

#         print(
#             "Paper 3:",
#             instance.paper3,
#             "Absent:",
#             instance.paper3_absent
#         )

#         print(
#             "Paper 4:",
#             instance.paper4,
#             "Absent:",
#             instance.paper4_absent
#         )

#         print(
#             "Total:",
#             instance.total
#         )

#         print(
#             "Grand Total:",
#             instance.grand_total
#         )

#         print(
#             "Percentage:",
#             instance.avg_percentage
#         )

#         print(
#             "Result:",
#             instance.result
#         )

#         print(
#             "Division:",
#             instance.division
#         )

#         print(
#             "======================================\n"
#         )

#         return data



from rest_framework import serializers

from .models import Student
from centers.models import Center


class StudentSerializer(serializers.ModelSerializer):

    # =========================================================
    # PAPER FIELDS
    # =========================================================

    paper1 = serializers.IntegerField(
        allow_null=True,
        required=False
    )

    paper2 = serializers.IntegerField(
        allow_null=True,
        required=False
    )

    paper3 = serializers.IntegerField(
        allow_null=True,
        required=False
    )

    paper4 = serializers.IntegerField(
        allow_null=True,
        required=False
    )

    # =========================================================
    # ADMISSION TYPE
    # =========================================================

    admission_type = serializers.CharField(
        read_only=True
    )

    # =========================================================
    # CENTER
    # =========================================================

    center = serializers.PrimaryKeyRelatedField(
        queryset=Center.objects.all(),
        required=False,
        allow_null=True
    )

    center_id = serializers.SerializerMethodField()

    center_name = serializers.SerializerMethodField()

    # =========================================================
    # META
    # =========================================================

    class Meta:

        model = Student

        fields = [
            "id",

            "student_id",
            "roll_no",
            "enroll_no",

            "student_name",
            "father_husband_name",

            "phone_no",
            "gender",

            "student_class",
            "session",
            "medium",

            "city",
            "place",

            # Papers
            "paper1",
            "paper2",
            "paper3",
            "paper4",

            # Center
            "center",
            "center_id",
            "center_name",

            # Other
            "admission_type",

            # Result
            "total",
            "avg_percentage",
            "result",
            "division",
            "grand_total",

            "is_published",
        ]

        # =====================================================
        # CALCULATED FIELDS ARE READ ONLY
        # =====================================================

        read_only_fields = (
            "total",
            "avg_percentage",
            "result",
            "division",
            "grand_total",
        )

    # =========================================================
    # CENTER ID
    # =========================================================

    def get_center_id(self, obj):

        if obj.center:
            return obj.center.center_id

        return None

    # =========================================================
    # CENTER NAME
    # =========================================================

    def get_center_name(self, obj):

        if obj.center:
            return obj.center.center_name

        return None
    
    
    
    

class StandardResultsSetPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'limit'
    max_page_size = 100
    

class StudentResultSerializer(serializers.ModelSerializer):
    center_name = serializers.CharField(source="center.center_name", read_only=True)
    center_id = serializers.CharField(source="center.center_id", read_only=True)

    class Meta:
        model = Student
        fields = [
            "student_name",
            "roll_no",
            "father_husband_name",
            "student_class",
            "session",
            "medium",
            "paper1",
            "paper2",
            "paper3",
            "paper4",
            "total",
            "avg_percentage",
            "result",
            "division",
            "city",
            "center_name",
            "center_id",
            "is_published",
        ]

class AdmitCardSerializer(serializers.ModelSerializer):
    center_name = serializers.CharField(source="center.center_name", read_only=True)
    center_code = serializers.CharField(source="center.center_id", read_only=True)

    class Meta:
        model = Student
        fields = [
            "student_name",
            "father_husband_name",
            "roll_no",
            "enroll_no",
            "student_class",
            "session",
            "medium",
            "gender",
            "city",
            "place",
            "center_name",
            "center_code",
        ]
        

class SummarySerializer(serializers.Serializer):
    total = serializers.IntegerField()
    present = serializers.IntegerField()
    absent = serializers.IntegerField()
    pass_count = serializers.IntegerField()
    fail_count = serializers.IntegerField()
    first_division = serializers.IntegerField()
    second_division = serializers.IntegerField()
    third_division = serializers.IntegerField()


class LifafaSerializer(serializers.ModelSerializer):
    center_name = serializers.CharField(source="center.center_name")

    class Meta:
        model = Student
        fields = [
            "student_name", "father_husband_name",
            "roll_no", "student_class",
            "city", "place", "center_name"
        ]
        
    


class MarksheetSerializer(serializers.ModelSerializer):

    center_name = serializers.SerializerMethodField()
    center_id = serializers.SerializerMethodField()
    max_total = serializers.SerializerMethodField()
    total_words = serializers.SerializerMethodField()

    class Meta:
        model = Student
        fields = [
            "student_name",
            "father_husband_name",
            "roll_no",
            "enroll_no",
            "student_class",
            "session",
            "place",
            "medium",
            "paper1",
            "paper2",
            "paper3",
            "paper4",
            "total",
            "avg_percentage",
            "result",
            "division",
            "center_name",
            "center_id",
            "max_total",
            "total_words",
        ]

    # ✅ CENTER NAME
    def get_center_name(self, obj):
        print("Marksheet Center:", obj.center)

        if obj.center:
            return obj.center.center_name
        return None

    # ✅ CENTER ID
    def get_center_id(self, obj):
        if obj.center:
            return obj.center.center_id
        return None

    # ✅ TOTAL IN WORDS
    def get_total_words(self, obj):
        return num2words(obj.total).title() if obj.total else "Zero"

    # ✅ MAX TOTAL
    def get_max_total(self, obj):
        return obj.grand_total
    

# class MeritListSerializer(serializers.Serializer):
#     roll_no = serializers.CharField()
#     enroll_no = serializers.CharField()
#     center_id = serializers.CharField()
#     student_name = serializers.CharField()
#     previous = serializers.IntegerField()
#     current = serializers.IntegerField()
#     two_year_total = serializers.IntegerField()
#     rank = serializers.IntegerField()

# class MeritListSerializer(serializers.ModelSerializer):
#     center_id = serializers.CharField(
#         source="center.center_id",
#         read_only=True
#     )

#     class Meta:
#         model = Student

#         fields = [
#             "id",
#             "student_id",
#             "roll_no",
#             "enroll_no",
#             "student_name",
#             "gender",
#             "father_name",
#             "student_class",
#             "session",
#             "medium",
#             "phone_no",
#             "center_id",
#             "city",

#             # Merit fields
#             "previous",
#             "current",
#             "two_year_total",
#             "rank",
#         ]

#         read_only_fields = [
#             "previous",
#             "current",
#             "two_year_total",
#             "rank",
#         ]

class MeritListSerializer(serializers.Serializer):

    id = serializers.IntegerField()

    student_id = serializers.CharField(
        allow_blank=True,
        required=False
    )

    roll_no = serializers.CharField(
        allow_blank=True,
        required=False
    )

    enroll_no = serializers.CharField(
        allow_blank=True,
        required=False
    )

    student_name = serializers.CharField(
        allow_blank=True,
        required=False
    )

    gender = serializers.CharField(
        allow_blank=True,
        required=False
    )

    father_husband_name = serializers.CharField(
        allow_blank=True,
        required=False
    )

    student_class = serializers.CharField(
        allow_blank=True,
        required=False
    )

    session = serializers.CharField(
        allow_blank=True,
        required=False
    )

    medium = serializers.CharField(
        allow_blank=True,
        required=False
    )

    phone_no = serializers.CharField(
        allow_blank=True,
        required=False
    )

    center_id = serializers.CharField(
        allow_blank=True,
        required=False
    )

    center_name = serializers.CharField(
        allow_blank=True,
        required=False
    )

    city = serializers.CharField(
        allow_blank=True,
        required=False
    )

    previous = serializers.IntegerField()

    current = serializers.IntegerField()

    two_year_total = serializers.IntegerField()

    rank = serializers.IntegerField()



class ReportRowSerializer(serializers.ModelSerializer):
    center_id = serializers.CharField(source="center.center_id", read_only=True)
    center_name = serializers.CharField(source="center.center_name", read_only=True)
    state = serializers.CharField(source="center.state", read_only=True)
    city = serializers.CharField(source="center.city", read_only=True)

    # ✅ ADD THIS LINE (IMPORTANT)
    admission_type = serializers.CharField(read_only=True)

    class Meta:
        model = Student
        fields = [
            "student_id",
            "roll_no",
            "enroll_no",
            "student_name",
            "father_husband_name",
            "gender",
            "student_class",
            "session",
            "medium",
            "division",
            "result",
            "avg_percentage",
            "admission_type",   # ✅ UNCOMMENTED
            "center_id",
            "center_name",
            "state",
            "city",
        ]