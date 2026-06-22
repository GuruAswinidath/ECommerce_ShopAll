from rest_framework.views import exception_handler


def shopall_exception_handler(exc, context):
    """Normalizes every error response to the {detail: ...} shape from LLD §5.1."""
    response = exception_handler(exc, context)
    if response is None:
        return response

    if isinstance(response.data, dict) and 'detail' in response.data:
        return response

    response.data = {'detail': response.data}
    return response
