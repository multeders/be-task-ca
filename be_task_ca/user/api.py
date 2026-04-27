import hashlib

from fastapi import APIRouter, HTTPException, Depends
from dependency_injector.wiring import inject, Provide

from ..container import Container
from .application.usecases import CreateUserUseCase
from .domain.exceptions import UserAlreadyExistsError, InvalidUserDataError
from .schema import CreateUserRequest, CreateUserResponse

user_router = APIRouter()


@user_router.post("/", response_model=CreateUserResponse)
@inject
async def create_user(
    user_request: CreateUserRequest,
    usecase: CreateUserUseCase = Depends(Provide[Container.create_user_usecase]),
):
    try:
        # Hash the password
        hashed_password = hashlib.sha512(
            user_request.password.encode("UTF-8")
        ).hexdigest()

        user = usecase.execute(
            email=user_request.email,
            first_name=user_request.first_name,
            last_name=user_request.last_name,
            hashed_password=hashed_password,
            shipping_address=user_request.shipping_address or "",
        )
        return CreateUserResponse.from_domain(user)
    except UserAlreadyExistsError as e:
        raise HTTPException(status_code=409, detail=str(e))
    except InvalidUserDataError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error") from e
