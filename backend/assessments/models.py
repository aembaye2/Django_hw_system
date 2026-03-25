from django.core.exceptions import ValidationError
from django.db import models
from django.contrib.auth import get_user_model

from .services import evaluate_expression, sample_variables

User = get_user_model()


class Assessment(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]

    def __str__(self) -> str:
        return self.title


class MultipleChoiceQuestion(models.Model):
    assessment = models.ForeignKey(
        Assessment,
        related_name="multiple_choice_questions",
        on_delete=models.CASCADE,
    )
    prompt = models.TextField()
    choices = models.JSONField(
        default=list,
        help_text='List of choices in the format [{"key": "A", "text": "Choice text"}]',
    )
    correct_choice_key = models.CharField(max_length=32)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def clean(self) -> None:
        if not isinstance(self.choices, list) or not self.choices:
            raise ValidationError("choices must be a non-empty list.")
        keys = []
        for choice in self.choices:
            if not isinstance(choice, dict) or "key" not in choice or "text" not in choice:
                raise ValidationError("Each choice must include key and text.")
            keys.append(str(choice["key"]))
        if self.correct_choice_key not in keys:
            raise ValidationError("correct_choice_key must exist in choices.")

    def __str__(self) -> str:
        return f"MCQ: {self.prompt[:50]}"


class MathQuestion(models.Model):
    assessment = models.ForeignKey(
        Assessment,
        related_name="math_questions",
        on_delete=models.CASCADE,
    )
    prompt_template = models.TextField(
        help_text="Use Python format placeholders, e.g. Solve: {a} + {b}"
    )
    variable_definitions = models.JSONField(
        default=dict,
        help_text='JSON object of variable ranges, e.g. {"a": {"min": 1, "max": 9}}',
    )
    expression = models.CharField(
        max_length=255,
        help_text="Arithmetic expression using variables, e.g. a + b * 2",
    )
    answer_tolerance = models.FloatField(default=0.0)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def clean(self) -> None:
        try:
            sampled = sample_variables(self.variable_definitions)
            self.prompt_template.format(**sampled)
            evaluate_expression(self.expression, sampled)
        except Exception as exc:  # pragma: no cover - admin validation message
            raise ValidationError(f"Invalid math question configuration: {exc}") from exc

    def instantiate(self) -> dict:
        sampled = sample_variables(self.variable_definitions)
        expected_answer = evaluate_expression(self.expression, sampled)
        rendered_prompt = self.prompt_template.format(**sampled)
        return {
            "prompt": rendered_prompt,
            "variables": sampled,
            "expected_answer": expected_answer,
            "answer_tolerance": self.answer_tolerance,
        }

    def __str__(self) -> str:
        return f"Math: {self.prompt_template[:50]}"


class AssessmentSession(models.Model):
    assessment = models.ForeignKey(
        Assessment,
        related_name="sessions",
        on_delete=models.CASCADE,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    question_snapshot = models.JSONField(default=list)

    class Meta:
        ordering = ["-created_at"]


class AssessmentAttempt(models.Model):
    assessment = models.ForeignKey(
        Assessment,
        related_name="attempts",
        on_delete=models.CASCADE,
    )
    session = models.ForeignKey(
        AssessmentSession,
        related_name="attempts",
        on_delete=models.PROTECT,
    )
    student = models.ForeignKey(
        User,
        related_name="assessment_attempts",
        on_delete=models.CASCADE,
    )
    score = models.FloatField(default=0.0)
    total = models.PositiveIntegerField(default=0)
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-submitted_at"]


class QuestionResponse(models.Model):
    attempt = models.ForeignKey(
        AssessmentAttempt,
        related_name="responses",
        on_delete=models.CASCADE,
    )
    question_type = models.CharField(max_length=32)
    question_id = models.PositiveIntegerField()
    submitted_value = models.CharField(max_length=255, blank=True)
    is_correct = models.BooleanField(default=False)

    class Meta:
        ordering = ["id"]
