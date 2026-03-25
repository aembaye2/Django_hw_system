from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Assessment",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=255)),
                ("description", models.TextField(blank=True)),
                ("is_published", models.BooleanField(default=False)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={"ordering": ["-updated_at"]},
        ),
        migrations.CreateModel(
            name="MathQuestion",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("prompt_template", models.TextField(help_text="Use Python format placeholders, e.g. Solve: {a} + {b}")),
                ("variable_definitions", models.JSONField(default=dict, help_text='JSON object of variable ranges, e.g. {"a": {"min": 1, "max": 9}}')),
                ("expression", models.CharField(help_text="Arithmetic expression using variables, e.g. a + b * 2", max_length=255)),
                ("answer_tolerance", models.FloatField(default=0.0)),
                ("order", models.PositiveIntegerField(default=0)),
                ("assessment", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="math_questions", to="assessments.assessment")),
            ],
            options={"ordering": ["order", "id"]},
        ),
        migrations.CreateModel(
            name="MultipleChoiceQuestion",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("prompt", models.TextField()),
                ("choices", models.JSONField(default=list, help_text='List of choices in the format [{"key": "A", "text": "Choice text"}]')),
                ("correct_choice_key", models.CharField(max_length=32)),
                ("order", models.PositiveIntegerField(default=0)),
                ("assessment", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="multiple_choice_questions", to="assessments.assessment")),
            ],
            options={"ordering": ["order", "id"]},
        ),
    ]
