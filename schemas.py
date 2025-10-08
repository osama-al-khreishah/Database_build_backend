from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Dict
from datetime import datetime
from enum import Enum

# ENUMS # role must always be one of these values, no exceptions. / if its defined in the models.py : skip it and put the role string directly
class RoleEnum(str, Enum):
    student = "student"
    teacher = "teacher"
    admin   = "admin"

# USER SCHEMAS # base schema shared by UserCreate & UserResponse
class UserBase(BaseModel):
    First_name: str
    Last_name : str
    email     : EmailStr
    role      : RoleEnum   # <-- or put str 

# used when creating a new user (sign up) # note : request must contain raw password (not hashed)
class UserCreate(UserBase):
    password: str   # <-- hash this in the route before saving (assuming jeneen team wont handle this part.. we will edit it later)

# used when updating a user # note: all fields are optional so you can update just one
class UserUpdate(BaseModel):
    First_name: Optional[str]      = None
    Last_name : Optional[str]      = None
    email     : Optional[EmailStr] = None
    #password  : Optional[str]      = None  


class PassUpdate (BaseModel):
    password : Optional[str] = None
    
# used when returning user info to the client # note: password is never included in responses
class UserResponse(BaseModel):
    user_id   : int
    First_name: str
    Last_name : str
    email     : EmailStr
    role      : RoleEnum
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True   # <-- allows direct conversion from SQLAlchemy model

# AUTH (LOGIN) # request body for login
class LoginRequest(BaseModel):
    email   : EmailStr
    password: str
# response returned after login # note: implement JWT or session token inside routes
class LoginResponse(BaseModel):
    access_token: str
    token_type  : str = "bearer" # <-- frontend will handle this part .. i read ab it we can ask em later
    user        : UserResponse # A5 55555555555555555555555555555555555555555555555555555555555555555555555555555555555555555555555555555555555
   
# SCORES # used to return student scores (list form)
class ScoreResponse(BaseModel):
    Score_id   :int # 55555555555555555
    quiz_id    : int
    student_id :int #5555555555
    score      : float # or int? ,, idk what is put in the models.py 
    class Config:
        orm_mode = True

# COURSE SCHEMAS
class CourseBase(BaseModel):
    topic     : str                           # course title/topic (REQUIRED always)
    start_time: datetime                 # REQUIRED when creating/fetching
    end_time  : datetime   
    #student_id:int                      # REQUIRED when creating/fetching

# when creating a new course (requires teacher_id)
class CourseCreate(CourseBase):
    
    teacher_id : int  
    student_id :int                  # must attach course to a teacher
# when updating a course 
class CourseUpdate(BaseModel):
    topic     : Optional[str] = None         # optional → only send if updating
    start_time: Optional[datetime] = None
    end_time  : Optional[datetime] = None

# what gets returned when fetching course info
class CourseResponse(CourseBase):       # inherits topic, start_time, end_time
    course_id : int
    teacher_id: Optional[int]           # null if teacher deleted or not set
    created_at: datetime                # DB auto-set
    updated_at: datetime                # DB auto-updated

    class Config:
        orm_mode = True                 
# SESSION SCHEMAS # when creating a session (always tied to a course)
class SessionCreate(BaseModel):
    course_id : int
    start_time: datetime
    end_time  : Optional[datetime]
# response schema for sessions
class SessionResponse(BaseModel):
    session_id: int
    course_id : int
    start_time: datetime
    end_time  : Optional[datetime]

    class Config:
        orm_mode = True
# INTERACTION LOG SCHEMAS # request body when logging a new interaction
class LogCreate(BaseModel):
    session_id        : int
    student_id        : int
    teacher_id        : int
    transcription_text: str

# response body when returning logs
class LogResponse(BaseModel):
    log_id            : int
    session_id        : int
    student_id        : int
    teacher_id        : int
    transcription_text: str
    timestamp         : datetime

    class Config:
        orm_mode = True

##PART AL QAISI ...  #1. File Creation Schema
class FileCreate(BaseModel):
    original_name: str
    mime_type    : str
    storage_path : str
    size_bytes   : int
    checksum     : str
    teacher_id   : int

