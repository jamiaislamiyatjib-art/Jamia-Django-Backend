# =====================================================
# PYTHON UTILITIES
# =====================================================
from datetime import datetime
import re


# =====================================================
# THIRD-PARTY UTILITIES
# =====================================================
from num2words import num2words
from django_filters.rest_framework import DjangoFilterBackend


# =====================================================
# DJANGO ORM & DB UTILITIES
# =====================================================
from django.db import transaction
from django.db.models import (
    Q,
    F,
    Count,
    Case,
    When,
    Value,
    CharField,
    IntegerField,
    Max,
)
from django.db.models.functions import (
    Coalesce,
    Trim,
    Replace,
    Upper,
)


# =====================================================
# DJANGO REST FRAMEWORK
# =====================================================
from rest_framework import (
    viewsets,
    filters,
    status,
)
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView


# =====================================================
# LOCAL MODELS
# =====================================================
from .models import Student


# =====================================================
# LOCAL SERIALIZERS
# =====================================================
from .serializers import (
    StudentSerializer,
    StudentResultSerializer,
    AdmitCardSerializer,
    MarksheetSerializer,
    MeritListSerializer,
    LifafaSerializer,
    ReportRowSerializer,
)


# =====================================================
# LOCAL PAGINATION
# =====================================================
from .pagination import (
    StudentReportPagination,
    MeritPagination,
    StandardResultsSetPagination,
)

# ----------------------------------------
# CLASS NAME NORMALIZER
# ----------------------------------------
def normalize_class_name(name):
    if not name:
        return ""

    name = name.lower().replace("-", "_").replace(" ", "_")

    mapping = {
        "ibtidai_saal_awwal": "IBTIDAI SAAL AWWAL",
        "ibtidai_saal_doam": "IBTIDAI SAAL DOAM",
        "sanviya_saal_awwal": "SANVIYA SAAL AWWAL",
        "sanviya_saal_doam": "SANVIYA SAAL DOAM",
        "aliya_saal_awwal": "ALIYA SAAL AWWAL",
        "aliya_saal_doam": "ALIYA SAAL DOAM",
    }

    return mapping.get(name, name.upper())





MONTH_MAP = {
    "JAN": "01", "FEB": "02", "MAR": "03", "APR": "04",
    "MAY": "05", "JUN": "06", "JUL": "07", "AUG": "08",
    "SEP": "09", "OCT": "10", "NOV": "11", "DEC": "12",
    }

def normalize_enroll_no(enroll_no):
    if not enroll_no:
        return enroll_no

    enroll_no = enroll_no.strip().upper()

    # Replace month names with numbers
    for month, number in MONTH_MAP.items():
        enroll_no = enroll_no.replace(month, number)

    # Remove all non-digits
    enroll_no = re.sub(r"\D", "/", enroll_no)

    return enroll_no


CLASS_PROMOTION_MAP = {
    "IBTIDAI SAAL AWWAL": "IBTIDAI SAAL DOAM",
    "IBTIDAI SAAL DOAM": "SANVIYA SAAL AWWAL",
    "SANVIYA SAAL AWWAL": "SANVIYA SAAL DOAM",
    "SANVIYA SAAL DOAM": "ALIYA SAAL AWWAL",
    "ALIYA SAAL AWWAL": "ALIYA SAAL DOAM",
    "ALIYA SAAL DOAM": None,
}

def normalize_class_name(class_name):
    if not class_name:
        return None
    return class_name.replace("_", " ").upper()

# ================= Pagination =================
class StandardResultsSetPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'limit'
    max_page_size = 10000



    
from django.db.models import (
    Q,
    Case,
    When,
    Value,
    IntegerField,
)
from django.db.models.functions import (
    Trim,
    Replace,
    Upper,
)

from rest_framework import viewsets

from .models import Student
from .serializers import StudentSerializer
from .pagination import StandardResultsSetPagination


# class StudentViewSet(viewsets.ModelViewSet):

#     queryset = Student.objects.select_related("center").all()
#     serializer_class = StudentSerializer
#     pagination_class = StandardResultsSetPagination

#     # All filtering and searching are handled manually below.
#     filter_backends = []

#     # =====================================================
#     # GET QUERYSET
#     # =====================================================

#     def get_queryset(self):

#         # SWAGGER
#         if getattr(self, "swagger_fake_view", False):
#             return Student.objects.none()

#         # AUTHENTICATION
#         user = self.request.user

#         if not user.is_authenticated:
#             return Student.objects.none()

#         queryset = Student.objects.select_related("center").all()

#         # =====================================================
#         # STAFF CENTER RESTRICTION
#         # =====================================================

#         if getattr(user, "role", None) == "staff":

#             center = getattr(user, "center", None)

#             if not center:
#                 return Student.objects.none()

#             queryset = queryset.filter(center=center)

#         # =====================================================
#         # QUERY PARAMETERS
#         # =====================================================

#         params = self.request.query_params

#         session = (params.get("session") or "").strip()
#         student_class = (params.get("student_class") or "").strip()
#         center_id = (params.get("center_id") or "").strip()
#         search = (params.get("search") or "").strip()
#         student_id = (params.get("student_id") or "").strip()

#         # =====================================================
#         # EXACT STUDENT ID FILTER
#         # =====================================================

#         if student_id:

#             queryset = queryset.filter(
#                 student_id__iexact=student_id
#             )

#         # =====================================================
#         # NORMALIZE CLASS
#         # SPACE / UNDERSCORE COMPATIBILITY
#         # =====================================================

#         queryset = queryset.annotate(
#             normalized_student_class=Trim(
#                 Replace(
#                     Upper("student_class"),
#                     Value("_"),
#                     Value(" "),
#                 )
#             )
#         )

#         # =====================================================
#         # CLASS FILTER
#         # =====================================================

#         if student_class and student_class.upper() != "ALL":

#             normalized_class = (
#                 student_class.replace("_", " ")
#                 .strip()
#                 .upper()
#             )

#             queryset = queryset.filter(
#                 normalized_student_class=normalized_class
#             )

#         # =====================================================
#         # CENTER FILTER
#         # =====================================================

#         if center_id and center_id.upper() != "ALL":

#             queryset = queryset.filter(
#                 center__center_id__iexact=center_id
#             )

#         # =====================================================
#         # SESSION FILTER
#         # =====================================================

#         if session:

