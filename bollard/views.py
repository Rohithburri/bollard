from rest_framework.decorators import api_view
from rest_framework.response import Response
from .ai_service import process_ai_command

@api_view(["POST"])
def voice_assistant(request):
    message = request.data.get("message", "")

    if not message:
        return Response({
            "success": False,
            "reply": "Message is required"
        }, status=400)

    result = process_ai_command(message)

    return Response({
        "success": True,
        "user_message": message,
        "intent": result["intent"],
        "reply": result["reply"],
        "state": result["state"],
    })