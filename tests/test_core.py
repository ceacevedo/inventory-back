def test_exception_handlers():
    from fastapi import FastAPI
    from src.core.exception_handler import AppException, add_exception_handlers
    app = FastAPI()
    add_exception_handlers(app)
    exc = AppException("error", 400)
    assert exc.to_dict()["error"] == "error"