#             queryset = queryset.filter(
#                 session__iexact=session
#             )

#         # =====================================================
#         # GLOBAL SEARCH
#         # =====================================================

#         if search:

#             words = search.split()

#             # Four-digit years are treated as session searches.
#             session_words = [
#                 word for word in words
#                 if word.isdigit() and len(word) == 4
#             ]

#             if session_words:

#                 queryset = queryset.filter(
#                     session__iexact=session_words[0]
#                 )

#             # Every remaining word must match at least one field.
#             for word in words:

#                 word = word.strip()

#                 if not word:
#                     continue

#                 if word.isdigit() and len(word) == 4:
#                     continue

#                 queryset = queryset.filter(
#                     Q(student_id__iexact=word)
#                     | Q(enroll_no__iexact=word)
#                     | Q(roll_no__iexact=word)
#                     | Q(student_name__icontains=word)
#                     | Q(father_husband_name__icontains=word)
#                     | Q(student_class__icontains=word)
#                     | Q(gender__icontains=word)
#                     | Q(medium__icontains=word)
#                     | Q(city__icontains=word)
#                     | Q(place__icontains=word)
#                     | Q(center__center_name__icontains=word)
#                     | Q(center__center_id__icontains=word)
#                     | Q(phone_no__icontains=word)
#                     | Q(result__icontains=word)
#                     | Q(division__icontains=word)
#                     | Q(grand_total__icontains=word)
#                     | Q(avg_percentage__icontains=word)
#                 )

#         # =====================================================
#         # MARKS FILTER
#         #
#         # Activate with:
#         # ?marks_entered_only=true
#         #
#         # Show student if ANY ONE paper has marks >= 1.
#         #
#         # P1 >= 1 OR P2 >= 1 OR P3 >= 1 OR P4 >= 1
#         #
#         # Applies to ALL classes.
#         # =====================================================

#         marks_entered_only = (
#             params.get("marks_entered_only", "")
#             .strip()
#             .lower() == "true"
#         )

#         if marks_entered_only:

#             queryset = queryset.filter(
#                 Q(paper1__gte=1)
#                 | Q(paper2__gte=1)
#                 | Q(paper3__gte=1)
#                 | Q(paper4__gte=1)
#             )

#         # =====================================================
#         # CUSTOM CLASS ORDER
#         #
#         # 1. IBTIDAI SAAL AWWAL
#         # 2. IBTIDAI SAAL DOAM
#         # 3. SANVIYA SAAL AWWAL
#         # 4. SANVIYA SAAL DOAM
#         # 5. ALIYA SAAL AWWAL
#         # 6. ALIYA SAAL DOAM
#         # =====================================================

#         queryset = queryset.annotate(
#             class_order=Case(

#                 When(
#                     normalized_student_class="IBTIDAI SAAL AWWAL",
#                     then=Value(1),
#                 ),

#                 When(
#                     normalized_student_class="IBTIDAI SAAL DOAM",
#                     then=Value(2),
#                 ),

#                 When(
#                     normalized_student_class="SANVIYA SAAL AWWAL",
#                     then=Value(3),
#                 ),

#                 When(
#                     normalized_student_class="SANVIYA SAAL DOAM",
#                     then=Value(4),
#                 ),

#                 When(
#                     normalized_student_class="ALIYA SAAL AWWAL",
#                     then=Value(5),
#                 ),

#                 When(
#                     normalized_student_class="ALIYA SAAL DOAM",
#                     then=Value(6),
#                 ),

#                 default=Value(7),
#                 output_field=IntegerField(),
#             )
#         )

#         # =====================================================
#         # FINAL ORDERING
#         #
#         # Class order: specified order above.
#         # Student order: oldest first (smallest ID first).
#         # =====================================================

#         return queryset.order_by(
#             "class_order",
#             "id",
#         )


