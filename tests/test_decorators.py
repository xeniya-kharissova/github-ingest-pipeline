from unittest.mock import MagicMock, patch
import requests
from src.decorators import retry
import pytest


#fake HTTP error 

def create_fake_response(status_code : int, headers : dict | None = None):
    fake_response = MagicMock()
    fake_response.status_code = status_code
    fake_response.headers = headers or {}
    err = requests.HTTPError("rate_limit", response = fake_response)
    return err


#fake function to test retry decorator
# @retry(retries=3, delay=2)
# def create_fake_function_to_test_retry(error : requests.HTTPError | None = None, status_code : int, headers : dict | None = None) -> None:
#     fake_func = MagicMock(side_effect = [error, "ok"])
#     def wrapped(fake_func) -> function:
#         return fake_func()

def test_retry_decorator_success() -> None:
    fake_func = MagicMock(return_value = "ok")
    @retry(retries=3, delay=2)
    def wrapped():
        return fake_func()
    with patch("src.decorators.time.sleep") as mock_sleep:
        result = wrapped()
        
    assert result=="ok"
    assert fake_func.call_count == 1
    assert mock_sleep.call_count ==0
    mock_sleep.assert_not_called()

def test_retryable_response_error_after_sucess() -> None:
    error = create_fake_response(429, {"Retry-After": "10"})
    fake_func = MagicMock(side_effect = [error, "ok"])
    @retry(retries=3, delay=2)
    def wrapped():
        return fake_func()
    with patch("src.decorators.time.sleep") as mock_sleep:
        result = wrapped()   
    assert result =="ok"
    assert mock_sleep.call_count == 1
    mock_sleep.assert_called_once_with(10.0)
    assert fake_func.call_count == 2

def test_retryable_response_all_attempts_failed() -> None:
    error = create_fake_response(500, {})
    fake_func = MagicMock(side_effect = [error, error, error])
    @retry(retries=3, delay=2)
    def wrapped():
        return fake_func()
    with pytest.raises(requests.HTTPError):
        with patch("src.decorators.time.sleep") as mock_sleep:
            wrapped()
    assert fake_func.call_count == 3
    assert mock_sleep.call_count == 2
    mock_sleep.assert_any_call(2) 
    mock_sleep.assert_any_call(4) 

def test_non_retryable_response() -> None:
    error = create_fake_response(404, None)
    fake_func = MagicMock(side_effect = [error, "ok"])
    @retry(retries=3, delay=2)
    def wrapped():
        return fake_func()
    with patch("src.decorators.time.sleep") as mock_sleep:
        with pytest.raises(requests.HTTPError):
            wrapped()
    mock_sleep.assert_not_called() 
    assert fake_func.call_count == 1
    


