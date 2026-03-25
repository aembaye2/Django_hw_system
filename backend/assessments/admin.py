from django.contrib import admin

from .models import (
    Assessment,
    AssessmentAttempt,
    AssessmentSession,
    MathQuestion,
    MultipleChoiceQuestion,
    QuestionResponse,
)


class MultipleChoiceQuestionInline(admin.TabularInline):
    model = MultipleChoiceQuestion
    extra = 1


class MathQuestionInline(admin.TabularInline):
    model = MathQuestion
    extra = 1


@admin.register(Assessment)
class AssessmentAdmin(admin.ModelAdmin):
    list_display = ("title", "is_published", "updated_at")
    list_filter = ("is_published",)
    search_fields = ("title",)
    inlines = (MultipleChoiceQuestionInline, MathQuestionInline)


@admin.register(MultipleChoiceQuestion)
class MultipleChoiceQuestionAdmin(admin.ModelAdmin):
    list_display = ("assessment", "order", "prompt", "correct_choice_key")
    list_filter = ("assessment",)


@admin.register(MathQuestion)
class MathQuestionAdmin(admin.ModelAdmin):
    list_display = ("assessment", "order", "prompt_template", "expression")
    list_filter = ("assessment",)


@admin.register(AssessmentSession)
class AssessmentSessionAdmin(admin.ModelAdmin):
    list_display = ("assessment", "created_at")
    list_filter = ("assessment",)


@admin.register(AssessmentAttempt)
class AssessmentAttemptAdmin(admin.ModelAdmin):
    list_display = ("assessment", "student", "score", "total", "submitted_at")
    list_filter = ("assessment", "student")


@admin.register(QuestionResponse)
class QuestionResponseAdmin(admin.ModelAdmin):
    list_display = ("attempt", "question_type", "question_id", "submitted_value", "is_correct")
    list_filter = ("question_type", "is_correct")
