
# Django ORM & DB utilities
from django.db.models import Q, F, Count, Case, When, Value, CharField, Max
from django.db.models.functions import Coalesce
from django.db import transaction
from .pagination import StudentReportPagination
from .serializers import ReportRowSerializer

# DRF imports
from rest_framework import viewsets, filters, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.exceptions import ValidationError
from rest_framework.pagination import PageNumberPagination

# Django Filter
from django_filters.rest_framework import DjangoFilterBackend

# Utilities
from datetime import datetime
import re
from num2words import num2words

# Local app imports
from .models import Student
from .serializers import (
    StudentSerializer,
    StudentResultSerializer,
    AdmitCardSerializer,
    MarksheetSerializer,
    MeritListSerializer,
    LifafaSerializer
)
from .pagination import MeritPagination, StandardResultsSetPagination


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


# class StudentViewSet(viewsets.ModelViewSet):
#     queryset = Student.objects.select_related("center").all()
#     serializer_class = StudentSerializer
#     pagination_class = StandardResultsSetPagination
#     filter_backends = [DjangoFilterBackend, filters.SearchFilter]
#     filterset_fields = ['session', 'student_class']
#     search_fields = [
#         'student_name', 'student_id', 'roll_no', 'enroll_no', 
#         'father_husband_name', 'student_class', 'session',
#         'medium', 'city', 'place', 'center__center_name'
#     ]

#     # ================= GET QUERYSET =================
#     def get_queryset(self):
#         # ⚡ Prevent swagger from crashing
#         if getattr(self, 'swagger_fake_view', False):
#             return Student.objects.none()

#         user = self.request.user

#         # ⚡ Anonymous users return empty
#         if not user.is_authenticated:
#             return Student.objects.none()

#         # Base queryset
#         # queryset = Student.objects.all().order_by("id")
#         queryset = Student.objects.select_related("center").all().order_by("id")

#         # 🔒 Staff restriction
#         if getattr(user, "role", None) == "staff":
#             center = getattr(user, "center", None)
#             if not center:
#                 return Student.objects.none()
#             queryset = queryset.filter(center=center)
        


#         # Query param filters
#         session = self.request.query_params.get("session")
#         student_class = self.request.query_params.get("student_class")
#         center_id = self.request.query_params.get("center_id")
#         search = self.request.query_params.get("search")
#         student_id = self.request.query_params.get("student_id")
#         global_search = self.request.query_params.get("global")
        
#         # ================= EXACT STUDENT ID FILTER =================
#         if student_id:
#             queryset = queryset.filter(
#                 student_id__iexact=student_id.strip()
#             )

    
        
#         # ================= GLOBAL SEARCH BLOCK =================
#         if search and global_search:
#             search = search.strip()

#             words = search.split()

#             for word in words:
#                 queryset = queryset.filter(
#                     Q(student_id__iexact=word) |
#                     Q(enroll_no__iexact=word) |
#                     Q(roll_no__iexact=word) |
#                     Q(student_name__icontains=word) |
#                     Q(student_class__icontains=word) |
#                     Q(father_husband_name__icontains=word) |
#                     Q(gender__icontains=word) |
#                     Q(medium__icontains=word) |
#                     Q(city__icontains=word) |
#                     Q(place__icontains=word) |
#                     Q(session__iexact=word) |
#                     Q(center__center_name__icontains=word) |
#                     Q(center__center_id__icontains=word) |
#                     Q(phone_no__icontains=word)
#                 )

#             return queryset.order_by("-session")
                    
#         if session:
#             queryset = queryset.filter(session=session)
            
#         if center_id and center_id != "ALL":
#             queryset = queryset.filter(center__center_id=center_id)

        
#         if student_class and student_class != "ALL":
#             normalized_space = student_class.replace("_", " ").upper()
#             normalized_underscore = student_class.replace(" ", "_").upper()

#             queryset = queryset.filter(
#                 Q(student_class__iexact=normalized_space) |
#                 Q(student_class__iexact=normalized_underscore)
#             )

    
#         if search:
#             search = search.strip()

#             # 🔥 First try full phrase match
#             full_match = queryset.filter(
#                 Q(student_name__icontains=search)
#             )

#             if full_match.exists():
#                 return full_match.order_by("-id")

#             words = search.strip().split()
            
#             for word in words:
#                 queryset = queryset.filter(
#                     Q(student_name__icontains=word)
#                     | Q(student_id__iexact=word)
#                     | Q(roll_no__iexact=word)
#                     | Q(enroll_no__icontains=word)
#                     | Q(father_husband_name__icontains=word)
#                     | Q(student_class__icontains=word)
#                     | Q(session__iexact=word)
#                     | Q(medium__icontains=word)
#                     | Q(city__icontains=word)
#                     | Q(place__icontains=word)
#                     | Q(center__center_name__icontains=word)
#                     | Q(center__center_id__icontains=word)
#                     | Q(gender__iexact=word)
#                     | Q(phone_no__icontains=word)
#                     | Q(result__icontains=word)
#                     | Q(grand_total__icontains=word)
#                     | Q(division__icontains=word)
#                     | Q(avg_percentage__icontains=word)
#                 )
                
#         return queryset.order_by("-id")
    
# from django.db.models import Q
# from rest_framework import viewsets, filters
# from django_filters.rest_framework import DjangoFilterBackend

# class StudentViewSet(viewsets.ModelViewSet):

#     queryset = Student.objects.select_related("center").all()
#     serializer_class = StudentSerializer
#     pagination_class = StandardResultsSetPagination

#     filter_backends = [
#         DjangoFilterBackend,
#         filters.SearchFilter,
#     ]

#     filterset_fields = [
#         "session",
#         "student_class",
#     ]

#     search_fields = [
#         "student_name",
#         "student_id",
#         "roll_no",
#         "enroll_no",
#         "father_husband_name",
#         "student_class",
#         "session",
#         "medium",
#         "city",
#         "place",
#         "center__center_name",
#     ]

#     def get_queryset(self):

#         # =================================================
#         # SWAGGER
#         # =================================================
#         if getattr(self, "swagger_fake_view", False):
#             return Student.objects.none()

#         # =================================================
#         # USER
#         # =================================================
#         user = self.request.user

#         if not user.is_authenticated:
#             return Student.objects.none()

#         # =================================================
#         # BASE QUERYSET
#         # =================================================
#         queryset = (
#             Student.objects
#             .select_related("center")
#             .all()
#         )

#         # =================================================
#         # STAFF RESTRICTION
#         # =================================================
#         if getattr(user, "role", None) == "staff":

#             center = getattr(user, "center", None)

#             if not center:
#                 return Student.objects.none()

#             queryset = queryset.filter(
#                 center=center
#             )

#         # =================================================
#         # QUERY PARAMETERS
#         # =================================================
#         session = self.request.query_params.get(
#             "session"
#         )

#         student_class = self.request.query_params.get(
#             "student_class"
#         )

#         center_id = self.request.query_params.get(
#             "center_id"
#         )

#         search = self.request.query_params.get(
#             "search"
#         )

#         student_id = self.request.query_params.get(
#             "student_id"
#         )

#         # =================================================
#         # EXACT STUDENT ID
#         # =================================================
#         if student_id:

#             student_id = student_id.strip()

#             if student_id:

#                 queryset = queryset.filter(
#                     student_id__iexact=student_id
#                 )

#         # =================================================
#         # SESSION FILTER
#         # =================================================
#         if session:

#             session = session.strip()

#             if session and session != "ALL":

#                 queryset = queryset.filter(
#                     session__iexact=session
#                 )

#         # =================================================
#         # CENTER FILTER
#         # =================================================
#         if center_id:

#             center_id = center_id.strip()

#             if center_id and center_id != "ALL":

#                 queryset = queryset.filter(
#                     center__center_id__iexact=center_id
#                 )

#         # =================================================
#         # CLASS FILTER
#         # =================================================
#         if student_class:

#             student_class = student_class.strip()

#             if student_class and student_class != "ALL":

#                 # Support both:
#                 #
#                 # IBTIDAI SAAL AWWAL
#                 #
#                 # and
#                 #
#                 # IBTIDAI_SAAL_AWWAL
#                 #
#                 normalized_space = (
#                     student_class
#                     .replace("_", " ")
#                     .strip()
#                     .upper()
#                 )

#                 normalized_underscore = (
#                     student_class
#                     .replace(" ", "_")
#                     .strip()
#                     .upper()
#                 )

#                 queryset = queryset.filter(
#                     Q(
#                         student_class__iexact=
#                         normalized_space
#                     )
#                     |
#                     Q(
#                         student_class__iexact=
#                         normalized_underscore
#                     )
#                 )

#         # =================================================
#         # GLOBAL SEARCH
#         # =================================================
#         if search:

#             search = search.strip()

#             if search:

#                 words = search.split()

#                 # -----------------------------------------
#                 # IMPORTANT
#                 #
#                 # Each word must match AT LEAST ONE FIELD.
#                 #
#                 # Example:
#                 #
#                 # "ahmad 2026"
#                 #
#                 # Word 1:
#                 # ahmad -> student_name
#                 #
#                 # Word 2:
#                 # 2026 -> session
#                 #
#                 # Result:
#                 # students matching BOTH conditions.
#                 # -----------------------------------------

#                 for word in words:

#                     word = word.strip()

