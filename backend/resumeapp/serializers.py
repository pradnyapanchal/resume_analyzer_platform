"""
DRF serializers — convert model instances <-> JSON for the API.
"""
from rest_framework import serializers
from .models import Resume, InterviewQuestion, ChatMessage


class ResumeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Resume
        fields = [
            "id", "file", "original_filename", "extracted_text",
            "job_description", "ats_score", "ats_feedback", "uploaded_at",
        ]
        read_only_fields = ["extracted_text", "ats_score", "ats_feedback", "uploaded_at"]


class InterviewQuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = InterviewQuestion
        fields = ["id", "resume", "question_text", "category", "llm_provider", "created_at"]


class ChatMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatMessage
        fields = ["id", "resume", "role", "content", "created_at"]
