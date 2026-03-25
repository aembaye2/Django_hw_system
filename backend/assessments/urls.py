from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    AssessmentEditorViewSet,
    AssessmentManageViewSet,
    MathQuestionManageViewSet,
    MultipleChoiceQuestionManageViewSet,
    assessment_delivery,
    ensure_roles,
    login_api,
    logout_api,
    submit_assessment,
)

router = DefaultRouter()
router.register("editor/assessments", AssessmentEditorViewSet, basename="editor-assessment")
router.register("manage/assessments", AssessmentManageViewSet, basename="manage-assessment")
router.register("manage/mcq-questions", MultipleChoiceQuestionManageViewSet, basename="manage-mcq")
router.register("manage/math-questions", MathQuestionManageViewSet, basename="manage-math")

urlpatterns = [
    path("", include(router.urls)),
    path("auth/login/", login_api, name="api-login"),
    path("auth/logout/", logout_api, name="api-logout"),
    path("auth/ensure-roles/", ensure_roles, name="ensure-roles"),
    path("delivery/assessments/<int:assessment_id>/", assessment_delivery, name="assessment-delivery"),
    path("delivery/assessments/<int:assessment_id>/submit/", submit_assessment, name="assessment-submit"),
]