#                     if not word:
#                         continue

#                     queryset = queryset.filter(

#                         Q(
#                             student_name__icontains=word
#                         )

#                         |

#                         Q(
#                             student_id__iexact=word
#                         )

#                         |

#                         Q(
#                             roll_no__iexact=word
#                         )

#                         |

#                         Q(
#                             enroll_no__icontains=word
#                         )

#                         |

#                         Q(
#                             father_husband_name__icontains=word
#                         )

#                         |

#                         Q(
#                             student_class__icontains=word
#                         )

#                         |

#                         Q(
#                             session__iexact=word
#                         )

#                         |

#                         Q(
#                             medium__icontains=word
#                         )

#                         |

#                         Q(
#                             city__icontains=word
#                         )

#                         |

#                         Q(
#                             place__icontains=word
#                         )

#                         |

#                         Q(
#                             center__center_name__icontains=word
#                         )

#                         |

#                         Q(
#                             center__center_id__icontains=word
#                         )

#                         |

#                         Q(
#                             gender__iexact=word
#                         )

#                         |

#                         Q(
#                             phone_no__icontains=word
#                         )

#                         |

#                         Q(
#                             result__icontains=word
#                         )

#                         |

#                         Q(
#                             division__icontains=word
#                         )

#                         |

#                         Q(
#                             grand_total__icontains=word
#                         )

#                         |

#                         Q(
#                             avg_percentage__icontains=word
#                         )
#                     )

#         # =================================================
#         # FINAL ORDER
#         # =================================================
#         return queryset.order_by("-id")


# from django.db.models import Q
# from rest_framework import viewsets
# from django_filters.rest_framework import DjangoFilterBackend


# class StudentViewSet(viewsets.ModelViewSet):

#     queryset = Student.objects.select_related("center").all()

#     serializer_class = StudentSerializer

#     pagination_class = StandardResultsSetPagination

#     # We handle search manually.
#     # Do not use DRF SearchFilter for this.
#     filter_backends = [
#         DjangoFilterBackend,
#     ]

#     filterset_fields = [
#         "session",
#         "student_class",
#     ]

#     # =========================================================
#     # GET QUERYSET
#     # =========================================================

#     def get_queryset(self):

#         # =====================================================
#         # SWAGGER
#         # =====================================================

#         if getattr(self, "swagger_fake_view", False):
#             return Student.objects.none()

#         # =====================================================
#         # USER
#         # =====================================================

#         user = self.request.user

#         if not user.is_authenticated:
#             return Student.objects.none()

#         # =====================================================
#         # BASE QUERYSET
#         # =====================================================

#         queryset = (
#             Student.objects
#             .select_related("center")
#             .all()
#         )

#         # =====================================================
#         # STAFF RESTRICTION
#         # =====================================================

#         if getattr(user, "role", None) == "staff":

#             center = getattr(user, "center", None)

#             if not center:
#                 return Student.objects.none()

#             queryset = queryset.filter(
#                 center=center
#             )

#         # =====================================================
#         # QUERY PARAMETERS
#         # =====================================================

#         session = self.request.query_params.get(
#             "session"
#         )

#         student_class = self.request.query_params.get(
#             "student_class"
#         )

#         center_id = self.request.query_params.get(
#             "center_id"
#         )

#         search = self.request.query_params.get(
#             "search"
#         )

#         student_id = self.request.query_params.get(
#             "student_id"
#         )

#         # =====================================================
#         # CLEAN VALUES
#         # =====================================================

#         session = session.strip() if session else ""

#         student_class = (
#             student_class.strip()
#             if student_class
#             else ""
#         )

#         center_id = (
#             center_id.strip()
#             if center_id
#             else ""
#         )

#         search = (
#             search.strip()
#             if search
#             else ""
#         )

#         student_id = (
#             student_id.strip()
#             if student_id
#             else ""
#         )

#         # =====================================================
#         # EXACT STUDENT ID
#         # =====================================================

#         if student_id:

#             queryset = queryset.filter(
#                 student_id__iexact=student_id
#             )

#         # =====================================================
#         # CLASS FILTER
#         # =====================================================
#         #
#         # CLASS MUST WORK WITH GLOBAL SEARCH.
#         #
#         # Example:
#         #
#         # search = ahmad
#         # class = IBTIDAI SAAL AWWAL
#         #
#         # Result:
#         #
#         # All Ahmad from ALL sessions
#         # BUT only IBTIDAI SAAL AWWAL.
#         #
#         # =====================================================

#         class_is_selected = (
#             student_class
#             and student_class.upper() != "ALL"
#         )

#         if class_is_selected:

#             normalized_space = (
#                 student_class
#                 .replace("_", " ")
#                 .strip()
#                 .upper()
#             )

#             normalized_underscore = (
#                 student_class
#                 .replace(" ", "_")
#                 .strip()
#                 .upper()
#             )

#             queryset = queryset.filter(
#                 Q(
#                     student_class__iexact=
#                     normalized_space
#                 )
#                 |
#                 Q(
#                     student_class__iexact=
#                     normalized_underscore
#                 )
#             )

#         # =====================================================
#         # CENTER FILTER
#         # =====================================================
#         #
#         # Center also works together with global search.
#         #
#         # =====================================================

#         if center_id and center_id.upper() != "ALL":

#             queryset = queryset.filter(
#                 center__center_id__iexact=center_id
#             )

#         # =====================================================
#         # GLOBAL SEARCH
#         # =====================================================
#         #
#         # IMPORTANT:
#         #
#         # When search exists:
#         #
#         # SESSION IS NOT APPLIED.
#         #
#         # CLASS IS ALREADY APPLIED ABOVE.
#         #
#         # CENTER IS ALREADY APPLIED ABOVE.
#         #
#         # Therefore:
#         #
#         # search=ahmad
#         # class=IBTIDAI_SAAL_AWWAL
#         #
#         # searches ALL SESSIONS inside that class.
#         #
#         # =====================================================

#         if search:

#             words = search.split()

#             for word in words:

#                 word = word.strip()

#                 if not word:
#                     continue

#                 queryset = queryset.filter(

#                     Q(
#                         student_id__iexact=word
#                     )

#                     |

#                     Q(
#                         roll_no__iexact=word
#                     )

#                     |

#                     Q(
#                         enroll_no__iexact=word
#                     )

#                     |

#                     Q(
#                         student_name__icontains=word
#                     )

#                     |

#                     Q(
#                         father_husband_name__icontains=word
#                     )

#                     |

#                     Q(
#                         student_class__icontains=word
#                     )

#                     |

#                     Q(
#                         session__icontains=word
#                     )

#                     |

#                     Q(
#                         medium__icontains=word
#                     )

#                     |

#                     Q(
#                         city__icontains=word
#                     )

#                     |

#                     Q(
#                         place__icontains=word
#                     )

#                     |

#                     Q(
#                         center__center_name__icontains=word
#                     )

#                     |

#                     Q(
#                         center__center_id__icontains=word
#                     )

#                     |

#                     Q(
#                         gender__icontains=word
#                     )

#                     |

#                     Q(
#                         phone_no__icontains=word
#                     )

#                     |

#                     Q(
#                         result__icontains=word
#                     )

#                     |

#                     Q(
#                         grand_total__icontains=word
#                     )

#                     |

#                     Q(
#                         division__icontains=word
#                     )

#                     |

#                     Q(
#                         avg_percentage__icontains=word
#                     )
#                 )

#             # =================================================
#             # IMPORTANT
#             # =================================================
#             #
#             # DO NOT APPLY SESSION HERE.
#             #
#             # Search is global across sessions.
#             #
#             return queryset.order_by("-id")

#         # =====================================================
#         # NORMAL SESSION FILTER
#         # =====================================================
#         #
#         # Session is used ONLY when there is no search.
#         #
#         # =====================================================

#         if session and session.upper() != "ALL":

#             queryset = queryset.filter(
#                 session__iexact=session
#             )

#         # =====================================================
#         # FINAL
#         # =====================================================

#         return queryset.order_by("-id")
    
    
    
    
    
# from django.db.models import Q

# from rest_framework import viewsets, filters
# from django_filters.rest_framework import DjangoFilterBackend

# from .models import Student
# from .serializers import StudentSerializer


# class StudentViewSet(viewsets.ModelViewSet):

#     queryset = (
#         Student.objects
#         .select_related("center")
#         .all()
#     )

#     serializer_class = StudentSerializer

#     pagination_class = StandardResultsSetPagination

#     filter_backends = [
#         DjangoFilterBackend,
#         filters.SearchFilter,
#     ]

#     filterset_fields = [
#         "session",
#         "student_class",
#     ]

#     search_fields = [
#         "student_name",
#         "student_id",
#         "roll_no",
#         "enroll_no",
#         "father_husband_name",
#         "student_class",
#         "session",
#         "medium",
#         "city",
#         "place",
#         "center__center_name",
#     ]

#     # ============================================================
#     # GET QUERYSET
#     # ============================================================

#     def get_queryset(self):

#         # --------------------------------------------------------
#         # Swagger
#         # --------------------------------------------------------

#         if getattr(
#             self,
#             "swagger_fake_view",
#             False
#         ):

#             return Student.objects.none()

#         user = self.request.user

#         # --------------------------------------------------------
#         # Anonymous users
#         # --------------------------------------------------------

#         if not user.is_authenticated:

