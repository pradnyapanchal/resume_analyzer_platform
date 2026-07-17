"""
views.py
--------
API endpoints exposed under /api/. Each view is intentionally thin: it
validates input, delegates real work to resumeapp/utils/*.py, and returns
JSON. See urls.py for the exact routes.
"""
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .models import Resume, InterviewQuestion, ChatMessage
from .serializers import ResumeSerializer, InterviewQuestionSerializer, ChatMessageSerializer
from .utils.pdf_parser import extract_text_from_pdf, clean_text
from .utils.ats_scoring import score_resume
from .utils.interview_generator import generate_interview_questions
from .utils.chatbot import get_chatbot_reply
from .utils.llm_service import LLMServiceError


class UploadResumeView(APIView):
    """
    POST /api/resumes/upload/
    multipart/form-data: file=<pdf>, job_description=<optional text>

    Parses the PDF, stores the extracted text, and immediately computes
    an ATS score (against job_description if provided, else a general
    quality score). Returns the full Resume object.
    """

    def post(self, request):
        uploaded_file = request.FILES.get("file")
        job_description = request.data.get("job_description", "")

        if not uploaded_file:
            return Response({"error": "No file uploaded. Use form field 'file'."}, status=status.HTTP_400_BAD_REQUEST)
        if not uploaded_file.name.lower().endswith(".pdf"):
            return Response({"error": "Only PDF files are supported."}, status=status.HTTP_400_BAD_REQUEST)

        resume = Resume.objects.create(
            file=uploaded_file,
            original_filename=uploaded_file.name,
            job_description=job_description,
        )

        try:
            raw_text = extract_text_from_pdf(resume.file.path)
            resume.extracted_text = clean_text(raw_text)

            scoring_result = score_resume(resume.extracted_text, job_description)
            resume.ats_score = scoring_result["score"]
            resume.ats_feedback = scoring_result
            resume.save()
        except ValueError as exc:
            resume.delete()
            return Response({"error": str(exc)}, status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        serializer = ResumeSerializer(resume)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class RescoreResumeView(APIView):
    """
    POST /api/resumes/<id>/rescore/
    body: {"job_description": "..."}

    Re-run ATS scoring against a new/updated job description without
    re-uploading the PDF.
    """

    def post(self, request, resume_id):
        try:
            resume = Resume.objects.get(id=resume_id)
        except Resume.DoesNotExist:
            return Response({"error": "Resume not found."}, status=status.HTTP_404_NOT_FOUND)

        job_description = request.data.get("job_description", "")
        resume.job_description = job_description

        scoring_result = score_resume(resume.extracted_text, job_description)
        resume.ats_score = scoring_result["score"]
        resume.ats_feedback = scoring_result
        resume.save()

        return Response(ResumeSerializer(resume).data)


class InterviewQuestionsView(APIView):
    """
    POST /api/resumes/<id>/interview-questions/
    body: {"num_questions": 8, "provider": "openai" | "llama"}   (both optional)

    Generates AI interview questions tailored to the resume (and job
    description if one was stored), persists them, and returns the list.
    """

    def post(self, request, resume_id):
        try:
            resume = Resume.objects.get(id=resume_id)
        except Resume.DoesNotExist:
            return Response({"error": "Resume not found."}, status=status.HTTP_404_NOT_FOUND)

        num_questions = int(request.data.get("num_questions", 8))
        provider = request.data.get("provider")  # None -> settings.DEFAULT_LLM_PROVIDER

        try:
            questions = generate_interview_questions(
                resume_text=resume.extracted_text,
                job_description=resume.job_description,
                num_questions=num_questions,
                provider=provider,
            )
        except LLMServiceError as exc:
            return Response({"error": str(exc)}, status=status.HTTP_502_BAD_GATEWAY)

        # persist
        created = []
        for q in questions:
            obj = InterviewQuestion.objects.create(
                resume=resume,
                question_text=q["question"],
                category=q.get("category", "general"),
                llm_provider=provider or "openai",
            )
            created.append(obj)

        serializer = InterviewQuestionSerializer(created, many=True)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def get(self, request, resume_id):
        """GET returns previously generated questions for this resume."""
        questions = InterviewQuestion.objects.filter(resume_id=resume_id)
        return Response(InterviewQuestionSerializer(questions, many=True).data)


class ChatbotView(APIView):
    """
    POST /api/resumes/<id>/chat/
    body: {"message": "...", "provider": "openai" | "llama"}   (provider optional)

    Sends the user's message + resume context + prior chat history to the
    LLM, stores both the user message and assistant reply, and returns
    the full updated chat history.
    """

    def post(self, request, resume_id):
        try:
            resume = Resume.objects.get(id=resume_id)
        except Resume.DoesNotExist:
            return Response({"error": "Resume not found."}, status=status.HTTP_404_NOT_FOUND)

        user_message = request.data.get("message", "").strip()
        provider = request.data.get("provider")

        if not user_message:
            return Response({"error": "Field 'message' is required."}, status=status.HTTP_400_BAD_REQUEST)

        history_qs = ChatMessage.objects.filter(resume=resume).order_by("created_at")
        history = [{"role": m.role, "content": m.content} for m in history_qs]

        try:
            reply_text = get_chatbot_reply(
                resume_text=resume.extracted_text,
                chat_history=history,
                new_message=user_message,
                provider=provider,
            )
        except LLMServiceError as exc:
            return Response({"error": str(exc)}, status=status.HTTP_502_BAD_GATEWAY)

        ChatMessage.objects.create(resume=resume, role="user", content=user_message)
        ChatMessage.objects.create(resume=resume, role="assistant", content=reply_text)

        updated_history = ChatMessage.objects.filter(resume=resume).order_by("created_at")
        return Response(ChatMessageSerializer(updated_history, many=True).data, status=status.HTTP_201_CREATED)

    def get(self, request, resume_id):
        """GET returns the full chat history for this resume."""
        history = ChatMessage.objects.filter(resume_id=resume_id).order_by("created_at")
        return Response(ChatMessageSerializer(history, many=True).data)


class ResumeDetailView(APIView):
    """GET /api/resumes/<id>/  — fetch a single resume's full data."""

    def get(self, request, resume_id):
        try:
            resume = Resume.objects.get(id=resume_id)
        except Resume.DoesNotExist:
            return Response({"error": "Resume not found."}, status=status.HTTP_404_NOT_FOUND)
        return Response(ResumeSerializer(resume).data)
