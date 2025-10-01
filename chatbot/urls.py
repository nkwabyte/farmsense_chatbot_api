from django.urls import path
from .views import chatbot_view, summarize_pdf_content, format_farmer_report, answer_questions_from_json

urlpatterns = [
    path("chatbot/", chatbot_view, name="chatbot"),
    path("summarize/", summarize_pdf_content, name="summarize_content"),
    path("format-report/", format_farmer_report, name="format_farmer_report"),
    path("answer-questions/", answer_questions_from_json, name="answer_questions_from_json"),
]