#             return Student.objects.none()

#         # --------------------------------------------------------
#         # Base queryset
#         # --------------------------------------------------------

#         queryset = (
#             Student.objects
#             .select_related("center")
#             .all()
#             .order_by("-id")
#         )

#         # --------------------------------------------------------
#         # Staff restriction
#         # --------------------------------------------------------

#         if getattr(
#             user,
#             "role",
#             None
#         ) == "staff":

#             center = getattr(
#                 user,
#                 "center",
#                 None
#             )

#             if not center:

#                 return Student.objects.none()

#             queryset = queryset.filter(
#                 center=center
#             )

#         # ========================================================
#         # QUERY PARAMETERS
#         # ========================================================

#         session = self.request.query_params.get(
#             "session"
#         )

#         student_class = (
#             self.request.query_params.get(
#                 "student_class"
#             )
#         )

#         center_id = (
#             self.request.query_params.get(
#                 "center_id"
#             )
#         )

#         search = (
#             self.request.query_params.get(
#                 "search"
#             )
#         )

#         student_id = (
#             self.request.query_params.get(
#                 "student_id"
#             )
#         )

#         global_search = (
#             self.request.query_params.get(
#                 "global"
#             )
#         )

#         # ========================================================
#         # EXACT STUDENT ID
#         # ========================================================

#         if student_id:

#             queryset = queryset.filter(
#                 student_id__iexact=student_id.strip()
#             )

#         # ========================================================
#         # SESSION
#         # ========================================================

#         if session:

#             queryset = queryset.filter(
#                 session=session
#             )

#         # ========================================================
#         # CENTER
#         # ========================================================

#         if (
#             center_id
#             and center_id != "ALL"
#         ):

#             queryset = queryset.filter(
#                 center__center_id=center_id
#             )

#         # ========================================================
#         # CLASS
#         # ========================================================

#         if (
#             student_class
#             and student_class != "ALL"
#         ):

#             normalized_space = (
#                 student_class
#                 .replace("_", " ")
#                 .strip()
#                 .upper()
#             )

#             normalized_underscore = (
#                 student_class
#                 .replace(" ", "_")
#                 .strip()
#                 .upper()
#             )

#             queryset = queryset.filter(

#                 Q(
#                     student_class__iexact=
#                     normalized_space
#                 )

#                 |

#                 Q(
#                     student_class__iexact=
#                     normalized_underscore
#                 )
#             )

#         # ========================================================
#         # GLOBAL SEARCH
#         # ========================================================

#         if search and global_search:

#             search = search.strip()

#             words = search.split()

#             for word in words:

#                 queryset = queryset.filter(

#                     Q(
#                         student_id__iexact=word
#                     )

#                     |

#                     Q(
#                         enroll_no__iexact=word
#                     )

#                     |

#                     Q(
#                         roll_no__iexact=word
#                     )

#                     |

#                     Q(
#                         student_name__icontains=word
#                     )

#                     |

#                     Q(
#                         student_class__icontains=word
#                     )

#                     |

#                     Q(
#                         father_husband_name__icontains=word
#                     )

#                     |

#                     Q(
#                         gender__icontains=word
#                     )

#                     |

#                     Q(
#                         medium__icontains=word
#                     )

#                     |

#                     Q(
#                         city__icontains=word
#                     )

#                     |

#                     Q(
#                         place__icontains=word
#                     )

#                     |

#                     Q(
#                         session__iexact=word
#                     )

#                     |

#                     Q(
#                         center__center_name__icontains=word
#                     )

#                     |

#                     Q(
#                         center__center_id__icontains=word
#                     )

#                     |

#                     Q(
#                         phone_no__icontains=word
#                     )

#                     |

#                     Q(
#                         result__iexact=word
#                     )

#                     |

#                     Q(
#                         division__icontains=word
#                     )
#                 )

#             return queryset.order_by(
#                 "-session",
#                 "-id"
#             )

#         # ========================================================
#         # NORMAL SEARCH
#         # ========================================================

#         if search:

#             search = search.strip()

#             # ----------------------------------------------------
#             # Full student name match
#             # ----------------------------------------------------

#             full_match = queryset.filter(
#                 student_name__icontains=search
#             )

#             if full_match.exists():

#                 return full_match.order_by(
#                     "-id"
#                 )

#             # ----------------------------------------------------
#             # Word search
#             # ----------------------------------------------------

#             words = search.split()

#             for word in words:

#                 queryset = queryset.filter(

#                     Q(
#                         student_name__icontains=word
#                     )

#                     |

#                     Q(
#                         student_id__iexact=word
#                     )

#                     |

#                     Q(
#                         roll_no__iexact=word
#                     )

#                     |

#                     Q(
#                         enroll_no__icontains=word
#                     )

#                     |

#                     Q(
#                         father_husband_name__icontains=word
#                     )

#                     |

#                     Q(
#                         student_class__icontains=word
#                     )

#                     |

#                     Q(
#                         session__iexact=word
#                     )

#                     |

#                     Q(
#                         medium__icontains=word
#                     )

#                     |

#                     Q(
#                         city__icontains=word
#                     )

#                     |

#                     Q(
#                         place__icontains=word
#                     )

#                     |

#                     Q(
#                         center__center_name__icontains=word
#                     )

#                     |

#                     Q(
#                         center__center_id__icontains=word
#                     )

#                     |

#                     Q(
#                         gender__iexact=word
#                     )

#                     |

#                     Q(
#                         phone_no__icontains=word
#                     )

#                     |

#                     Q(
#                         result__icontains=word
#                     )

#                     |

#                     Q(
#                         division__icontains=word
#                     )
#                 )

#         # ========================================================
#         # FINAL QUERYSET
#         # ========================================================

#         return queryset.order_by("-id")



# from django.db.models import Q

# from rest_framework import viewsets
# from django_filters.rest_framework import DjangoFilterBackend
# from rest_framework import filters

# from .models import Student
# from .serializers import StudentSerializer

# from .pagination import StandardResultsSetPagination


# class StudentViewSet(viewsets.ModelViewSet):

#     # =========================================================
#     # SERIALIZER
#     # =========================================================

#     serializer_class = StudentSerializer

#     # =========================================================
#     # PAGINATION
#     # =========================================================

#     pagination_class = StandardResultsSetPagination

#     # =========================================================
#     # FILTERS
#     # =========================================================

#     filter_backends = [
#         DjangoFilterBackend,
#         filters.SearchFilter,
#     ]

#     filterset_fields = [
#         "session",
#         "student_class",
#     ]

#     search_fields = [
#         "student_name",
#         "student_id",
#         "roll_no",
#         "enroll_no",
#         "father_husband_name",
#         "student_class",
#         "session",
#         "medium",
#         "city",
#         "place",
#         "center__center_name",
#     ]

#     # =========================================================
#     # QUERYSET
#     # =========================================================

#     queryset = (
#         Student.objects
#         .select_related("center")
#         .all()
#     )

#     # =========================================================
#     # GET QUERYSET
#     # =========================================================

#     def get_queryset(self):

#         # -----------------------------------------------------
#         # Swagger
#         # -----------------------------------------------------

#         if getattr(
#             self,
#             "swagger_fake_view",
#             False
#         ):

#             return Student.objects.none()

#         # -----------------------------------------------------
#         # USER
#         # -----------------------------------------------------

#         user = self.request.user

#         # -----------------------------------------------------
#         # Anonymous user
#         # -----------------------------------------------------

#         if not user.is_authenticated:

#             return Student.objects.none()

#         # -----------------------------------------------------
#         # Base queryset
#         # -----------------------------------------------------

#         queryset = (
#             Student.objects
#             .select_related("center")
#             .all()
#             .order_by("id")
#         )

#         # =====================================================
#         # STAFF CENTER RESTRICTION
#         # =====================================================

#         if getattr(
#             user,
#             "role",
#             None
#         ) == "staff":

#             center = getattr(
#                 user,
#                 "center",
#                 None
#             )

#             if not center:

#                 return Student.objects.none()

#             queryset = queryset.filter(
#                 center=center
#             )

#         # =====================================================
#         # QUERY PARAMETERS
#         # =====================================================

#         session = self.request.query_params.get(
#             "session"
#         )

#         student_class = (
#             self.request.query_params.get(
#                 "student_class"
#             )
#         )

#         center_id = (
#             self.request.query_params.get(
#                 "center_id"
#             )
#         )

#         search = (
#             self.request.query_params.get(
#                 "search"
#             )
#         )

#         student_id = (
#             self.request.query_params.get(
#                 "student_id"
#             )
#         )

#         global_search = (
#             self.request.query_params.get(
#                 "global"
#             )
#         )

#         # =====================================================
#         # EXACT STUDENT ID
#         # =====================================================

#         if student_id:

#             queryset = queryset.filter(
#                 student_id__iexact=student_id.strip()
#             )

#         # =====================================================
#         # SESSION
#         # =====================================================

#         if session:

#             queryset = queryset.filter(
#                 session=session
#             )

#         # =====================================================
#         # CENTER
#         # =====================================================

#         if center_id and center_id != "ALL":

#             queryset = queryset.filter(
#                 center__center_id=center_id
#             )

#         # =====================================================
#         # CLASS
#         #
#         # Supports both:
#         #
#         # IBTIDAI SAAL AWWAL
#         #
#         # and
#         #
#         # IBTIDAI_SAAL_AWWAL
#         # =====================================================