class StudentViewSet(viewsets.ModelViewSet):

    queryset = Student.objects.select_related("center").all()
    serializer_class = StudentSerializer
    pagination_class = StandardResultsSetPagination

    # All filtering and searching are handled manually.
    filter_backends = []

    # =====================================================
    # GET QUERYSET
    # =====================================================

    def get_queryset(self):

        # -------------------------------------------------
        # SWAGGER
        # -------------------------------------------------

        if getattr(self, "swagger_fake_view", False):
            return Student.objects.none()

        # -------------------------------------------------
        # AUTHENTICATION
        # -------------------------------------------------

        user = self.request.user

        if not user.is_authenticated:
            return Student.objects.none()

        queryset = Student.objects.select_related("center").all()

        # =====================================================
        # STAFF CENTER RESTRICTION
        # =====================================================

        if getattr(user, "role", None) == "staff":

            center = getattr(user, "center", None)

            if not center:
                return Student.objects.none()

            queryset = queryset.filter(center=center)

        # =====================================================
        # QUERY PARAMETERS
        # =====================================================

        params = self.request.query_params

        session = (params.get("session") or "").strip()
        student_class = (params.get("student_class") or "").strip()
        center_id = (params.get("center_id") or "").strip()
        search = (params.get("search") or "").strip()
        student_id = (params.get("student_id") or "").strip()

        # =====================================================
        # EXACT STUDENT ID FILTER
        # =====================================================

        if student_id:

            queryset = queryset.filter(
                student_id__iexact=student_id
            )

        # =====================================================
        # NORMALIZE CLASS
        # SPACE / UNDERSCORE COMPATIBILITY
        # =====================================================

        queryset = queryset.annotate(
            normalized_student_class=Trim(
                Replace(
                    Upper("student_class"),
                    Value("_"),
                    Value(" "),
                )
            )
        )

        # =====================================================
        # CLASS FILTER
        # =====================================================

        if student_class and student_class.upper() != "ALL":

            normalized_class = (
                student_class
                .replace("_", " ")
                .strip()
                .upper()
            )

            queryset = queryset.filter(
                normalized_student_class=normalized_class
            )

        # =====================================================
        # CENTER FILTER
        # =====================================================

        if center_id and center_id.upper() != "ALL":

            queryset = queryset.filter(
                center__center_id__iexact=center_id
            )

        # =====================================================
        # GLOBAL SEARCH
        #
        # IMPORTANT:
        #
        # If search exists, DO NOT apply the normal session
        # filter. This makes search GLOBAL across all sessions.
        #
        # Example:
        #
        # session=2026
        # search=Ahmed
        #
        # Result:
        # Ahmed 2024
        # Ahmed 2025
        # Ahmed 2026
        # Ahmed 2027
        #
        # However, if the search itself contains a 4-digit
        # year, that year is treated as an explicit session
        # search.
        # =====================================================

        if search:

            words = search.split()

            # -------------------------------------------------
            # Detect explicit session/year in search
            # -------------------------------------------------

            session_words = [
                word
                for word in words
                if word.isdigit() and len(word) == 4
            ]

            # -------------------------------------------------
            # If user searches a year, use that year.
            #
            # Example:
            # search = "Ahmed 2025"
            #
            # Result:
            # Ahmed from session 2025
            # -------------------------------------------------

            if session_words:

                queryset = queryset.filter(
                    session__iexact=session_words[0]
                )

            # -------------------------------------------------
            # Search every remaining word
            # -------------------------------------------------

            for word in words:

                word = word.strip()

                if not word:
                    continue

                # Skip explicit year because it was already
                # handled above.
                if word.isdigit() and len(word) == 4:
                    continue

                queryset = queryset.filter(
                    Q(student_id__iexact=word)
                    | Q(enroll_no__iexact=word)
                    | Q(roll_no__iexact=word)
                    | Q(student_name__icontains=word)
                    | Q(father_husband_name__icontains=word)
                    | Q(student_class__icontains=word)
                    | Q(gender__icontains=word)
                    | Q(medium__icontains=word)
                    | Q(city__icontains=word)
                    | Q(place__icontains=word)
                    | Q(center__center_name__icontains=word)
                    | Q(center__center_id__icontains=word)
                    | Q(phone_no__icontains=word)
                    | Q(result__icontains=word)
                    | Q(division__icontains=word)
                    | Q(grand_total__icontains=word)
                    | Q(avg_percentage__icontains=word)
                )

        else:

            # =================================================
            # NORMAL SESSION FILTER
            #
            # Only apply the selected session when there is
            # NO global search.
            # =================================================

            if session:

                queryset = queryset.filter(
                    session__iexact=session
                )

        # =====================================================
        # MARKS FILTER
        #
        # Activate with:
        # ?marks_entered_only=true
        #
        # Show student if ANY ONE paper has marks >= 1.
        # =====================================================

        marks_entered_only = (
            params.get("marks_entered_only", "")
            .strip()
            .lower() == "true"
        )

        if marks_entered_only:

            queryset = queryset.filter(
                Q(paper1__gte=1)
                | Q(paper2__gte=1)
                | Q(paper3__gte=1)
                | Q(paper4__gte=1)
            )

        # =====================================================
        # CUSTOM CLASS ORDER
        #
        # 1. IBTIDAI SAAL AWWAL
        # 2. IBTIDAI SAAL DOAM
        # 3. SANVIYA SAAL AWWAL
        # 4. SANVIYA SAAL DOAM
        # 5. ALIYA SAAL AWWAL
        # 6. ALIYA SAAL DOAM
        # =====================================================

        queryset = queryset.annotate(
            class_order=Case(

                When(
                    normalized_student_class="IBTIDAI SAAL AWWAL",
                    then=Value(1),
                ),

                When(
                    normalized_student_class="IBTIDAI SAAL DOAM",
                    then=Value(2),
                ),

                When(
                    normalized_student_class="SANVIYA SAAL AWWAL",
                    then=Value(3),
                ),

                When(
                    normalized_student_class="SANVIYA SAAL DOAM",
                    then=Value(4),
                ),

                When(
                    normalized_student_class="ALIYA SAAL AWWAL",
                    then=Value(5),
                ),

                When(
                    normalized_student_class="ALIYA SAAL DOAM",
                    then=Value(6),
                ),

                default=Value(7),
                output_field=IntegerField(),
            )
        )

        # =====================================================
        # FINAL ORDERING
        # =====================================================

        return queryset.order_by(
            "class_order",
            "id",
        )

    
    
    @action(detail=True, methods=["post"])
    def promote(self, request, pk=None):

        selected_student = self.get_object()

        # Always get latest session record
        student = (
            Student.objects
            .filter(student_id=selected_student.student_id)
            .order_by("-session")
            .first()
        )

        if not student:
            return Response(
                {"error": "Student not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        if student.result != "Pass":
            return Response(
                {"error": "Only passed students can be promoted."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Normalize class (handles underscore/space issue)
        current_class = student.student_class.replace("_", " ").strip().upper()
        next_class = CLASS_PROMOTION_MAP.get(current_class)

        if not next_class:
            return Response(
                {"error": "Student is already in final class."},
                status=status.HTTP_400_BAD_REQUEST
            )

        next_session = request.data.get("session")

        if not next_session:
            from datetime import datetime
            next_session = str(datetime.now().year)

        if int(next_session) <= int(student.session):
            return Response(
                {"error": "Next session must be greater than current session."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if Student.objects.filter(
            student_id=student.student_id,
            session=next_session
        ).exists():
            return Response(
                {"error": "Student already promoted to this session."},
                status=status.HTTP_400_BAD_REQUEST
            )

        with transaction.atomic():
            Student.objects.create(
                student_id=student.student_id,  
                enroll_no=normalize_enroll_no(student.enroll_no),
                student_name=student.student_name,
                father_husband_name=student.father_husband_name,
                phone_no=student.phone_no,
                student_class=next_class,
                session=next_session,
                medium=student.medium,
                city=student.city,
                center=student.center,
                gender=student.gender,
                place=student.place,
                is_admit_card_published=student.is_admit_card_published,
            )

        return Response(
            {"message": f"Student promoted to {next_class} ({next_session}) successfully."},
            status=status.HTTP_201_CREATED
        )
    
        
    def update(self, request, *args, **kwargs):
        print("===== DEBUG START =====")
        print("Request data:", request.data)  # Show what frontend sent
        print("kwargs:", kwargs)
        print("Student instance:", self.get_object())
        print("===== DEBUG END =====")

        serializer = self.get_serializer(self.get_object(), data=request.data, partial=True)
        if serializer.is_valid():
            self.perform_update(serializer)
            return Response(serializer.data)
        else:
            print("Serializer errors:", serializer.errors)  # Key debug info
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        
    
    @action(detail=False, methods=["get"], url_path="generate-ids")
    def generate_ids(self, request):
        year_suffix = datetime.now().year % 100  # 2026 → 26

        # ---------- STUDENT ID PREVIEW ----------
        last_student = Student.objects.filter(student_id__startswith="JIB").order_by("-id").first()
        if last_student and last_student.student_id[3:].isdigit():
            last_number = int(last_student.student_id[3:])
        else:
            last_number = 79999
        preview_student_id = f"JIB{last_number + 1:05d}"

        # ---------- ROLL NO PREVIEW ----------
        last_roll = Student.objects.exclude(roll_no__isnull=True).order_by("-id").values_list("roll_no", flat=True).first()
        if last_roll and str(last_roll).isdigit():
            preview_roll_no = str(int(last_roll) + 1).zfill(6)
        else:
            preview_roll_no = "100000"

        # ---------- ENROLL NO PREVIEW ----------
        last_enroll = Student.objects.exclude(enroll_no__isnull=True).order_by("-id").values_list("enroll_no", flat=True).first()
        if last_enroll and "/" in last_enroll and last_enroll.split("/")[0].isdigit():
            last_num = int(last_enroll.split("/")[0])
        else:
            last_num = 100000
        preview_enroll_no = f"{last_num + 1:06d}/{year_suffix}"

        return Response({
            "student_id": preview_student_id,
            "roll_no": preview_roll_no,
            "enroll_no": preview_enroll_no,
            "note": "Preview only. Final values assigned on save.",
        })


    
    def perform_create(self, serializer):
        user = self.request.user

        with transaction.atomic():

            data = serializer.validated_data

            # 🔥 Normalize class before save
            if "student_class" in data:
                data["student_class"] = normalize_class_name(data["student_class"])

            if getattr(user, "role", None) == "staff":
                serializer.save(
                    center=getattr(user, "center", None),
                    is_admit_card_published=True,
                    student_class=data.get("student_class")
                )
            else:
                serializer.save(
                    is_admit_card_published=True,
                    student_class=data.get("student_class")
                )
   
    # ================= TOGGLE PUBLISH =================
    @action(detail=True, methods=["post"])
    def toggle_publish(self, request, pk=None):
        student = self.get_object()
        student.is_published = not student.is_published
        student.save()
        return Response({
            "message": "Publish status updated",
            "is_published": student.is_published
        })
    

    
    # ================= BULK PUBLISH (CENTER BASED) =================
    @action(detail=False, methods=["post"])
    def bulk_publish(self, request):

        center_id = request.data.get("center_id")
        session = request.data.get("session")
        publish = request.data.get("publish", True)

        publish = True if str(publish).lower() == "true" else False

        if not session:
            return Response(
                {"error": "Session is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 🔒 Use get_queryset (respects staff center restriction)
        qs = self.get_queryset()

        print(f"[DEBUG] Center received: {center_id}")
        print(f"[DEBUG] Session received: {session}")
        print(f"[DEBUG] Total students before filter: {qs.count()}")

        if center_id and center_id != "ALL":
            qs = qs.filter(center__center_id=str(center_id).strip())
            print(f"[DEBUG] After center filter: {qs.count()}")

        qs = qs.filter(session=str(session).strip())
        print(f"[DEBUG] After session filter: {qs.count()}")

        updated_count = qs.update(is_published=publish)

        print(f"[DEBUG] Updated: {updated_count}")

        return Response({
            "message": f"{updated_count} students updated successfully",
            "updated": updated_count
        })
            
            
            
    @action(detail=True, methods=["post"])
    def toggle_admit_publish(self, request, pk=None):
        student = self.get_object()
        student.is_admit_card_published = not student.is_admit_card_published
        student.save()

        return Response({
            "message": "Admit publish status updated",
            "is_admit_published": student.is_admit_card_published
        })

    # ================= BULK ADMIT CARD PUBLISH =================
    @action(detail=False, methods=["post"])
    def bulk_admit_publish(self, request):
        student_class = request.data.get("student_class")
        session = request.data.get("session")
        publish = request.data.get("publish", True)

        if not student_class or not session:
            return Response(
                {"error": "student_class and session are required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        qs = Student.objects.filter(student_class=student_class, session=session)
        updated_count = qs.update(is_admit_card_published=publish)

        return Response({
            "message": "Bulk admit card updated successfully",
            "updated": updated_count
        })

    
    @action(detail=False, methods=["get"], url_path="summary")
    def summary(self, request):
        user = request.user
        qs = self.get_queryset()

        # Only published for non admin/staff
        if getattr(user, "role", None) not in ["admin", "staff"]:
            qs = qs.filter(is_published=True)

        session = request.query_params.get("session")
        gender = request.query_params.get("gender")
        center = request.query_params.get("center")

        if session:
            qs = qs.filter(session=session)

        if gender:
            qs = qs.filter(gender__iexact=gender)

        if center:
            # qs = qs.filter(center_id=center)
            if center and center.isdigit():
                qs = qs.filter(center__id=int(center))

        # ================= RESULT CONDITIONS =================

        pass_q = Q(result__iexact="Pass")
        fail_q = Q(result__iexact="Fail")

        # match Suppli / Supplie / SUPPLI / supply
        suppli_q = Q(result__icontains="suppl")

        # ================= OVERALL =================

        total = qs.count()
        absent = qs.filter(grand_total=0).count()
        present = total - absent

        pass_count = qs.filter(pass_q).count()
        fail_count = qs.filter(fail_q).count()
        supplie_count = qs.filter(suppli_q).count()

        overall = {
            "total": total,
            "present": present,
            "absent": absent,
            "pass": pass_count,
            "fail": fail_count,
            "suppli": supplie_count,
            "first_division": qs.filter(division="First Division").count(),
            "second_division": qs.filter(division="Second Division").count(),
            "third_division": qs.filter(division="Third Division").count(),
        }

        # ================= CLASS GROUPS =================

        CLASS_GROUPS = [
            ("IBTIDAIYA SAAL AWWAL", ["IBTIDAI SAAL AWWAL", "IBTIDAI_SAAL_AWWAL"]),
            ("IBTIDAIYA SAAL DOWM", ["IBTIDAI SAAL DOAM", "IBTIDAI_SAAL_DOAM"]),
            ("SANIYA SAAL AWWAL", ["SANVIYA SAAL AWWAL", "SANVIYA_SAAL_AWWAL"]),
            ("SANIYA SAAL DOWM", ["SANVIYA SAAL DOAM", "SANVIYA_SAAL_DOAM"]),
            ("ALIYA SAAL AWWAL", ["ALIYA SAAL AWWAL", "ALIYA_SAAL_AWWAL"]),
            ("ALIYA SAAL DOWM", ["ALIYA SAAL DOAM", "ALIYA_SAAL_DOAM"]),
        ]

        class_summary = []

        for title, values in CLASS_GROUPS:

            condition = Q()
            for value in values:
                condition |= Q(student_class__iexact=value)

            cqs = qs.filter(condition)

            total_cls = cqs.count()
            absent_cls = cqs.filter(grand_total=0).count()
            present_cls = total_cls - absent_cls

            class_summary.append({
                "title": title,
                "total": total_cls,
                "present": present_cls,
                "absent": absent_cls,
                "pass": cqs.filter(pass_q).count(),
                "fail": cqs.filter(fail_q).count(),
                "suppli": cqs.filter(suppli_q).count(),
                "first": cqs.filter(division="First Division").count(),
                "second": cqs.filter(division="Second Division").count(),
                "third": cqs.filter(division="Third Division").count(),
            })

        # ================= YEAR-WISE SUMMARY =================

        sessions = qs.values_list("session", flat=True).distinct().order_by("session")

        yearly_summary = []

        for year in sessions:

            yqs = qs.filter(session=year)

            total_y = yqs.count()
            absent_y = yqs.filter(grand_total=0).count()
            present_y = total_y - absent_y

            yearly_summary.append({
                "session": year,
                "total": total_y,
                "present": present_y,
                "absent": absent_y,
                "pass": yqs.filter(pass_q).count(),
                "fail": yqs.filter(fail_q).count(),
                "suppli": yqs.filter(suppli_q).count(),
                "first": yqs.filter(division="First Division").count(),
                "second": yqs.filter(division="Second Division").count(),
                "third": yqs.filter(division="Third Division").count(),
            })

        return Response({
            "overall": overall,
            "classes": class_summary,
            "yearly_summary": yearly_summary
        })
        
    @action(detail=False, methods=["get"], url_path="sessions")
    def sessions(self, request):

        qs = self.get_queryset()

        sessions = (
            qs.values_list("session", flat=True)
            .distinct()
            .order_by("-session")
        )

        return Response(list(sessions))

    def create(self, request, *args, **kwargs):
        print("\n========== STUDENT CREATE DEBUG ==========")
        print("RAW REQUEST DATA:")
        print(request.data)

        serializer = self.get_serializer(data=request.data)

        if not serializer.is_valid():
            print("\n❌ SERIALIZER ERRORS:")
            print(serializer.errors)
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            self.perform_create(serializer)
        except Exception as e:
            print("\n❌ SAVE EXCEPTION:")
            print(str(e))
            raise

        print("\n✅ STUDENT CREATED SUCCESSFULLY")
        return Response(serializer.data, status=status.HTTP_201_CREATED)
        

    @action(detail=False, methods=["get"], url_path="reports")
    def reports(self, request):

        report_type = request.query_params.get("type")
        session = request.query_params.get("session")
        student_class = request.query_params.get("student_class")
        value = request.query_params.get("value")

        state = request.query_params.get("state")
        city = request.query_params.get("city")
        center = request.query_params.get("center")

        if not report_type or not session:
            return Response(
                {"error": "type and session are required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # ================= BASE QUERY =================
        base_qs = self.get_queryset().select_related("center").filter(session=session)

        if student_class and student_class.upper() != "ALL":
            base_qs = base_qs.filter(student_class__iexact=student_class)

        # ✅ annotate BEFORE filtering
        qs = base_qs.annotate(
            admission_type=Case(
                When(is_admit_card_published=True, then=Value("ADMITTED")),
                When(is_admit_card_published=False, then=Value("NOT ADMITTED")),
                default=Value("UNKNOWN"),
                output_field=CharField(),
            )
        )

        # ================= COMMON FILTER =================
        if state:
            qs = qs.filter(center__state__iexact=state)

        if city:
            qs = qs.filter(center__city__iexact=city)

        if center:
            qs = qs.filter(center__center_id=center)

        # ================= REPORT FILTER =================
        if value:
            if report_type == "gender":
                qs = qs.filter(gender__iexact=value)

            elif report_type == "admission":
                qs = qs.filter(admission_type__iexact=value)

            elif report_type == "result":
                qs = qs.filter(result__iexact=value)

            elif report_type == "division":
                qs = qs.filter(division__iexact=value)

            elif report_type == "medium":
                qs = qs.filter(medium__iexact=value)

            elif report_type == "class":
                qs = qs.filter(student_class__iexact=value)

            elif report_type == "center":
                qs = qs.filter(center__center_id=value)

            elif report_type == "percentage":
                try:
                    min_p, max_p = map(float, value.split("-"))
                    qs = qs.filter(avg_percentage__gte=min_p, avg_percentage__lte=max_p)
                except:
                    pass

        # ================= SUMMARY =================
        summary = {}

        def build_summary(field):
            return qs.values(field).annotate(count=Count("id")).order_by()

        if report_type == "gender":
            summary = {
                (row["gender"] or "UNKNOWN"): row["count"]
                for row in build_summary("gender")
            }

        elif report_type == "result":
            summary = {
                (row["result"] or "UNKNOWN"): row["count"]
                for row in build_summary("result")
            }

        elif report_type == "division":
            summary = {
                (row["division"] or "UNKNOWN"): row["count"]
                for row in build_summary("division")
            }

        elif report_type == "medium":
            summary = {
                (row["medium"] or "UNKNOWN"): row["count"]
                for row in build_summary("medium")
            }

        elif report_type == "class":
            summary = {
                (row["student_class"] or "UNKNOWN"): row["count"]
                for row in build_summary("student_class")
            }

        elif report_type == "center":
            summary = {
                (row["center__center_id"] or "UNKNOWN"): row["count"]
                for row in qs.values("center__center_id")
                .annotate(count=Count("id"))
                .order_by()
            }

        elif report_type == "admission":
            summary = {
                (row["admission_type"] or "UNKNOWN"): row["count"]
                for row in build_summary("admission_type")
            }

        elif report_type == "percentage":
            summary = {
                "range": value,
                "students": qs.count(),
            }

        # ================= TOTAL =================
        total_count = qs.count()
        grand_total = base_qs.count()

        # ================= PAGINATION =================
        page = self.paginate_queryset(qs)

        if page is not None:
            serializer = ReportRowSerializer(page, many=True)

            paginated_response = self.get_paginated_response(serializer.data)

            # ✅ IMPORTANT: attach extra data properly
            paginated_response.data["summary"] = summary
            paginated_response.data["total"] = total_count
            paginated_response.data["grand_total"] = grand_total
            paginated_response.data["report_type"] = report_type

            return paginated_response

        # ================= NON PAGINATED =================
        serializer = ReportRowSerializer(qs, many=True)

        return Response({
            "results": serializer.data,
            "summary": summary,
            "total": total_count,
            "grand_total": grand_total,
            "report_type": report_type,
        })
                
                    
            


    
    # ================= LIST & CREATE OVERRIDES =================
    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    
    @action(detail=True, methods=["get"], url_path="download-official-marksheet")
    def download_official_marksheet(self, request, pk=None):
        student = self.get_object()

        buffer = generate_official_marksheet(student)
        response = HttpResponse(buffer, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="Marksheet_{student.roll_no}.pdf"'
        return response


class StudentResultView(APIView):
    """
    Get a student's published result by roll_no + center_code
    """

    def get(self, request):
        roll_no = request.query_params.get("roll_no")
        center_code = request.query_params.get("center_code")

        if not roll_no or not center_code:
            return Response(
                {"message": "Roll No and Center Code required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # ✅ Clean input (VERY IMPORTANT)
        roll_no = roll_no.strip()
        center_code = center_code.strip()

        try:
            student = Student.objects.select_related("center").get(
                roll_no=roll_no,
                center__center_id=center_code,
                is_published=True
            )

        except Student.DoesNotExist:
            return Response(
                {"message": "Result not published yet or invalid details"},
                status=status.HTTP_404_NOT_FOUND
            )

        except Student.MultipleObjectsReturned:
            return Response(
                {"message": "Duplicate records found. Contact admin."},
                status=status.HTTP_400_BAD_REQUEST
            )

        except Exception as e:
            return Response(
                {"message": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        serializer = StudentResultSerializer(student)
        return Response(serializer.data)


class StudentAdmitCardView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        center_id = request.data.get("center_id")
        roll_no = request.data.get("roll_no")
        session = request.data.get("session")

        # -------------------------
        # Validate required fields
        # -------------------------
        if not center_id or not session:
            return Response(
                {
                    "error": "Center ID and Session are required."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # =====================================================
        # SINGLE ADMIT CARD
        # =====================================================
        if roll_no:

            student = Student.objects.filter(
                center__center_id=center_id,
                roll_no=roll_no,
                session=session,
                is_admit_card_published=True,
            ).first()

            if not student:
                return Response(
                    {
                        "error": "Admit card not found or not published."
                    },
                    status=status.HTTP_404_NOT_FOUND,
                )

            serializer = AdmitCardSerializer(student)

            return Response(
                {
                    "type": "single",
                    "data": serializer.data,
                },
                status=status.HTTP_200_OK,
            )

        # =====================================================
        # BULK ADMIT CARDS
        # =====================================================
        students = Student.objects.filter(
            center__center_id=center_id,
            session=session,
            is_admit_card_published=True,
        ).order_by("roll_no")

        if not students.exists():
            return Response(
                {
                    "error": "No published admit cards found for this center."
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = AdmitCardSerializer(students, many=True)

        return Response(
            {
                "type": "bulk",
                "total_students": students.count(),
                "data": serializer.data,
            },
            status=status.HTTP_200_OK,
        )



class PrintLifafa(APIView):
    def get(self, request, roll_no):
        student = Student.objects.filter(roll_no=roll_no).first()
        if not student:
            return Response({"error": "Student not found"}, status=404)

        return Response(LifafaSerializer(student).data)




class PrintMarksheet(APIView):

    """
    Single, multiple and all-class marksheet printing.

    Single:
    ?mode=single&center_id=16&student_class=ALIYA SAAL AWWAL&session=2026&roll_no=123

    Multiple:
    ?mode=multiple&center_id=16&student_class=ALIYA SAAL AWWAL&session=2026

    All Classes:
    ?mode=all_classes&center_id=16&session=2026
    """

    # ---------------------------------
    # FIXED CLASS PRINTING ORDER
    # ---------------------------------

    CLASS_ORDER = [
        "IBTIDAI SAAL AWWAL",
        "IBTIDAI SAAL DOAM",
        "SANVIYA SAAL AWWAL",
        "SANVIYA SAAL DOAM",
        "ALIYA SAAL AWWAL",
        "ALIYA SAAL DOAM",
    ]

    # ---------------------------------
    # NORMALIZE CLASS NAME
    # ---------------------------------

    def normalize_class(self, class_name):

        return (
            str(class_name or "")
            .replace("_", " ")
            .strip()
            .upper()
        )

    # ---------------------------------
    # GET REQUEST
    # ---------------------------------

    def get(self, request):

        print("\n===== PRINT MARKSHEET DEBUG START =====")

        user = request.user

        mode = request.query_params.get(
            "mode", "single"
        ).strip().lower()

        center_id = request.query_params.get(
            "center_id", ""
        ).strip()

        student_class = request.query_params.get(
            "student_class", ""
        ).strip()

        session = request.query_params.get(
            "session", ""
        ).strip()

        roll_no = request.query_params.get(
            "roll_no", ""
        ).strip()

        print("User:", user)
        print("Role:", getattr(user, "role", None))
        print("Mode:", mode)
        print("Center:", center_id)
        print("Class:", student_class)
        print("Session:", session)
        print("Roll:", roll_no)

        # ---------------------------------
        # VALIDATION
        # ---------------------------------

        allowed_modes = [
            "single",
            "multiple",
            "all_classes"
        ]

        if mode not in allowed_modes:

            return Response(
                {"error": "Invalid printing mode."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not center_id or not session:

            return Response(
                {
                    "error": "Center code and session are required."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        if mode in ["single", "multiple"] and not student_class:

            return Response(
                {"error": "Please select a student class."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if mode == "single" and not roll_no:

            return Response(
                {"error": "Roll number is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # ---------------------------------
        # BASE QUERYSET
        # ---------------------------------

        qs = Student.objects.select_related(
            "center"
        ).all()

        # ---------------------------------
        # PERMISSIONS
        # ---------------------------------

        role = getattr(user, "role", None)

        if role not in ["admin", "staff"]:

            qs = qs.filter(
                is_published=True
            )

        # ---------------------------------
        # COMMON FILTERS
        # ---------------------------------

        qs = qs.filter(
            center__center_id__iexact=center_id,
            session__iexact=session
        )

        # ---------------------------------
        # CLASS FILTER
        # ---------------------------------

        if mode in ["single", "multiple"]:

            qs = qs.filter(
                student_class__iexact=student_class
            )

        # ---------------------------------
        # MULTIPLE / ALL CLASSES:
        # ONLY STUDENTS WITH MARKS >= 1
        # ---------------------------------

        if mode in ["multiple", "all_classes"]:

            qs = qs.filter(
                Q(paper1__gte=1) |
                Q(paper2__gte=1) |
                Q(paper3__gte=1) |
                Q(paper4__gte=1)
            )

        # ---------------------------------
        # SINGLE PRINT
        # ---------------------------------

        if mode == "single":

            student = qs.filter(
                roll_no__iexact=roll_no
            ).first()

            if not student:

                return Response(
                    {
                        "error": "Marksheet not found or not published."
                    },
                    status=status.HTTP_404_NOT_FOUND
                )

            serializer = MarksheetSerializer(student)

            data = serializer.data

            if student.result == "Supply":

                data["result"] = "Fail"

            data["marks"] = self.get_marks(student)

            print(
                "Single student:",
                student.student_name
            )

            return Response(
                data,
                status=status.HTTP_200_OK
            )

        # ---------------------------------
        # MULTIPLE / ALL CLASSES
        # ---------------------------------

        class_order_map = {
            self.normalize_class(class_name): index
            for index, class_name in enumerate(self.CLASS_ORDER)
        }

        students = list(
            qs.order_by("roll_no")
        )

        # ---------------------------------
        # FIXED CLASS-WISE ORDER
        # ---------------------------------

        if mode == "all_classes":

            students.sort(
                key=lambda student: (
                    class_order_map.get(
                        self.normalize_class(
                            student.student_class
                        ),
                        999
                    ),
                    str(student.roll_no or "").zfill(20)
                )
            )

        # ---------------------------------
        # CHECK STUDENTS
        # ---------------------------------

        if not students:

            return Response(
                {
                    "error": "No students found with marks >= 1 for selected center, session and class."
                    if mode == "multiple"
                    else "No students found with marks >= 1 for selected center and session."
                },
                status=status.HTTP_404_NOT_FOUND
            )

        # ---------------------------------
        # SERIALIZATION
        # ---------------------------------

        serializer = MarksheetSerializer(
            students,
            many=True
        )

        results = []

        for student, student_data in zip(
            students,
            serializer.data
        ):

            if student.result == "Supply":

                student_data["result"] = "Fail"

            student_data["marks"] = self.get_marks(student)

            results.append(student_data)

        print("Total marksheets:", len(results))

        print("===== PRINT MARKSHEET DEBUG END =====")

        # ---------------------------------
        # FINAL RESPONSE
        # ---------------------------------

        return Response(
            {
                "mode": mode,
                "count": len(results),
                "results": results
            },
            status=status.HTTP_200_OK
        )

    # ---------------------------------
    # MARKS ARRAY
    # ---------------------------------

    def get_marks(self, student):

        marks = []

        papers = [
            student.paper1,
            student.paper2,
            student.paper3,
            student.paper4
        ]

        for i, paper in enumerate(papers, start=1):

            marks.append({
                "subject": f"Paper {i}",
                "max_marks": 100,
                "min_marks": 40,
                "marks": paper if paper is not None else 0
            })

        return marks



class MeritList(APIView):

    serializer_class = MeritListSerializer
    pagination_class = MeritPagination

    def get(self, request):

        # =====================================================
        # FILTER PARAMETERS
        # =====================================================

        session = (
            request.query_params.get("session", "")
            .strip()
        )

        student_class = (
            request.query_params.get("student_class", "")
            .strip()
        )

        search = (
            request.query_params.get("search", "")
            .strip()
        )

        # =====================================================
        # CURRENT / PREVIOUS YEAR
        # =====================================================

        if session:
            current_year = session
        else:
            current_year = str(datetime.now().year)

        try:
            previous_year = str(int(current_year) - 1)
        except ValueError:
            return Response(
                {"detail": "Invalid session."},
                status=400
            )

        # =====================================================
        # CLASS ORDER
        # =====================================================

        class_order = {
            "IBTIDAI SAAL AWWAL": 1,
            "IBTIDAI SAAL DOAM": 2,
            "SANVIYA SAAL AWWAL": 3,
            "SANVIYA SAAL DOAM": 4,
            "ALIYA SAAL AWWAL": 5,
            "ALIYA SAAL DOAM": 6,
        }

        # =====================================================
        # BASE QUERYSET
        # CURRENT SESSION STUDENTS ONLY
        # =====================================================

        current_students = (
            Student.objects
            .select_related("center")
            .filter(session=current_year)
            .annotate(
                normalized_student_class=Trim(
                    Replace(
                        Upper("student_class"),
                        Value("_"),
                        Value(" "),
                    )
                )
            )
        )

        # =====================================================
        # CLASS FILTER
        # SPACE / UNDERSCORE COMPATIBILITY
        # =====================================================

        if student_class and student_class.upper() != "ALL":

            normalized_class = (
                student_class
                .replace("_", " ")
                .strip()
                .upper()
            )

            current_students = current_students.filter(
                normalized_student_class=normalized_class
            )

        # =====================================================
        # SEARCH FILTER
        # =====================================================

        if search:

            words = search.split()

            for word in words:

                current_students = current_students.filter(

                    Q(student_id__iexact=word)
                    | Q(enroll_no__iexact=word)
                    | Q(roll_no__iexact=word)
                    | Q(student_name__icontains=word)
                    | Q(student_class__icontains=word)
                    | Q(father_husband_name__icontains=word)
                    | Q(gender__icontains=word)
                    | Q(medium__icontains=word)
                    | Q(city__icontains=word)
                    | Q(place__icontains=word)
                    | Q(session__iexact=word)
                    | Q(center__center_name__icontains=word)
                    | Q(center__center_id__icontains=word)
                    | Q(phone_no__icontains=word)
                )

        # =====================================================
        # NO CURRENT STUDENTS
        # =====================================================

        if not current_students.exists():

            paginator = self.pagination_class()

            page = paginator.paginate_queryset(
                [],
                request,
                view=self
            )

            return paginator.get_paginated_response([])

        # =====================================================
        # CURRENT STUDENT IDS
        # =====================================================

        student_ids = list(
            current_students.values_list(
                "student_id",
                flat=True
            )
        )

        # =====================================================
        # FETCH CURRENT + PREVIOUS YEAR RECORDS
        # =====================================================

        qs = (
            Student.objects
            .select_related("center")
            .filter(
                student_id__in=student_ids,
                session__in=[
                    previous_year,
                    current_year,
                ]
            )
            .order_by(
                "student_id",
                "session",
            )
        )

        # =====================================================
        # BUILD RESULT MAP
        # =====================================================

        results_map = {}

        for student in qs:

            key = student.student_id

            # -------------------------------------------------
            # CREATE STUDENT ENTRY
            # -------------------------------------------------

            if key not in results_map:

                normalized_class = (
                    str(student.student_class or "")
                    .replace("_", " ")
                    .strip()
                    .upper()
                )

                results_map[key] = {

                    "id": student.id,

                    "student_id": student.student_id,

                    "roll_no": student.roll_no,

                    "enroll_no": student.enroll_no,

                    "student_name": student.student_name,

                    "gender": student.gender,

                    "father_husband_name":
                        student.father_husband_name,

                    "student_class": student.student_class,

                    "session": current_year,

                    "medium": student.medium,

                    "phone_no": student.phone_no,

                    "center_id": (
                        student.center.center_id
                        if student.center else ""
                    ),

                    "center_name": (
                        student.center.center_name
                        if student.center else ""
                    ),

                    "city": student.city,

                    # Merit fields
                    "previous": 0,

                    "current": 0,

                    "two_year_total": 0,

                    "rank": 0,

                    # Internal class ordering
                    "_class_order": class_order.get(
                        normalized_class,
                        7
                    ),
                }

            # -------------------------------------------------
            # CALCULATE MARK TOTAL
            # -------------------------------------------------

            total = sum([
                student.paper1 or 0,
                student.paper2 or 0,
                student.paper3 or 0,
                student.paper4 or 0,
            ])

            # -------------------------------------------------
            # PREVIOUS YEAR
            # -------------------------------------------------

            if str(student.session) == previous_year:

                results_map[key]["previous"] += total

            # -------------------------------------------------
            # CURRENT YEAR
            # -------------------------------------------------

            elif str(student.session) == current_year:

                results_map[key]["current"] += total

                # Always use current-year student information.
                results_map[key].update({

                    "id": student.id,

                    "student_id": student.student_id,

                    "roll_no": student.roll_no,

                    "enroll_no": student.enroll_no,

                    "student_name": student.student_name,

                    "gender": student.gender,

                    "father_husband_name":
                        student.father_husband_name,

                    "student_class": student.student_class,

                    "session": student.session,

                    "medium": student.medium,

                    "phone_no": student.phone_no,

                    "center_id": (
                        student.center.center_id
                        if student.center else ""
                    ),

                    "center_name": (
                        student.center.center_name
                        if student.center else ""
                    ),

                    "city": student.city,

                })

        # =====================================================
        # FINAL RESULTS
        # =====================================================

        results = []

        for data in results_map.values():

            data["two_year_total"] = (
                data["previous"] + data["current"]
            )

            # Normalize class ordering using current class.
            normalized_class = (
                str(data["student_class"] or "")
                .replace("_", " ")
                .strip()
                .upper()
            )

            data["_class_order"] = class_order.get(
                normalized_class,
                7
            )

            results.append(data)

        # =====================================================
        # CLASS-WISE SORTING
        #
        # First: class order
        # Second: two-year total (highest first)
        # Third: student name
        # =====================================================

        results.sort(
            key=lambda item: (
                item["_class_order"],
                -item["two_year_total"],
                str(item["student_name"] or "").lower(),
            )
        )

        # =====================================================
        # CLASS-WISE RANKING
        #
        # Ranking restarts for every class.
        #
        # Example:
        #
        # IBTIDAI AWWAL:
        # 800 -> Rank 1
        # 800 -> Rank 1
        # 750 -> Rank 3
        #
        # IBTIDAI DOAM:
        # 900 -> Rank 1
        # 850 -> Rank 2
        # =====================================================

        previous_class = None
        last_score = None
        rank = 0

        for index, item in enumerate(results):

            current_class_order = item["_class_order"]
            current_score = item["two_year_total"]

            # Reset ranking when class changes.
            if current_class_order != previous_class:

                rank = 1
                last_score = current_score
                previous_class = current_class_order

            else:

                if current_score != last_score:

                    rank = (
                        index
                        - next(
                            (
                                i for i in range(index - 1, -1, -1)
                                if results[i]["_class_order"]
                                != current_class_order
                            ),
                            index - 1
                        )
                    )

                    # Competition ranking within the class.
                    same_class_start = index

                    while (
                        same_class_start > 0
                        and results[same_class_start - 1]["_class_order"]
                        == current_class_order
                    ):
                        same_class_start -= 1

                    rank = index - same_class_start + 1

                    # Find the first position with this score.
                    for previous_index in range(
                        same_class_start,
                        index
                    ):
                        if (
                            results[previous_index]["two_year_total"]
                            == current_score
                        ):
                            rank = (
                                previous_index
                                - same_class_start
                                + 1
                            )
                            break

                    last_score = current_score

            item["rank"] = rank

        # =====================================================
        # REMOVE INTERNAL FIELD
        # =====================================================

        for item in results:
            item.pop("_class_order", None)

        # =====================================================
        # PAGINATION
        # =====================================================

        paginator = self.pagination_class()

        page = paginator.paginate_queryset(
            results,
            request,
            view=self
        )

        if page is not None:

            serializer = self.serializer_class(
                page,
                many=True
            )

            return paginator.get_paginated_response(
                serializer.data
            )

        # =====================================================
        # NON-PAGINATED RESPONSE
        # =====================================================

        serializer = self.serializer_class(
            results,
            many=True
        )

        return Response(serializer.data)
