from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from uuid import UUID

# Use the same secret key you used in Identity Service
SECRET_KEY = "CHANGE_THIS_TO_A_REAL_SECRET_IN_PROD"
ALGORITHM = "HS256"

# Point to the NEW Identity Service
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="http://localhost:8010/token")

class CurrentUser:
    def __init__(self, id: UUID, username: str):
        self.id = id
        self.username = username

async def get_current_user(token: str = Depends(oauth2_scheme)) -> CurrentUser:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        user_id_str: str = payload.get("uid") # Extract the UUID
        
        if username is None or user_id_str is None:
            raise credentials_exception
            
        return CurrentUser(id=UUID(user_id_str), username=username)
        
    except JWTError:
        raise credentials_exception