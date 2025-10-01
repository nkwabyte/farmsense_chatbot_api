from rest_framework import status
from rest_framework.response import Response
from rest_framework.decorators import api_view

@api_view(['GET'])
def home_api_view(request, *args, **kwargs):
    return Response(
        {
            "message": "Welcome to the Sesa Project API",
            "status": "success",
            "code": status.HTTP_200_OK,
            "data": None,
        },
        status=status.HTTP_200_OK,
    )