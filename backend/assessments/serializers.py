from rest_framework import serializers

from .models import (
    Assessment,
    AssessmentAttempt,
    MathQuestion,
    MultipleChoiceQuestion,
    QuestionResponse,
)


class MultipleChoiceQuestionSerializer(serializers.ModelSerializer):
    type = serializers.SerializerMethodField()

    class Meta:
        model = MultipleChoiceQuestion
        fields = [
            "id",
            "type",
            "order",
            "prompt",
            "choices",
            "correct_choice_key",
        ]

    def get_type(self, obj):
        return "multiple_choice"


class MathQuestionSerializer(serializers.ModelSerializer):
    type = serializers.SerializerMethodField()

    class Meta:
        model = MathQuestion
        fields = [
            "id",
            "type",
            "order",
            "prompt_template",
            "variable_definitions",
            "expression",
            "answer_tolerance",
        ]

    def get_type(self, obj):
        return "math"


class AssessmentEditorSerializer(serializers.ModelSerializer):
    multiple_choice_questions = MultipleChoiceQuestionSerializer(many=True, read_only=True)
    math_questions = MathQuestionSerializer(many=True, read_only=True)

    class Meta:
        model = Assessment
        fields = [
            "id",
            "title",
            "description",
            "is_published",
            "created_at",
            "updated_at",
            "multiple_choice_questions",
            "math_questions",
        ]


class AssessmentDeliveryQuestionSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    type = serializers.CharField()
    order = serializers.IntegerField()
    prompt = serializers.CharField()
    choices = serializers.JSONField(required=False)
    answer_tolerance = serializers.FloatField(required=False)


class AssessmentDeliverySerializer(serializers.Serializer):
    id = serializers.IntegerField()
    session_id = serializers.IntegerField()
    title = serializers.CharField()
    description = serializers.CharField(allow_blank=True)
    questions = AssessmentDeliveryQuestionSerializer(many=True)


class AssessmentWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Assessment
        fields = ["id", "title", "description", "is_published", "created_at", "updated_at"]
        read_only_fields = ["created_at", "updated_at"]


class MultipleChoiceQuestionWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = MultipleChoiceQuestion
        fields = ["id", "assessment", "order", "prompt", "choices", "correct_choice_key"]


class MathQuestionWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = MathQuestion
        fields = [
            "id",
            "assessment",
            "order",
            "prompt_template",
            "variable_definitions",
            "expression",
            "answer_tolerance",
        ]


class SubmittedAnswerSerializer(serializers.Serializer):
    question_type = serializers.ChoiceField(choices=["multiple_choice", "math"])
    question_id = serializers.IntegerField()
    value = serializers.CharField(allow_blank=True)


class AssessmentSubmitSerializer(serializers.Serializer):
    session_id = serializers.IntegerField()
    answers = SubmittedAnswerSerializer(many=True)


class QuestionResponseSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuestionResponse
        fields = ["question_type", "question_id", "submitted_value", "is_correct"]


class AssessmentAttemptSerializer(serializers.ModelSerializer):
    responses = QuestionResponseSerializer(many=True, read_only=True)

    class Meta:
        model = AssessmentAttempt
        fields = ["id", "assessment", "session", "score", "total", "submitted_at", "responses"]