# teacher_id will be extracted from the authenticated user's token
#2. File Response Schema

class FileResponse(BaseModel):
    id           : int
    teacher_id   : Optional[int]  # Can be null if teacher was deleted
    original_name: str
    mime_type    : str
    storage_path : str
    size_bytes   : int
    status       : str  # "pending", "processing", "completed", "failed"
    uploaded_at  : datetime
    checksum     : str
    
    class Config:
        orm_mode = True
# 3. Quiz Creation Schema
class QuizCreate(BaseModel):
    session_id  : int
    teacher_id  : int
    title       : str
    storage_path: str
# This will create both a File record and a QuizMetadata record
#4. Quiz Response Schema
class QuizResponse(BaseModel):
    quiz_id     : int
    session_id  : int
    teacher_id  : int
    title       : str
    storage_path: str
    # Include file info since quiz is a special type of file
    file_id      : int
    original_name: str
    mime_type    : str
    size_bytes   : int
    status       : str
    uploaded_at  : datetime
    
    class Config:
        orm_mode = True
# 5. File/Quiz Deletion Schema
class FileDeleteResponse(BaseModel):
    message                : str
    deleted_file_id        : int
    deleted_related_records: List[str]  # e.g., ["file_metadata", "parsers", "document"]
# 6. File Metadata Creation Schema
class FileMetadataCreate(BaseModel):
    file_id: int
    key    : str
    value  : str
# 7. File Metadata Response Schema
class FileMetadataResponse(BaseModel):
    id        : int
    file_id   : int
    key       : str
    value     : str
    created_at: datetime
    
    class Config:
        orm_mode = True



#=======================================================
#teacher
class TeacherProfileResponse(BaseModel):
    teacher_id      : int
    user_id         : int
    assigned_classes: Optional[dict] = None
    created_at      : datetime
    updated_at      : datetime

    class Config:
        orm_mode = True
#student
class StudentProfileResponse(BaseModel):
    student_id: int
    user_id   : int
   #name      : str
   #grade     : Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True
class StudentPerformanceResponse(BaseModel):
    score_id  : int
    student_id: int
    quiz_id   : int
    score     : int

    class Config:
        orm_mode = True


class QuizResponse(BaseModel):
    quiz_id   : int
    session_id: int

    class Config:
        orm_mode = True


class QuizAnalyticsResponse(BaseModel):
    total_quizzes: int
    average_score: float

# SCORE
class ScoreCreate(BaseModel):
    quiz_id   : int
    student_id: int
    score     : float


class ScoreResponse(BaseModel):
    score_id  : int
    quiz_id   : int
    student_id: int
    score     : float

    class Config:
        orm_mode = True

# DSAR

class DSARCreate(BaseModel):
    request_type: str


class DSARResponse(BaseModel):
    request_id  : int
    user_id     : int
    request_type: str
    status      : str

    class Config:
        orm_mode = True

class PasswordChangeRequest(BaseModel) :
    old_password        : str = Field(...,min_length=6)
    new_password        : str = Field(...,min_length=8)
    new_password_confirm: str | None = None

class PasswordChangeResponse(BaseModel) :
    detail: str = 'Password updated successfully'

class File(BaseModel):
    
    id            : int
    teacher_id    : int
    original_name : str
    mime_type     : str
    storage_path  : str
    size_bytes    : int
    status        : str
    uploaded_at   : datetime
    checksum      : str

class LanguageEnum(str, Enum):
    arabic  = "ar"
    english = "en"
    mix     = "mixed"
class Document(BaseModel):
    file_id: int
    language: LanguageEnum

# ---------- Response ----------
class DocumentResponse(BaseModel):
    id        : int
    file_id   : int
    language  : LanguageEnum
    created_at: datetime

    class Config:
        orm_mode = True

class ErrorLog_Request(BaseModel):
    stage        : str
    message      : str
    file_id      : int

class ErrorLogResponse(BaseModel):
    id           : int
    stage        : str
    message      : str
    file_id      : int

    class Config:
        orm_mode = True