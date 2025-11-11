"""
API token management views
"""

from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from .api_tokens import APIToken


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def list_api_tokens(request):
    """List user's API tokens"""

    if not request.user.is_pro:
        return Response(
            {'error': 'API access is only available for PRO users'},
            status=status.HTTP_403_FORBIDDEN
        )

    tokens = APIToken.objects.filter(user=request.user)

    data = []
    for token in tokens:
        data.append({
            'id': token.id,
            'name': token.name,
            'token': token.token[:8] + '...',  # Show only first 8 chars
            'calls_made': token.calls_made,
            'calls_limit': token.calls_limit,
            'is_active': token.is_active,
            'last_used_at': token.last_used_at,
            'created_at': token.created_at,
        })

    return Response(data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_api_token(request):
    """Create a new API token"""

    if not request.user.is_pro:
        return Response(
            {'error': 'API access is only available for PRO users'},
            status=status.HTTP_403_FORBIDDEN
        )

    name = request.data.get('name', 'API Token')

    # Limit to 5 tokens per user
    if request.user.api_tokens.count() >= 5:
        return Response(
            {'error': 'Maximum 5 API tokens allowed per user'},
            status=status.HTTP_400_BAD_REQUEST
        )

    token = APIToken.objects.create(user=request.user, name=name)

    return Response({
        'id': token.id,
        'name': token.name,
        'token': token.token,  # Show full token only on creation
        'calls_limit': token.calls_limit,
        'created_at': token.created_at,
        'message': 'Save this token securely. You will not be able to see it again.'
    }, status=status.HTTP_201_CREATED)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_api_token(request, token_id):
    """Delete an API token"""

    try:
        token = APIToken.objects.get(id=token_id, user=request.user)
        token.delete()
        return Response({'message': 'API token deleted successfully'})
    except APIToken.DoesNotExist:
        return Response(
            {'error': 'API token not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def regenerate_api_token(request, token_id):
    """Regenerate an existing API token"""

    try:
        token = APIToken.objects.get(id=token_id, user=request.user)
        token.token = APIToken.generate_token()
        token.calls_made = 0
        token.save()

        return Response({
            'id': token.id,
            'name': token.name,
            'token': token.token,  # Show full token only on regeneration
            'message': 'Token regenerated successfully. Update your applications with the new token.'
        })
    except APIToken.DoesNotExist:
        return Response(
            {'error': 'API token not found'},
            status=status.HTTP_404_NOT_FOUND
        )


# API Token Authentication Middleware
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed


class APITokenAuthentication(BaseAuthentication):
    """
    Custom authentication class for API tokens
    Usage: Add 'Authorization: Token YOUR_API_TOKEN' header to requests
    """

    def authenticate(self, request):
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')

        if not auth_header.startswith('Token '):
            return None

        token_key = auth_header.split('Token ')[1]

        try:
            token = APIToken.objects.select_related('user').get(
                token=token_key,
                is_active=True
            )
        except APIToken.DoesNotExist:
            raise AuthenticationFailed('Invalid API token')

        if not token.user.is_pro:
            raise AuthenticationFailed('API access requires PRO subscription')

        if not token.can_make_call():
            raise AuthenticationFailed('API call limit exceeded or token expired')

        # Increment usage counter
        token.increment_usage()

        return (token.user, token)