#         if (
#             student_class
#             and student_class != "ALL"
#         ):

#             normalized_space = (
#                 student_class
#                 .replace("_", " ")
#                 .strip()
#                 .upper()
#             )

#             normalized_underscore = (
#                 student_class
#                 .replace(" ", "_")
#                 .strip()
#                 .upper()
#             )

#             queryset = queryset.filter(
#                 Q(
#                     student_class__iexact=(
#                         normalized_space
#                     )
#                 )
#                 |
#                 Q(
#                     student_class__iexact=(
#                         normalized_underscore
#                     )
#                 )
#             )

#         # =====================================================
#         # GLOBAL SEARCH
#         # =====================================================

#         if search and global_search:

#             search = search.strip()

#             if search:

#                 words = search.split()

#                 for word in words:

#                     queryset = queryset.filter(

#                         Q(
#                             student_id__iexact=word
#                         )
#                         |
#                         Q(
#                             enroll_no__iexact=word
#                         )
#                         |
#                         Q(
#                             roll_no__iexact=word
#                         )
#                         |
#                         Q(
#                             student_name__icontains=word
#                         )
#                         |
#                         Q(
#                             student_class__icontains=word
#                         )
#                         |
#                         Q(
#                             father_husband_name__icontains=word
#                         )
#                         |
#                         Q(
#                             gender__icontains=word
#                         )
#                         |
#                         Q(
#                             medium__icontains=word
#                         )
#                         |
#                         Q(
#                             city__icontains=word
#                         )
#                         |
#                         Q(
#                             place__icontains=word
#                         )
#                         |
#                         Q(
#                             session__iexact=word
#                         )
#                         |
#                         Q(
#                             center__center_name__icontains=word
#                         )
#                         |
#                         Q(
#                             center__center_id__icontains=word
#                         )
#                         |
#                         Q(
#                             phone_no__icontains=word
#                         )
#                         |
#                         Q(
#                             result__iexact=word
#                         )
#                         |
#                         Q(
#                             division__icontains=word
#                         )
#                     )

#             return queryset.order_by("-session", "-id")

#         # =====================================================
#         # NORMAL SEARCH
#         # =====================================================

#         if search:

#             search = search.strip()

#             # -------------------------------------------------
#             # First: exact/full student name phrase
#             # -------------------------------------------------

#             full_match = queryset.filter(
#                 student_name__icontains=search
#             )

#             if full_match.exists():

#                 return full_match.order_by("-id")

#             # -------------------------------------------------
#             # Multi-word search
#             # -------------------------------------------------

#             words = search.split()

#             for word in words:

#                 queryset = queryset.filter(

#                     Q(
#                         student_name__icontains=word
#                     )
#                     |
#                     Q(
#                         student_id__iexact=word
#                     )
#                     |
#                     Q(
#                         roll_no__iexact=word
#                     )
#                     |
#                     Q(
#                         enroll_no__icontains=word
#                     )
#                     |
#                     Q(
#                         father_husband_name__icontains=word
#                     )
#                     |
#                     Q(
#                         student_class__icontains=word
#                     )
#                     |
#                     Q(
#                         session__iexact=word
#                     )
#                     |
#                     Q(
#                         medium__icontains=word
#                     )
#                     |
#                     Q(
#                         city__icontains=word
#                     )
#                     |
#                     Q(
#                         place__icontains=word
#                     )
#                     |
#                     Q(
#                         center__center_name__icontains=word
#                     )
#                     |
#                     Q(
#                         center__center_id__icontains=word
#                     )
#                     |
#                     Q(
#                         gender__iexact=word
#                     )
#                     |
#                     Q(
#                         phone_no__icontains=word
#                     )
#                     |
#                     Q(
#                         result__iexact=word
#                     )
#                     |
#                     Q(
#                         division__icontains=word
#                     )
#                 )

#         # =====================================================
#         # FINAL QUERYSET
#         # =====================================================

#         return queryset.order_by("-id")


from django.db.models import Q
from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend


# class StudentViewSet(viewsets.ModelViewSet):

#     queryset = Student.objects.select_related("center").all()

#     serializer_class = StudentSerializer

#     pagination_class = StandardResultsSetPagination

#     filter_backends = [
#         DjangoFilterBackend,
#         filters.SearchFilter,
#     ]

#     filterset_fields = [
#         "session",
#         "student_class",
#     ]

#     search_fields = [
#         "student_name",
#         "student_id",
#         "roll_no",
#         "enroll_no",
#         "father_husband_name",
#         "student_class",
#         "session",
#         "medium",
#         "city",
#         "place",
#         "center__center_name",
#     ]

#     # =========================================================
#     # GET QUERYSET
#     # =========================================================

#     def get_queryset(self):

#         # -----------------------------------------------------
#         # SWAGGER
#         # -----------------------------------------------------

#         if getattr(self, "swagger_fake_view", False):
#             return Student.objects.none()

#         # -----------------------------------------------------
#         # USER
#         # -----------------------------------------------------

#         user = self.request.user

#         if not user.is_authenticated:
#             return Student.objects.none()

#         # -----------------------------------------------------
#         # BASE QUERYSET
#         # -----------------------------------------------------

#         queryset = (
#             Student.objects
#             .select_related("center")
#             .all()
#         )

#         # =====================================================
#         # STAFF RESTRICTION
#         # =====================================================

#         if getattr(user, "role", None) == "staff":

#             center = getattr(user, "center", None)

#             if not center:
#                 return Student.objects.none()

#             queryset = queryset.filter(
#                 center=center
#             )

#         # =====================================================
#         # QUERY PARAMETERS
#         # =====================================================

#         session = (
#             self.request.query_params
#             .get("session")
#         )

#         student_class = (
#             self.request.query_params
#             .get("student_class")
#         )

#         center_id = (
#             self.request.query_params
#             .get("center_id")
#         )

#         search = (
#             self.request.query_params
#             .get("search")
#         )

#         student_id = (
#             self.request.query_params
#             .get("student_id")
#         )

#         # =====================================================
#         # EXACT STUDENT ID
#         # =====================================================

#         if student_id:

#             queryset = queryset.filter(
#                 student_id__iexact=student_id.strip()
#             )

#         # =====================================================
#         # NORMALIZE SEARCH
#         # =====================================================

#         search = search.strip() if search else ""

#         if (
#             student_class
#             and student_class != "ALL"
#         ):

#             normalized_space = (
#                 student_class
#                 .replace("_", " ")
#                 .strip()
#                 .upper()
#             )

#             normalized_underscore = (
#                 student_class
#                 .replace(" ", "_")
#                 .strip()
#                 .upper()
#             )

#             queryset = queryset.filter(
#                 Q(
#                     student_class__iexact=
#                     normalized_space
#                 )
#                 |
#                 Q(
#                     student_class__iexact=
#                     normalized_underscore
#                 )
#             )

#         # =====================================================
#         # CENTER FILTER
#         # =====================================================

#         if (
#             center_id
#             and center_id != "ALL"
#         ):

#             queryset = queryset.filter(
#                 center__center_id=center_id
#             )

       
#         if search:

#             words = search.split()

#             session_words = []

#             for word in words:

#                 clean_word = word.strip()

#                 if clean_word.isdigit():

#                     # Session is normally a 4 digit year.
#                     if len(clean_word) == 4:

#                         session_words.append(
#                             clean_word
#                         )

#             # =================================================
#             # SESSION PRIORITY
#             # =================================================

#             if session_words:

#                 search_session = session_words[0]

#                 queryset = queryset.filter(
#                     session__iexact=search_session
#                 )

#             else:

#                 pass

#             # =================================================
#             # GLOBAL WORD SEARCH
#             # =================================================

#             for word in words:

#                 word = word.strip()

#                 if not word:
#                     continue


#                 if (
#                     word.isdigit()
#                     and len(word) == 4
#                 ):
#                     continue

#                 # ---------------------------------------------
#                 # EVERY WORD MUST MATCH SOME FIELD
#                 # ---------------------------------------------

#                 queryset = queryset.filter(

#                     Q(
#                         student_id__iexact=word
#                     )

#                     |

#                     Q(
#                         enroll_no__iexact=word
#                     )

#                     |

#                     Q(
#                         roll_no__iexact=word
#                     )

#                     |

#                     Q(
#                         student_name__iexact=word
#                     )

#                     |

#                     Q(
#                         father_husband_name__iexact=word
#                     )

#                     |

#                     Q(
#                         student_class__iexact=word
#                     )

#                     |

#                     Q(
#                         gender__icontains=word
#                     )

#                     |

#                     Q(
#                         medium__icontains=word
#                     )

#                     |

#                     Q(
#                         city__icontains=word
#                     )

#                     |

#                     Q(
#                         place__icontains=word
#                     )

#                     |

#                     Q(
#                         center__center_name__icontains=word
#                     )

#                     |

#                     Q(
#                         center__center_id__icontains=word
#                     )

#                     |

#                     Q(
#                         phone_no__iexact=word
#                     )

#                     |

#                     Q(
#                         result__icontains=word
#                     )

#                     |

#                     Q(
#                         grand_total__icontains=word
#                     )

#                     |

#                     Q(
#                         division__icontains=word
#                     )

#                     |

#                     Q(
#                         avg_percentage__icontains=word
#                     )

