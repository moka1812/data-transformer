from fastapi import Request
from fastapi.responses import JSONResponse


class TransformationNotFound(Exception):
    def __init__(self, name: str):
        self.name = name
        self.message = f"Unknown transformation: {name}"
        super().__init__(self.message)


class TransformationDisabled(Exception):
    def __init__(self, name: str):
        self.name = name
        self.message = f"Transformation '{name}' is disabled"
        super().__init__(self.message)


class InvalidPipelineFormat(Exception):
    def __init__(self, details: str):
        self.details = details
        self.message = f"Invalid pipeline format: {details}"
        super().__init__(self.message)


class InvalidCSVFile(Exception):
    def __init__(self, details: str):
        self.details = details
        self.message = f"Invalid CSV file: {details}"
        super().__init__(self.message)


class RedisConnectionError(Exception):
    def __init__(self, details: str):
        self.details = details
        self.message = f"Redis connection error: {details}"
        super().__init__(self.message)


class AuthenticationError(Exception):
    def __init__(self, details: str):
        self.details = details
        self.message = f"Authentication error: {details}"
        super().__init__(self.message)


def register_exception_handlers(app):
    @app.exception_handler(TransformationNotFound)
    async def transformation_not_found_handler(
        request: Request, exc: TransformationNotFound
    ):
        return JSONResponse(status_code=400, content={"error": exc.message})

    @app.exception_handler(TransformationDisabled)
    async def transformation_disabled_handler(
        request: Request, exc: TransformationDisabled
    ):
        return JSONResponse(status_code=400, content={"error": exc.message})

    @app.exception_handler(InvalidPipelineFormat)
    async def invalid_pipeline_format_handler(
        request: Request, exc: InvalidPipelineFormat
    ):
        return JSONResponse(
            status_code=400, content={"error": exc.message, "details": exc.details}
        )

    @app.exception_handler(InvalidCSVFile)
    async def invalid_csv_file_handler(request: Request, exc: InvalidCSVFile):
        return JSONResponse(
            status_code=400, content={"error": exc.message, "details": exc.details}
        )

    @app.exception_handler(RedisConnectionError)
    async def redis_connection_error_handler(
        request: Request, exc: RedisConnectionError
    ):
        return JSONResponse(
            status_code=500, content={"error": exc.message, "details": exc.details}
        )

    @app.exception_handler(AuthenticationError)
    async def authentication_error_handler(request: Request, exc: AuthenticationError):
        return JSONResponse(
            status_code=401,
            content={"error": exc.message, "details": exc.details},
            headers={"WWW-Authenticate": "Bearer"},
        )
