from src.db.models import User
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select
from .schemas import UserCreateModel
from .utils import generate_password_hash



class UserService():
    async def get_user_by_email(self, email:str, session:AsyncSession):
        statement = select(User).where(User.email == email)
        
        result = await session.exec(statement)
        
        user = result.first()
        
        return user
    
    async def get_user_by_username(self, user_name:str, session:AsyncSession):
        statement = select(User).where(User.username == user_name)
        
        result = await session.exec(statement)
        
        user = result.first()
        
        return user
    
    # i added this method to count users for assigning admin role to the first user
    async def get_total_user_count(self, session:AsyncSession):
        statement = select(User)
        
        result = await session.exec(statement)
        
        users = result.all()
        
        return len(users)
    
    
    async def user_exists(self, email:str, user_name:str, session:AsyncSession):
        valid_mail = await self.get_user_by_email(email, session)
        valid_user_name = await self.get_user_by_username(user_name, session)
        
        if valid_mail == None and valid_user_name == None:
            return False
        
        return True
    
    async def create_user(self, user_data:UserCreateModel, session:AsyncSession):
        user_data_dict = user_data.model_dump()
        
        new_user = User(**user_data_dict)
        
        new_user.password_hash = generate_password_hash(user_data_dict['password_hash'])
        
        number_of_users = await self.get_total_user_count(session)
        
        print(f"number of existing users: {number_of_users}")
        
        if number_of_users < 1:
            new_user.role = "Admin"
        else:
            new_user.role = "user"
        
        session.add(new_user)
        
        await session.commit()
        
        return new_user
    
    
       
    async def update_user(self, user:User, user_data:dict, session:AsyncSession):
        for k, v in user_data.items():
            setattr(user, k, v)
            
        await session.commit()
            
        return user