#                 )

    
#         else:

#             if session:

#                 queryset = queryset.filter(
#                     session=session
#                 )

#         # =====================================================
#         # FINAL ORDER
#         # =====================================================

#         return queryset.order_by("-id")
    
# from django.db import transaction
# from django.db.models import Q, Value
# from django.db.models.functions import Replace, Upper, Trim

# from rest_framework import viewsets, filters, status
# from rest_framework.decorators import action
# from rest_framework.response import Response

# from django_filters.rest_framework import DjangoFilterBackend

# # Keep your existing project-specific imports for:
# # Student, StudentSerializer, StandardResultsSetPagination,
# # CLASS_PROMOTION_MAP, normalize_class_name, normalize_enroll_no


# class StudentViewSet(viewsets.ModelViewSet):

#     queryset = Student.objects.select_related("center").all()
#     serializer_class = StudentSerializer
#     pagination_class = StandardResultsSetPagination

#     filter_backends = [
#         DjangoFilterBackend,
#         filters.SearchFilter,
#     ]

#     filterset_fields = [
#         "session",
#         "student_class",
#     ]

#     search_fields = [
#         "student_name",
#         "student_id",
#         "roll_no",
#         "enroll_no",
#         "father_husband_name",
#         "student_class",
#         "session",
#         "medium",
#         "city",
#         "place",
#         "center__center_name",
#     ]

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

#         session = params.get("session")
#         student_class = params.get("student_class")
#         center_id = params.get("center_id")
#         search = (params.get("search") or "").strip()
#         student_id = params.get("student_id")

#         # =====================================================
#         # EXACT STUDENT ID
#         # =====================================================

#         if student_id:
#             queryset = queryset.filter(
#                 student_id__iexact=student_id.strip()
#             )

#         # =====================================================
#         # CLASS FILTER: SPACE / UNDERSCORE COMPATIBILITY
#         # =====================================================

#         if student_class and student_class.upper() != "ALL":

#             normalized_class = (
#                 student_class.replace("_", " ")
#                 .strip()
#                 .upper()
#             )

#             underscore_class = normalized_class.replace(" ", "_")

#             queryset = queryset.filter(
#                 Q(student_class__iexact=normalized_class)
#                 | Q(student_class__iexact=underscore_class)
#             )

#         # =====================================================
#         # CENTER FILTER
#         # =====================================================

#         if center_id and center_id.upper() != "ALL":
#             queryset = queryset.filter(
#                 center__center_id=center_id
#             )

#         # =====================================================
#         # SESSION + GLOBAL SEARCH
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

#         elif session:
#             queryset = queryset.filter(session=session)

#         # =====================================================
#         # MARKS FILTER: ADMIN RESULT DETAIL ONLY
#         #
#         # Activate with:
#         # ?marks_entered_only=true
#         #
#         # IBTIDAI: paper 1 required
#         # SANVIYA: papers 1 and 2 required
#         # ALIYA: papers 1, 2, 3 and 4 required
#         # =====================================================

#         marks_entered_only = (
#             params.get("marks_entered_only", "")
#             .strip()
#             .lower()
#             == "true"
#         )

#         if marks_entered_only:

#             # Normalize class names stored with spaces or underscores.
#             queryset = queryset.annotate(
#                 normalized_student_class=Trim(
#                     Replace(
#                         Upper("student_class"),
#                         Value("_"),
#                         Value(" "),
#                     )
#                 )
#             )

#             queryset = queryset.filter(
#                 # IBTIDAI: one required paper
#                 (
#                     Q(
#                         normalized_student_class__in=[
#                             "IBTIDAI SAAL AWWAL",
#                             "IBTIDAI SAAL DOAM",
#                         ]
#                     )
#                     & Q(paper1__isnull=False)
#                 )

#                 |

#                 # SANVIYA: two required papers
#                 (
#                     Q(
#                         normalized_student_class__in=[
#                             "SANVIYA SAAL AWWAL",
#                             "SANVIYA SAAL DOAM",
#                         ]
#                     )
#                     & Q(paper1__isnull=False)
#                     & Q(paper2__isnull=False)
#                 )

#                 |

#                 # ALIYA: four required papers
#                 (
#                     Q(
#                         normalized_student_class__in=[
#                             "ALIYA SAAL AWWAL",
#                             "ALIYA SAAL DOAM",
#                         ]
#                     )
#                     & Q(paper1__isnull=False)
#                     & Q(paper2__isnull=False)
#                     & Q(paper3__isnull=False)
#                     & Q(paper4__isnull=False)
#                 )
#             )
            
            

#         # =====================================================
#         # FINAL ORDER
#         # =====================================================

#         return queryset.order_by("-id")


from django.db import transaction
from django.db.models import Q, Value, Case, When, IntegerField
from django.db.models.functions import Replace, Upper, Trim

from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response

from django_filters.rest_framework import DjangoFilterBackend

# Keep your existing project-specific imports for:
# Student, StudentSerializer, StandardResultsSetPagination,
# CLASS_PROMOTION_MAP, normalize_class_name, normalize_enroll_no


