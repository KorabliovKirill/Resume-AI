from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from app.exceptions import UserAlreadyExistsError, InvalidCredentialError
from app.router import router

app = FastAPI()
app.include_router(router)

@app.exception_handler(UserAlreadyExistsError)
async def handle_user_already_exists(request: Request, exc: UserAlreadyExistsError) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": str(exc)})

@app.exception_handler(InvalidCredentialError)
async def handle_invalid_credential_error(request: Request, exc: InvalidCredentialError) -> JSONResponse:
    return JSONResponse(status_code=401, content={"detail": str(exc)})