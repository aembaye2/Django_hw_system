from django.shortcuts import get_object_or_404
from django.contrib.auth import authenticate
from django.contrib.auth.models import Group
from rest_framework import status, viewsets
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from .models import Assessment, AssessmentAttempt, AssessmentSession, MathQuestion, MultipleChoiceQuestion, QuestionResponse
from .permissions import IsStudent, IsTeacher
from .serializers import (
    AssessmentDeliverySerializer,
    AssessmentEditorSerializer,
    AssessmentSubmitSerializer,
    AssessmentWriteSerializer,
    MultipleChoiceQuestionWriteSerializer,
    MathQuestionWriteSerializer,
)


class AssessmentEditorViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Assessment.objects.all().prefetch_related(
        "multiple_choice_questions",
        "math_questions",
    )
    serializer_class = AssessmentEditorSerializer
    permission_classes = [IsTeacher]


class AssessmentManageViewSet(viewsets.ModelViewSet):
    queryset = Assessment.objects.all().prefetch_related("multiple_choice_questions", "math_questions")
    serializer_class = AssessmentWriteSerializer
    permission_classes = [IsTeacher]


class MultipleChoiceQuestionManageViewSet(viewsets.ModelViewSet):
    queryset = MultipleChoiceQuestion.objects.all().select_related("assessment")
    serializer_class = MultipleChoiceQuestionWriteSerializer
    permission_classes = [IsTeacher]


class MathQuestionManageViewSet(viewsets.ModelViewSet):
    queryset = MathQuestion.objects.all().select_related("assessment")
    serializer_class = MathQuestionWriteSerializer
    permission_classes = [IsTeacher]


def build_delivery_payload(assessment: Assessment) -> dict:
    questions = []
    snapshot = []

    for mcq in assessment.multiple_choice_questions.all():
        question_data = {
            "id": mcq.id,
            "type": "multiple_choice",
            "order": mcq.order,
            "prompt": mcq.prompt,
            "choices": mcq.choices,
        }
        questions.append(question_data)
        snapshot.append({
            "question_type": "multiple_choice",
            "question_id": mcq.id,
            "correct_choice_key": mcq.correct_choice_key,
        })

    for math_q in assessment.math_questions.all():
        instance = math_q.instantiate()
        question_data = {
            "id": math_q.id,
            "type": "math",
            "order": math_q.order,
            "prompt": instance["prompt"],
            "answer_tolerance": instance["answer_tolerance"],
        }
        questions.append(question_data)
        snapshot.append({
            "question_type": "math",
            "question_id": math_q.id,
            "expected_answer": instance["expected_answer"],
            "answer_tolerance": instance["answer_tolerance"],
        })

    questions.sort(key=lambda q: (q["order"], q["id"]))

    session = AssessmentSession.objects.create(
        assessment=assessment,
        question_snapshot=snapshot,
    )

    payload = {
        "id": assessment.id,
        "session_id": session.id,
        "title": assessment.title,
        "description": assessment.description,
        "questions": questions,
    }
    return AssessmentDeliverySerializer(payload).data


@api_view(["GET"])
def assessment_delivery(request, assessment_id: int):
    assessment = get_object_or_404(Assessment.objects.prefetch_related(
        "multiple_choice_questions",
        "math_questions",
    ), id=assessment_id, is_published=True)
    payload = build_delivery_payload(assessment)
    return Response(payload)


@api_view(["POST"])
@permission_classes([AllowAny])
def login_api(request):
    username = request.data.get("username", "")
    password = request.data.get("password", "")

    user = authenticate(username=username, password=password)
    if user is None:
        return Response({"detail": "Invalid credentials."}, status=status.HTTP_400_BAD_REQUEST)

    token, _ = Token.objects.get_or_create(user=user)
    if user.is_superuser or user.groups.filter(name="teacher").exists():
        role = "teacher"
    elif user.groups.filter(name="student").exists():
        role = "student"
    else:
        role = "unknown"
    return Response({"token": token.key, "role": role, "username": user.username})


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def logout_api(request):
    Token.objects.filter(user=request.user).delete()
    return Response({"detail": "Logged out."})


@api_view(["POST"])
@permission_classes([IsTeacher])
def ensure_roles(request):
    Group.objects.get_or_create(name="teacher")
    Group.objects.get_or_create(name="student")
    return Response({"detail": "Role groups ensured."})


@api_view(["POST"])
@permission_classes([IsStudent])
def submit_assessment(request, assessment_id: int):
    serializer = AssessmentSubmitSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    payload = serializer.validated_data

    assessment = get_object_or_404(Assessment, id=assessment_id, is_published=True)
    session = get_object_or_404(AssessmentSession, id=payload["session_id"], assessment=assessment)
    answer_lookup = {
        f"{item['question_type']}:{item['question_id']}": item["value"]
        for item in payload["answers"]
    }

    attempt = AssessmentAttempt.objects.create(
        assessment=assessment,
        session=session,
        student=request.user,
    )

    correct_count = 0
    total = len(session.question_snapshot)

    for question in session.question_snapshot:
        q_type = question["question_type"]
        q_id = int(question["question_id"])
        submitted_value = answer_lookup.get(f"{q_type}:{q_id}", "")
        is_correct = False

        if q_type == "multiple_choice":
            is_correct = submitted_value == question.get("correct_choice_key", "")
        elif q_type == "math":
            try:
                submitted_numeric = float(submitted_value)
                expected_numeric = float(question.get("expected_answer", 0.0))
                tolerance = float(question.get("answer_tolerance", 0.0))
                is_correct = abs(submitted_numeric - expected_numeric) <= tolerance
            except (TypeError, ValueError):
                is_correct = False

        if is_correct:
            correct_count += 1

        QuestionResponse.objects.create(
            attempt=attempt,
            question_type=q_type,
            question_id=q_id,
            submitted_value=submitted_value,
            is_correct=is_correct,
        )

    attempt.score = float(correct_count)
    attempt.total = total
    attempt.save(update_fields=["score", "total"])

    return Response(
        {
            "attempt_id": attempt.id,
            "score": attempt.score,
            "total": attempt.total,
        },
        status=status.HTTP_201_CREATED,
    )
