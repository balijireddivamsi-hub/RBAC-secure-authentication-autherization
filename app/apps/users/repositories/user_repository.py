from sqlalchemy.orm import Session
from app.apps.users.models.user import User

#1. create User
#2. Get user by ID
#3. Get user by Email
#4. get all users
#5. Update User.
#6. Delete User.

class UserRepository:

    #1. Create User
    def create_user(self,db:Session,user_data:dict):
        new_user = User(**user_data)

        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        return new_user
   
    #2. Get user by ID
    def get_user_by_id(self,db:Session,user_id:int):
        return db.query(User).filter(User.user_id==user_id).first()
    #3. Get user by Email
    def get_user_by_email(self,db:Session,email:str):
            return db.query(User).filter(User.email==email).first()
    #4. get all users
    def get_all_users(self,db:Session):
         return db.query(User).all()
    #5. Update User.
    def update_user(self,db:Session,user_id:int,update_data:dict):
        user = self.get_user_by_id(db,user_id)
        if user is None:
              return None
        for key,value in update_data.items():
              setattr(user,key,value)
        db.commit()
        db.refresh(user)
        return user
    #6. Delete User.
    def delete_user(self,db:Session,user_id:int):
            user = self.get_user_by_id(db,user_id)
            if user is None:
                  return None
            db.delete(user)
            db.commit()
            return user
user_repository = UserRepository()



    #db.add()--> adds an object to the session
    #db.coomit()--> Saves changes permanently
    #db.refresh()--> Reloads database-genarated values
    #db.query()--> creates a database query
