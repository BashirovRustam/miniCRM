from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.base import get_session
from app.modules.user.crud import get_user_crud
from app.modules.user.schemas import UserRead

router = APIRouter()


@router.get("/", response_model=List[UserRead])
async def get_users(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_session)
):
    crud = get_user_crud(db)
    users = await crud.get_all(skip=skip, limit=limit)
    return users


@router.get("/{user_id}", response_model=UserRead)
async def get_user(
    user_id: int,
    db: AsyncSession = Depends(get_session)
):
    crud = get_user_crud(db)
    user = await crud.get_by_id(user_id)
    return user
