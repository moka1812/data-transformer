from fastapi import FastAPI

from app.api import endpoints
from app.exceptions import register_exception_handlers
from app.rate_limit import setup_rate_limiting

app = FastAPI()

# Setup rate limiting
setup_rate_limiting(app)

register_exception_handlers(app)

app.include_router(endpoints.router)
