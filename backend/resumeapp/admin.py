from django.contrib import admin
from .models import Resume, InterviewQuestion, ChatMessage

admin.site.register(Resume)
admin.site.register(InterviewQuestion)
admin.site.register(ChatMessage)
