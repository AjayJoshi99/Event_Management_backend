from fastapi import Depends, HTTPException, status
from typing import Annotated

from app.dependencies.dependencies import get_current_user

class PermissionChecker:
    def __init__(self, allowed_roles: list[str]):
        self.allowed_roles = allowed_roles

    def __call__(self, user: Annotated[dict , Depends(get_current_user)]):
        # print("inside permission class ", user)
        if user['role'] not in self.allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have the required permissions"
            )
        return user
