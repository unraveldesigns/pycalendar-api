# noqa: N818
# ------ Client HTTP -----
class CalendarAPIError(Exception):
    """Base class of the exceptions raised by the Calendar API client"""

class CalendarAPIClientError(CalendarAPIError):
    """The API answered with an error status (>= 400), or with a body which is not a valid JSON"""

class CalendarAPIAuthError(CalendarAPIClientError):
    """The API rejected the API key (status 401 or 403)"""

class CalendarAPIStructError(CalendarAPIError):
    """The model could not be built from the JSON response"""

class CalendarAPIParamError(CalendarAPIError):
    """Invalid parameters, rejected by the client before any request is sent"""

class CalendarAPIConfigError(CalendarAPIError):
    """Base class of the client configuration errors"""

ERROR_MESSAGE = "The response has no error message under the key {error_key}.\nstatus_code={status_code}\ntext_body={text_body}\nurl={url}"

def default_message(response, error_key: str='detail') -> str:
    return ERROR_MESSAGE.format(
        error_key=error_key, status_code=response.status_code,
        text_body=response.text, url=response.url
    )
