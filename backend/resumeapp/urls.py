"""
resumeapp URL routes, mounted at /api/ by core/urls.py.

Full list of endpoints:
    POST /api/resumes/upload/                      -> upload PDF + get ATS score
    GET  /api/resumes/<id>/                         -> fetch resume detail
    POST /api/resumes/<id>/rescore/                 -> re-score against new JD
    GET  /api/resumes/<id>/interview-questions/     -> list generated questions
    POST /api/resumes/<id>/interview-questions/     -> generate new questions
    GET  /api/resumes/<id>/chat/                    -> fetch chat history
    POST /api/resumes/<id>/chat/                    -> send chat message, get reply
"""
from django.urls import path
from .views import (
    UploadResumeView,
    ResumeDetailView,
    RescoreResumeView,
    InterviewQuestionsView,
    ChatbotView,
)

urlpatterns = [
    path("resumes/upload/", UploadResumeView.as_view(), name="resume-upload"),
    path("resumes/<int:resume_id>/", ResumeDetailView.as_view(), name="resume-detail"),
    path("resumes/<int:resume_id>/rescore/", RescoreResumeView.as_view(), name="resume-rescore"),
    path("resumes/<int:resume_id>/interview-questions/", InterviewQuestionsView.as_view(), name="interview-questions"),
    path("resumes/<int:resume_id>/chat/", ChatbotView.as_view(), name="resume-chat"),
]
