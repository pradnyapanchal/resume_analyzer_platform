"""
Database models.

Resume            -> one row per uploaded resume, stores extracted text + ATS score
InterviewQuestion -> AI-generated interview questions tied to a resume
ChatMessage       -> chat history for the AI career chatbot, tied to a resume
"""
from django.db import models


class Resume(models.Model):
    file = models.FileField(upload_to="resumes/")
    original_filename = models.CharField(max_length=255)
    extracted_text = models.TextField(blank=True)
    job_description = models.TextField(blank=True, help_text="Optional JD to score the resume against")
    ats_score = models.FloatField(null=True, blank=True)
    ats_feedback = models.JSONField(null=True, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.original_filename} ({self.uploaded_at:%Y-%m-%d})"


class InterviewQuestion(models.Model):
    resume = models.ForeignKey(Resume, on_delete=models.CASCADE, related_name="questions")
    question_text = models.TextField()
    category = models.CharField(max_length=50, default="general")  # technical, behavioral, general
    llm_provider = models.CharField(max_length=20, default="openai")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.question_text[:60]


class ChatMessage(models.Model):
    ROLE_CHOICES = (("user", "user"), ("assistant", "assistant"))

    resume = models.ForeignKey(Resume, on_delete=models.CASCADE, related_name="chat_messages")
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"[{self.role}] {self.content[:50]}"