class StudentViewSet(viewsets.ModelViewSet):

    queryset = Student.objects.select_related("center").all()
    serializer_class = StudentSerializer
    pagination_class = StandardResultsSetPagination

    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
    ]

    filterset_fields = [
        "session",
        "student_class",
    ]

    search_fields = [
        "student_name",
        "student_id",
        "roll_no",
        "enroll_no",
        "father_husband_name",
        "student_class",
        "session",
        "medium",
        "city",
        "place",
        "center__center_name",
    ]

    # =====================================================
    # GET QUERYSET
    # =====================================================

    def get_queryset(self):

        # SWAGGER
        if getattr(self, "swagger_fake_view", False):
            return Student.objects.none()

        # AUTHENTICATION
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
        # EXACT STUDENT ID
        # =====================================================

        if student_id:
            queryset = queryset.filter(
                student_id__iexact=student_id
            )

        # =====================================================
        # CLASS FILTER: SPACE / UNDERSCORE COMPATIBILITY
        # =====================================================

        if student_class and student_class.upper() != "ALL":

            normalized_class = (
                student_class.replace("_", " ")
                .strip()
                .upper()
            )

            queryset = queryset.annotate(
                normalized_student_class=Trim(
                    Replace(
                        Upper("student_class"),
                        Value("_"),
                        Value(" "),
                    )
                )
            ).filter(
                normalized_student_class=normalized_class
            )

        # =====================================================
        # CENTER FILTER
        # =====================================================

        if center_id and center_id.upper() != "ALL":
            queryset = queryset.filter(
                center__center_id=center_id
            )

        # =====================================================
        # SESSION + GLOBAL SEARCH
        # =====================================================

        if search:

            words = search.split()

            # Four-digit years are treated as session searches.
            session_words = [
                word for word in words
                if word.isdigit() and len(word) == 4
            ]

            if session_words:
                queryset = queryset.filter(
                    session__iexact=session_words[0]
                )

            # Every remaining word must match at least one field.
            for word in words:

                word = word.strip()

                if not word:
                    continue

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

        elif session:
            queryset = queryset.filter(session=session)

        # =====================================================
        # MARKS FILTER: OPTIONAL
        #
        # Activate with:
        # ?marks_entered_only=true
        #
        # IBTIDAI: paper 1 required
        # SANVIYA: papers 1 and 2 required
        # ALIYA: papers 1, 2, 3 and 4 required
        # =====================================================

        marks_entered_only = (
            params.get("marks_entered_only", "")
            .strip()
            .lower()
            == "true"
        )

        if marks_entered_only:

            queryset = queryset.annotate(
                normalized_student_class=Trim(
                    Replace(
                        Upper("student_class"),
                        Value("_"),
                        Value(" "),
                    )
                )
            ).filter(
                (
                    Q(
                        normalized_student_class__in=[
                            "IBTIDAI SAAL AWWAL",
                            "IBTIDAI SAAL DOAM",
                        ]
                    )
                    & Q(paper1__isnull=False)
                )
                |
                (
                    Q(
                        normalized_student_class__in=[
                            "SANVIYA SAAL AWWAL",
                            "SANVIYA SAAL DOAM",
                        ]
                    )
                    & Q(paper1__isnull=False)
                    & Q(paper2__isnull=False)
                )
                |
                (
                    Q(
                        normalized_student_class__in=[
                            "ALIYA SAAL AWWAL",
                            "ALIYA SAAL DOAM",
                        ]
                    )
                    & Q(paper1__isnull=False)
                    & Q(paper2__isnull=False)
                    & Q(paper3__isnull=False)
                    & Q(paper4__isnull=False)
                )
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
            normalized_student_class=Trim(
                Replace(
                    Upper("student_class"),
                    Value("_"),
                    Value(" "),
                )
            )
        ).annotate(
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

        # Classes follow the specified order.
        # Within each class, newest student ID comes first.
        return queryset.order_by("class_order", "-id")

    
    
    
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
    Get a single student's published marksheet in JSON format.
    """

    def get(self, request):

        qs = Student.objects.select_related("center").all()

        print("\n===== PRINT MARKSHEET DEBUG START =====")

        # ---------------- PERMISSION ----------------
        user = request.user
        print("User:", user)
        print("Role:", getattr(user, "role", None))

        if getattr(user, "role", None) not in ["admin", "staff"]:
            qs = qs.filter(is_published=True)
            print("Filtered: only published students")

        # ---------------- QUERY PARAMS ----------------
        roll_no = request.query_params.get("roll_no")
        center_id = request.query_params.get("center_id")
        student_class = request.query_params.get("student_class")
        session = request.query_params.get("session")

        print("roll_no:", roll_no)
        print("center_id:", center_id)
        print("student_class:", student_class)
        print("session:", session)

        # ---------------- FILTERS ----------------
        if roll_no:
            qs = qs.filter(roll_no__iexact=roll_no.strip())

        if center_id:
            qs = qs.filter(center__center_id__iexact=center_id.strip())

        if student_class:
            qs = qs.filter(student_class__iexact=student_class.strip())

        if session:
            qs = qs.filter(session__iexact=session.strip())

        print("Filtered count:", qs.count())

        student = qs.first()

        if not student:
            print("Student not found")
            print("===== PRINT MARKSHEET DEBUG END =====\n")

            return Response(
                {"error": "Marksheet not found or not published"},
                status=status.HTTP_404_NOT_FOUND
            )

        print("Student Found:", student.student_name)
        print("Center Object:", student.center)
        print("Center ID:", getattr(student.center, "center_id", None))
        print("Center Name:", getattr(student.center, "center_name", None))

        # ---------------- MARKS ARRAY ----------------
        marks = []

        for i, paper in enumerate(
            [student.paper1, student.paper2, student.paper3, student.paper4],
            start=1
        ):
            marks.append({
                "subject": f"Paper {i}",
                "max_marks": 100,
                "min_marks": 40,
                "marks": paper if paper is not None else 0,
            })

        # ---------------- SERIALIZER ----------------
        serializer = MarksheetSerializer(student)
        data = serializer.data
        
        if student.result == "Supply":
            data["result"] = "Fail"

        data["marks"] = marks

        data["total_words"] = (
            num2words(student.total).title()
            if student.total is not None
            else "Zero"
        )

        print("Final Response:", data)
        print("===== PRINT MARKSHEET DEBUG END =====\n")

        return Response(data, status=status.HTTP_200_OK)



# class PrintMarksheet(APIView):
#     """
#     Get one or multiple students' published marksheets.

#     If roll_no is provided:
#         Return one student's marksheet.

#     If roll_no is not provided:
#         Return all students' marksheets for the selected center.
#     """

#     def get(self, request):

#         qs = Student.objects.select_related("center").all()

#         user = request.user

#         # ---------------- PERMISSION ----------------
#         if getattr(user, "role", None) not in ["admin", "staff"]:
#             qs = qs.filter(is_published=True)

#         # ---------------- QUERY PARAMS ----------------
#         roll_no = request.query_params.get("roll_no")
#         center_id = request.query_params.get("center_id")
#         student_class = request.query_params.get("student_class")
#         session = request.query_params.get("session")

#         # ---------------- FILTERS ----------------
#         if roll_no:
#             qs = qs.filter(
#                 roll_no__iexact=roll_no.strip()
#             )

#         if center_id:
#             qs = qs.filter(
#                 center__center_id__iexact=center_id.strip()
#             )

#         if student_class:
#             qs = qs.filter(
#                 student_class__iexact=student_class.strip()
#             )

#         if session:
#             qs = qs.filter(
#                 session__iexact=session.strip()
#             )

#         # =====================================================
#         # ROLL NUMBER PROVIDED → RETURN ONE STUDENT
#         # =====================================================
#         if roll_no:

#             student = qs.first()

#             if not student:
#                 return Response(
#                     {
#                         "error": "Marksheet not found or not published"
#                     },
#                     status=status.HTTP_404_NOT_FOUND
#                 )

#             serializer = MarksheetSerializer(student)
#             data = serializer.data

#             if student.result == "Supply":
#                 data["result"] = "Fail"

#             data["marks"] = self.get_marks(student)

#             return Response(
#                 data,
#                 status=status.HTTP_200_OK
#             )

#         # =====================================================
#         # NO ROLL NUMBER → RETURN ALL STUDENTS
#         # =====================================================

#         students = qs.order_by("roll_no")

#         if not students.exists():
#             return Response(
#                 {
#                     "error": "No marksheets found"
#                 },
#                 status=status.HTTP_404_NOT_FOUND
#             )

#         result = []

#         for student in students:

#             serializer = MarksheetSerializer(student)
#             data = serializer.data

#             if student.result == "Supply":
#                 data["result"] = "Fail"

#             data["marks"] = self.get_marks(student)

#             result.append(data)

#         return Response(
#             {
#                 "count": len(result),
#                 "marksheets": result
#             },
#             status=status.HTTP_200_OK
#         )

#     # ---------------------------------------------------------
#     # MARKS ARRAY
#     # ---------------------------------------------------------

#     def get_marks(self, student):

#         marks = []

#         for i, paper in enumerate(
#             [
#                 student.paper1,
#                 student.paper2,
#                 student.paper3,
#                 student.paper4
#             ],
#             start=1
#         ):
#             marks.append({
#                 "subject": f"Paper {i}",
#                 "max_marks": 100,
#                 "min_marks": 40,
#                 "marks": paper if paper is not None else 0,
#             })

#         return marks


# class PrintMarksheet(APIView):
#     """
#     Print one or multiple student marksheets.

#     If roll_no is provided:
#         Return one student's marksheet.

#     If roll_no is empty:
#         Return all matching students' marksheets.
#     """

#     def get(self, request):

#         qs = Student.objects.select_related("center").all()

#         user = request.user

#         # ---------------- PERMISSION ----------------
#         if getattr(user, "role", None) not in ["admin", "staff"]:
#             qs = qs.filter(is_published=True)

#         # ---------------- QUERY PARAMS ----------------
#         roll_no = request.query_params.get("roll_no")
#         center_id = request.query_params.get("center_id")
#         student_class = request.query_params.get("student_class")
#         session = request.query_params.get("session")

#         # ---------------- REQUIRED PARAMETERS ----------------

#         if not center_id:
#             return Response(
#                 {"error": "Center code is required"},
#                 status=status.HTTP_400_BAD_REQUEST
#             )

#         if not session:
#             return Response(
#                 {"error": "Session is required"},
#                 status=status.HTTP_400_BAD_REQUEST
#             )

#         # ---------------- FILTERS ----------------

#         qs = qs.filter(
#             center__center_id__iexact=center_id.strip()
#         )

#         qs = qs.filter(
#             session__iexact=session.strip()
#         )

#         # ALL means don't filter by class
#         if student_class and student_class.strip().upper() != "ALL":
#             qs = qs.filter(
#                 student_class__iexact=student_class.strip()
#             )

#         # Roll number is optional
#         if roll_no:
#             qs = qs.filter(
#                 roll_no__iexact=roll_no.strip()
#             )

#         qs = qs.order_by("roll_no")

#         # ---------------- NO STUDENTS ----------------

#         if not qs.exists():
#             return Response(
#                 {"error": "Marksheet not found or not published"},
#                 status=status.HTTP_404_NOT_FOUND
#             )

#         # =====================================================
#         # SINGLE STUDENT
#         # =====================================================

#         if roll_no:

#             student = qs.first()

#             serializer = MarksheetSerializer(student)
#             data = serializer.data

#             if student.result == "Supply":
#                 data["result"] = "Fail"

#             data["marks"] = self.get_marks(student)

#             return Response(
#                 {
#                     "type": "single",
#                     "marksheet": data
#                 },
#                 status=status.HTTP_200_OK
#             )

#         # =====================================================
#         # ALL STUDENTS
#         # =====================================================

#         marksheets = []

#         for student in qs:

#             serializer = MarksheetSerializer(student)
#             data = serializer.data

#             if student.result == "Supply":
#                 data["result"] = "Fail"

#             data["marks"] = self.get_marks(student)

#             marksheets.append(data)

#         return Response(
#             {
#                 "type": "batch",
#                 "count": len(marksheets),
#                 "marksheets": marksheets
#             },
#             status=status.HTTP_200_OK
#         )

#     # ---------------------------------------------------------
#     # MARKS
#     # ---------------------------------------------------------

#     def get_marks(self, student):

#         marks = []

#         for i, paper in enumerate(
#             [
#                 student.paper1,
#                 student.paper2,
#                 student.paper3,
#                 student.paper4
#             ],
#             start=1
#         ):
#             marks.append({
#                 "subject": f"Paper {i}",
#                 "max_marks": 100,
#                 "min_marks": 40,
#                 "marks": paper if paper is not None else 0,
#             })

#         return marks

# the above code is working correctly 


# class PrintMarksheet(APIView):
#     """
#     Print one or multiple student marksheets.

#     If roll_no is provided:
#         Return one student's marksheet.

#     If roll_no is empty:
#         Return all matching students' marksheets.
#     """

#     def get(self, request):

#         user = request.user

#         # =====================================================
#         # QUERY PARAMETERS
#         # =====================================================

#         roll_no = (
#             request.query_params.get("roll_no", "")
#             .strip()
#         )

#         center_id = (
#             request.query_params.get("center_id", "")
#             .strip()
#         )

#         student_class = (
#             request.query_params.get("student_class", "")
#             .strip()
#         )

#         session = (
#             request.query_params.get("session", "")
#             .strip()
#         )

#         # =====================================================
#         # VALIDATION
#         # =====================================================

#         if not center_id:
#             return Response(
#                 {
#                     "error": "Center code is required"
#                 },
#                 status=status.HTTP_400_BAD_REQUEST
#             )

#         if not session:
#             return Response(
#                 {
#                     "error": "Session is required"
#                 },
#                 status=status.HTTP_400_BAD_REQUEST
#             )

#         # =====================================================
#         # BASE QUERYSET
#         # =====================================================

#         qs = (
#             Student.objects
#             .select_related("center")
#         )

#         # =====================================================
#         # PERMISSION
#         # =====================================================

#         if getattr(user, "role", None) not in [
#             "admin",
#             "staff"
#         ]:
#             qs = qs.filter(
#                 is_published=True
#             )

#         # =====================================================
#         # CENTER FILTER
#         # =====================================================

#         qs = qs.filter(
#             center__center_id__iexact=center_id
#         )

#         # =====================================================
#         # SESSION FILTER
#         # =====================================================

#         qs = qs.filter(
#             session__iexact=session
#         )

#         # =====================================================
#         # CLASS FILTER
#         #
#         # Supports both:
#         #
#         # ALIYA SAAL AWWAL
#         # ALIYA_SAAL_AWWAL
#         #
#         # etc.
#         # =====================================================

#         if (
#             student_class
#             and student_class.upper() != "ALL"
#         ):

#             normalized_class = (
#                 student_class
#                 .replace("_", " ")
#                 .strip()
#             )

#             underscore_class = (
#                 normalized_class
#                 .replace(" ", "_")
#             )

#             qs = qs.filter(
#                 Q(
#                     student_class__iexact=
#                     normalized_class
#                 )
#                 |
#                 Q(
#                     student_class__iexact=
#                     underscore_class
#                 )
#                 |
#                 Q(
#                     student_class__iexact=
#                     student_class
#                 )
#             )

#         # =====================================================
#         # ROLL NUMBER
#         # =====================================================

#         if roll_no:

#             qs = qs.filter(
#                 roll_no__iexact=roll_no
#             )

#         # =====================================================
#         # ORDER
#         # =====================================================

#         qs = qs.order_by(
#             "roll_no",
#             "id"
#         )

#         # =====================================================
#         # DEBUG COUNT
#         # =====================================================

#         total_count = qs.count()

#         print(
#             "\n=========================================="
#         )

#         print(
#             "PRINT MARKSHEET FILTER"
#         )

#         print(
#             "CENTER:",
#             center_id
#         )

#         print(
#             "SESSION:",
#             session
#         )

#         print(
#             "CLASS:",
#             student_class or "ALL"
#         )

#         print(
#             "ROLL NO:",
#             roll_no or "ALL"
#         )

#         print(
#             "MATCHING STUDENTS:",
#             total_count
#         )

#         print(
#             "==========================================\n"
#         )

#         # =====================================================
#         # NO STUDENTS
#         # =====================================================

#         if total_count == 0:

#             return Response(
#                 {
#                     "error":
#                     "Marksheet not found or not published",
#                     "count": 0,
#                     "marksheets": []
#                 },
#                 status=status.HTTP_404_NOT_FOUND
#             )

#         # =====================================================
#         # SINGLE STUDENT
#         # =====================================================

#         if roll_no:

#             student = qs.first()

#             serializer = MarksheetSerializer(
#                 student
#             )

#             data = serializer.data

#             # -------------------------------------------------
#             # Supply should print as Fail
#             # -------------------------------------------------

#             if student.result == "Supply":
#                 data["result"] = "Fail"

#             # -------------------------------------------------
#             # Marks
#             # -------------------------------------------------

#             data["marks"] = self.get_marks(
#                 student
#             )

#             return Response(
#                 {
#                     "type": "single",
#                     "count": 1,
#                     "marksheet": data
#                 },
#                 status=status.HTTP_200_OK
#             )

#         # =====================================================
#         # ALL STUDENTS
#         # =====================================================

#         marksheets = []

#         for student in qs:

#             serializer = MarksheetSerializer(
#                 student
#             )

#             data = serializer.data

#             # -------------------------------------------------
#             # Supply -> Fail
#             # -------------------------------------------------

#             if student.result == "Supply":
#                 data["result"] = "Fail"

#             # -------------------------------------------------
#             # Marks
#             # -------------------------------------------------

#             data["marks"] = self.get_marks(
#                 student
#             )

#             marksheets.append(data)

#         # =====================================================
#         # FINAL RESPONSE
#         # =====================================================

#         return Response(
#             {
#                 "type": "batch",
#                 "count": len(marksheets),
#                 "marksheets": marksheets
#             },
#             status=status.HTTP_200_OK
#         )

#     # =========================================================
#     # MARKS
#     # =========================================================

#     def get_marks(self, student):

#         marks = []

#         papers = [
#             student.paper1,
#             student.paper2,
#             student.paper3,
#             student.paper4
#         ]

#         for i, paper in enumerate(
#             papers,
#             start=1
#         ):

#             marks.append(
#                 {
#                     "subject":
#                         f"Paper {i}",

#                     "max_marks":
#                         100,

#                     "min_marks":
#                         40,

#                     "marks":
#                         paper
#                         if paper is not None
#                         else 0,
#                 }
#             )

#         return marks


# class MeritList(APIView):
#     serializer_class = MeritListSerializer
#     pagination_class = MeritPagination

    
#     def get(self, request):

#         session = request.query_params.get("session")
#         student_class = request.query_params.get("student_class")
#         search = request.query_params.get("search", "").strip()

#         # ================= BASE QUERYSET =================
#         current_students = Student.objects.select_related("center").all()

#         # ================= SESSION FILTER =================
#         if session and not search:
#             current_year = session.strip()

#             current_students = current_students.filter(
#                 session=current_year
#             )

#         else:
#             current_year = str(datetime.now().year)

#         previous_year = str(int(current_year) - 1)

#         # ================= CLASS FILTER =================
#         if student_class and student_class != "ALL":
#             normalized_class = student_class.replace("_", " ")

#             current_students = current_students.filter(
#                 Q(student_class=student_class) |
#                 Q(student_class=normalized_class)
#             )

#         # ================= GLOBAL SEARCH =================
#         if search:
#             words = search.split()

#             for word in words:
#                 current_students = current_students.filter(
#                     Q(student_id__iexact=word) |
#                     Q(enroll_no__iexact=word) |
#                     Q(roll_no__iexact=word) |
#                     Q(student_name__icontains=word) |
#                     Q(student_class__icontains=word) |
#                     Q(father_husband_name__icontains=word) |
#                     Q(gender__icontains=word) |
#                     Q(medium__icontains=word) |
#                     Q(city__icontains=word) |
#                     Q(place__icontains=word) |
#                     Q(session__iexact=word) |
#                     Q(center__center_name__icontains=word) |
#                     Q(center__center_id__icontains=word) |
#                     Q(phone_no__icontains=word)
#                 )

#         if not current_students.exists():
#             paginator = self.pagination_class()
#             page = paginator.paginate_queryset([], request, view=self)
#             return paginator.get_paginated_response([])

#         student_ids = current_students.values_list("student_id", flat=True)

#         # 🔹 Step 2: Fetch both sessions for those students
#         qs = Student.objects.select_related("center").filter(
#             student_id__in=student_ids,
#             session__in=[previous_year, current_year]
#         )

#         results_map = {}

#         # 🔹 Step 3: Combine marks
#         for s in qs:
#             key = s.student_id

#             if key not in results_map:
#                 results_map[key] = {
#                     "roll_no": s.roll_no,
#                     "enroll_no": s.enroll_no,
#                     "center_id": s.center.center_id if s.center else "",
#                     "student_name": s.student_name,
#                     "previous": 0,
#                     "current": 0,
#                 }

#             total = sum([
#                 s.paper1 or 0,
#                 s.paper2 or 0,
#                 s.paper3 or 0,
#                 s.paper4 or 0,
#             ])

#             if str(s.session) == previous_year:
#                 results_map[key]["previous"] += total

#             if str(s.session) == current_year:
#                 results_map[key]["current"] += total

#         # 🔹 Step 4: Final list
#         results = []

#         for data in results_map.values():
#             data["two_year_total"] = data["previous"] + data["current"]
#             results.append(data)

#         # 🔹 Sort
#         results.sort(key=lambda x: x["two_year_total"], reverse=True)

#         # 🔹 Ranking
#         last_score = None
#         rank = 0

#         for index, item in enumerate(results, start=1):
#             if item["two_year_total"] != last_score:
#                 rank = index
#                 last_score = item["two_year_total"]

#             item["rank"] = rank

#         # 🔹 Pagination
#         paginator = self.pagination_class()
#         page = paginator.paginate_queryset(results, request, view=self)

#         if page is not None:
#             serializer = self.serializer_class(page, many=True)
#             return paginator.get_paginated_response(serializer.data)

#         serializer = self.serializer_class(results, many=True)
#         return Response(serializer.data)


# class MeritList(APIView):
#     serializer_class = MeritListSerializer
#     pagination_class = MeritPagination

#     def get(self, request):

#         session = request.query_params.get("session")
#         student_class = request.query_params.get("student_class")
#         search = request.query_params.get("search", "").strip()

#         # ================= BASE QUERYSET =================
#         current_students = Student.objects.select_related("center").all()

#         # ================= SESSION FILTER =================
#         if session:
#             current_year = session.strip()
#         else:
#             current_year = str(datetime.now().year)

#         previous_year = str(int(current_year) - 1)

#         # ================= CLASS FILTER =================
#         if student_class and student_class != "ALL":
#             normalized_class = student_class.replace("_", " ")

#             current_students = current_students.filter(
#                 Q(student_class=student_class) |
#                 Q(student_class=normalized_class)
#             )

#         # ================= GLOBAL SEARCH =================
#         if search:
#             words = search.split()

#             for word in words:
#                 current_students = current_students.filter(
#                     Q(student_id__iexact=word) |
#                     Q(enroll_no__iexact=word) |
#                     Q(roll_no__iexact=word) |
#                     Q(student_name__icontains=word) |
#                     Q(student_class__icontains=word) |
#                     Q(father_husband_name__icontains=word) |
#                     Q(gender__icontains=word) |
#                     Q(medium__icontains=word) |
#                     Q(city__icontains=word) |
#                     Q(place__icontains=word) |
#                     Q(session__iexact=word) |
#                     Q(center__center_name__icontains=word) |
#                     Q(center__center_id__icontains=word) |
#                     Q(phone_no__icontains=word)
#                 )

#         # ================= NO STUDENTS =================
#         if not current_students.exists():
#             paginator = self.pagination_class()
#             page = paginator.paginate_queryset([], request, view=self)
#             return paginator.get_paginated_response([])

#         # ================= STUDENT IDS =================
#         student_ids = current_students.values_list(
#             "student_id",
#             flat=True
#         )

#         # ================= FETCH BOTH YEARS =================
#         qs = Student.objects.select_related("center").filter(
#             student_id__in=student_ids,
#             session__in=[previous_year, current_year]
#         )

#         results_map = {}

#         # ================= COMBINE MARKS =================
#         for s in qs:

#             key = s.student_id

#             if key not in results_map:
#                 results_map[key] = {
#                     # Student Detail fields
#                     "id": s.id,
#                     "student_id": s.student_id,
#                     "roll_no": s.roll_no,
#                     "enroll_no": s.enroll_no,
#                     "student_name": s.student_name,
#                     "gender": s.gender,
#                     "father_husband_name": s.father_husband_name,
#                     "student_class": s.student_class,
#                     "session": s.session,
#                     "medium": s.medium,
#                     "phone_no": s.phone_no,
#                     "center_id": (
#                         s.center.center_id
#                         if s.center
#                         else ""
#                     ),
#                     "center_name": (
#                         s.center.center_name
#                         if s.center
#                         else ""
#                     ),
#                     "city": s.city,

#                     # Merit fields
#                     "previous": 0,
#                     "current": 0,
#                 }

#             total = sum([
#                 s.paper1 or 0,
#                 s.paper2 or 0,
#                 s.paper3 or 0,
#                 s.paper4 or 0,
#             ])

#             if str(s.session) == previous_year:
#                 results_map[key]["previous"] += total

#             if str(s.session) == current_year:
#                 results_map[key]["current"] += total

#                 # Use current-year student information
#                 results_map[key].update({
#                     "id": s.id,
#                     "student_id": s.student_id,
#                     "roll_no": s.roll_no,
#                     "enroll_no": s.enroll_no,
#                     "student_name": s.student_name,
#                     "gender": s.gender,
#                     "father_husband_name": s.father_husband_name,
#                     "student_class": s.student_class,
#                     "session": s.session,
#                     "medium": s.medium,
#                     "phone_no": s.phone_no,
#                     "center_id": (
#                         s.center.center_id
#                         if s.center
#                         else ""
#                     ),
#                     "center_name": (
#                         s.center.center_name
#                         if s.center
#                         else ""
#                     ),
#                     "city": s.city,
#                 })

#         # ================= FINAL LIST =================
#         results = []

#         for data in results_map.values():

#             data["two_year_total"] = (
#                 data["previous"] +
#                 data["current"]
#             )

#             results.append(data)

#         # ================= SORT =================
#         results.sort(
#             key=lambda x: x["two_year_total"],
#             reverse=True
#         )

#         # ================= RANKING =================
#         last_score = None
#         rank = 0

#         for index, item in enumerate(results, start=1):

#             if item["two_year_total"] != last_score:
#                 rank = index
#                 last_score = item["two_year_total"]

#             item["rank"] = rank

#         # ================= PAGINATION =================
#         paginator = self.pagination_class()

#         page = paginator.paginate_queryset(
#             results,
#             request,
#             view=self
#         )

#         if page is not None:

#             serializer = self.serializer_class(
#                 page,
#                 many=True
#             )

#             return paginator.get_paginated_response(
#                 serializer.data
#             )

#         serializer = self.serializer_class(
#             results,
#             many=True
#         )

#         return Response(serializer.data)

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

        previous_year = str(
            int(current_year) - 1
        )

        # =====================================================
        # BASE QUERYSET
        #
        # IMPORTANT:
        # Filter the candidate students by CURRENT SESSION
        # immediately.
        # =====================================================

        current_students = (
            Student.objects
            .select_related("center")
            .filter(
                session=current_year
            )
        )

        # =====================================================
        # CLASS FILTER
        # =====================================================

        if (
            student_class
            and student_class.upper() != "ALL"
        ):

            normalized_class = (
                student_class
                .replace("_", " ")
                .strip()
            )

            current_students = current_students.filter(
                Q(
                    student_class__iexact=
                    student_class
                )
                |
                Q(
                    student_class__iexact=
                    normalized_class
                )
            )

        # =====================================================
        # SEARCH FILTER
        # =====================================================

        if search:

            words = search.split()

            for word in words:

                current_students = current_students.filter(

                    Q(
                        student_id__iexact=word
                    )
                    |
                    Q(
                        enroll_no__iexact=word
                    )
                    |
                    Q(
                        roll_no__iexact=word
                    )
                    |
                    Q(
                        student_name__icontains=word
                    )
                    |
                    Q(
                        student_class__icontains=word
                    )
                    |
                    Q(
                        father_husband_name__icontains=word
                    )
                    |
                    Q(
                        gender__icontains=word
                    )
                    |
                    Q(
                        medium__icontains=word
                    )
                    |
                    Q(
                        city__icontains=word
                    )
                    |
                    Q(
                        place__icontains=word
                    )
                    |
                    Q(
                        session__iexact=word
                    )
                    |
                    Q(
                        center__center_name__icontains=word
                    )
                    |
                    Q(
                        center__center_id__icontains=word
                    )
                    |
                    Q(
                        phone_no__icontains=word
                    )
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

            return paginator.get_paginated_response(
                []
            )

        # =====================================================
        # CURRENT STUDENT IDS
        #
        # These IDs now belong ONLY to the selected session
        # and selected class/search.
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

                results_map[key] = {

                    # Student Detail fields

                    "id":
                        student.id,

                    "student_id":
                        student.student_id,

                    "roll_no":
                        student.roll_no,

                    "enroll_no":
                        student.enroll_no,

                    "student_name":
                        student.student_name,

                    "gender":
                        student.gender,

                    "father_husband_name":
                        student.father_husband_name,

                    "student_class":
                        student.student_class,

                    "session":
                        current_year,

                    "medium":
                        student.medium,

                    "phone_no":
                        student.phone_no,

                    "center_id":
                        (
                            student.center.center_id
                            if student.center
                            else ""
                        ),

                    "center_name":
                        (
                            student.center.center_name
                            if student.center
                            else ""
                        ),

                    "city":
                        student.city,

                    # Merit fields

                    "previous":
                        0,

                    "current":
                        0,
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

                # ---------------------------------------------
                # Always use CURRENT YEAR student information
                # for the displayed student details.
                # ---------------------------------------------

                results_map[key].update({

                    "id":
                        student.id,

                    "student_id":
                        student.student_id,

                    "roll_no":
                        student.roll_no,

                    "enroll_no":
                        student.enroll_no,

                    "student_name":
                        student.student_name,

                    "gender":
                        student.gender,

                    "father_husband_name":
                        student.father_husband_name,

                    "student_class":
                        student.student_class,

                    "session":
                        student.session,

                    "medium":
                        student.medium,

                    "phone_no":
                        student.phone_no,

                    "center_id":
                        (
                            student.center.center_id
                            if student.center
                            else ""
                        ),

                    "center_name":
                        (
                            student.center.center_name
                            if student.center
                            else ""
                        ),

                    "city":
                        student.city,
                })

        # =====================================================
        # FINAL RESULTS
        # =====================================================

        results = []

        for data in results_map.values():

            data["two_year_total"] = (
                data["previous"]
                +
                data["current"]
            )

            results.append(data)

        # =====================================================
        # SORT BY TWO YEAR TOTAL
        # =====================================================

        results.sort(
            key=lambda item:
                item["two_year_total"],
            reverse=True
        )

        # =====================================================
        # RANKING
        #
        # Example:
        # 800 -> Rank 1
        # 800 -> Rank 1
        # 750 -> Rank 3
        # =====================================================

        last_score = None
        rank = 0

        for index, item in enumerate(
            results,
            start=1
        ):

            if (
                last_score is None
                or item["two_year_total"]
                != last_score
            ):

                rank = index

                last_score = (
                    item["two_year_total"]
                )

            item["rank"] = rank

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

        return Response(
            serializer.data
        )