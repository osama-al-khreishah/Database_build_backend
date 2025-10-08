from   sqlalchemy.orm import Session as DBSession
from   sqlalchemy.exc import IntegrityError
from   typing import List, Optional, Dict, Any
from   datetime import datetime, timedelta
from   fastapi import HTTPException, status
import json
from   models import File as FFF 
from   models import Document as DDD 
from   schemas import File as FFFF
from   models import *
from   schemas import *
from   security import get_password_hash,verify_password

class UserService:
    @staticmethod
    def create_user (db : DBSession, email:str,role:str, password: str,First_name:str,Last_name:str) -> User:
        password_hash = get_password_hash(password)
        # generate user name
        base_username = email.split('@')[0]
        user_name     = base_username
        counter       = 1
        max_attempts  = 1000
        
        while UserService.get_user_by_user_name(db, user_name) and counter <= max_attempts:
        
            user_name =f"{base_username} {counter}"
            counter  += 1
        
        if counter > max_attempts:
            raise Exception("Could not generate a unique username")

        user = User(email=email, role=role, password_hash=password_hash,First_name=First_name,Last_name=Last_name, user_name=user_name)
        
        db.add(user)
        db.commit()
        db.refresh(user)
        return user
         
    @staticmethod

    def delete_user(db: DBSession, user_id: int):
        user = db.query(User).filter(User.user_id == user_id).first()
        
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        # --- TEACHER side ---
        if user.teacher_profile:
            tid = user.teacher_profile.teacher_id

            # Files and their children (assets/metadata/documents)
            file_ids = [fid for (fid,) in db.query(File.id).filter(File.teacher_id == tid).all()]
            if file_ids:
               # db.query(Asset).filter(Asset.file_id.in_(file_ids)).delete(synchronize_session=False)
                db.query(FileMetadata).filter(FileMetadata.file_id.in_(file_ids)).delete(synchronize_session=False)
                db.query(Document).filter(Document.file_id.in_(file_ids)).delete(synchronize_session=False)
                db.query(File).filter(File.id.in_(file_ids)).delete(synchronize_session=False)

            # Courses by this teacher → sessions → logs/quizzes/scores
            course_ids = [cid for (cid,) in db.query(course_info.course_id).filter(course_info.teacher_id == tid).all()]
            if course_ids:
                session_ids = [sid for (sid,) in db.query(Session.session_id).filter(Session.course_id.in_(course_ids)).all()]
                if session_ids:
                    db.query(InteractionLog).filter(InteractionLog.session_id.in_(session_ids)).delete(synchronize_session=False)
                    db.query(Quiz).filter(Quiz.session_id.in_(session_ids)).delete(synchronize_session=False)
                    db.query(Session).filter(Session.session_id.in_(session_ids)).delete(synchronize_session=False)
                db.query(course_info).filter(course_info.course_id.in_(course_ids)).delete(synchronize_session=False)

            # Remove teacher profile
            db.delete(user.teacher_profile)

        # --- STUDENT side ---
        if user.student_profile:
            sid = user.student_profile.student_id
            db.query(Scores).filter(Scores.student_id == sid).delete(synchronize_session=False)
            db.query(Quiz).filter(Quiz.student_id == sid).delete(synchronize_session=False)
            db.query(InteractionLog).filter(InteractionLog.student_id == sid).delete(synchronize_session=False)

            # Courses where this student is enrolled → sessions → logs
            course_ids = [cid for (cid,) in db.query(course_info.course_id).filter(course_info.student_id == sid).all()]
            if course_ids:
                session_ids = [sid_ for (sid_,) in db.query(Session.session_id).filter(Session.course_id.in_(course_ids)).all()]
                if session_ids:
                    db.query(InteractionLog).filter(InteractionLog.session_id.in_(session_ids)).delete(synchronize_session=False)
                    db.query(Session).filter(Session.session_id.in_(session_ids)).delete(synchronize_session=False)
                db.query(course_info).filter(course_info.course_id.in_(course_ids)).delete(synchronize_session=False)

            # Remove student profile
            db.delete(user.student_profile)

        # DSAR requests tied to this user
        db.query(DSARRequest).filter(DSARRequest.user_id == user.user_id).delete(synchronize_session=False)

        # Finally: delete the user
        try:
            db.delete(user)
            db.commit()
            return {"detail": f"User {user_id} deleted"}
        except IntegrityError as e:
            db.rollback()
            raise HTTPException(status_code=409, detail=f"Delete blocked by FK constraints: {str(e)}")
    @staticmethod
    def get_user_by_user_name(db:DBSession, username:str) -> Optional[User]:
        return db.query(User).filter(User.user_name == username).first()
    
    @staticmethod 
    def get_user_by_email(db:DBSession,email:str) -> Optional[User]:
        return db.query(User).filter(User.email == email).first()
    
    @staticmethod
    def authenticate_user(db: DBSession ,email:str, password: str) -> Optional[User]:
        user = UserService.get_user_by_email(db,email)
        
        if user and verify_password(password,user.password_hash):
            return user
        return None

    @staticmethod
    def update_user_role(db: DBSession, user_id:int ,new_role:str) -> Optional[User]:
        user = db.query(User).filter(User.user_id == user_id).first()
        
        if user : 
            user.role = new_role
            user.updated_at = datetime.utcnow()
            db.commit()
            db.refresh(user)
        return user
    @staticmethod
    def change_password(db: DBSession, user_id: int, old_password: str, new_password: str) -> None:
        user = db.query(User).filter(User.user_id == user_id).first()
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        if not verify_password(old_password, user.password_hash):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Old password is incorrect")

        if verify_password(new_password, user.password_hash):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="New password must be different")

        user.password_hash = get_password_hash(new_password)
        user.updated_at = datetime.utcnow()
        db.add(user)
        db.commit()
class TeacherService : 
    @staticmethod
    
    def create_teacher_profile(db : DBSession, user_id:int) -> TeacherProfile:
        profile = TeacherProfile(user_id = user_id)
        db.add(profile)
        db.commit()
        db.refresh(profile)
        return profile
    
    @staticmethod
    def get_teacher_by_user_id(db : DBSession , user_id:int) -> Optional[TeacherProfile]:
        return db.query(TeacherProfile).filter(TeacherProfile.user_id == user_id).first()
    
    @staticmethod
    def get_teacher_files2(db: DBSession, teacher_id: int) -> List[FFF]:
        return db.query(FFF).filter(FFF.teacher_id == teacher_id).all()
    
class StudentService:
    
    @staticmethod
    def create_student_profile(db:DBSession, user_id: int) -> StudentProfile:
        profile = StudentProfile(user_id = user_id)
        db.add(profile)
        db.commit()
        db.refresh(profile)
        return profile
    
    @staticmethod
    def get_student_by_user_id(db:DBSession, user_id:int )-> Optional[StudentProfile]:
        return db.query(StudentProfile).filter(StudentProfile.user_id == user_id).first()
    
    @staticmethod
    def get_student_performance(db: DBSession, student_id: int) -> Dict[str, Any]:
        student = db.query(StudentProfile).filter(StudentProfile.student_id == student_id).first()
        if not student:
            return {}
        
        quizzes = db.query(Quiz).filter(Quiz.student_id == student_id).all()        
        interactions = db.query(InteractionLog).filter(InteractionLog.student_id == student_id).count()
        scores = db.query(Scores).filter(Scores.student_id == student_id).all()
        
        return {
            "student_name"      : f"{student.user.First_name} {student.user.Last_name}",
            "scores"            : [{"quiz_id": s.quiz_id, "score": s.score} for s in scores],
            "total_quizzes"     : len(quizzes),
            "total_interactions": interactions,
            "quiz_history"      : [quiz.quiz_data for quiz in quizzes]
        }

class CourseService:
    @staticmethod
    def create_course(db: DBSession, teacher_id: int, student_id: int, topic: str,start_time: datetime, end_time: datetime) -> course_info:
        course = course_info(teacher_id=teacher_id,student_id=student_id,topic=topic,start_time=start_time,end_time=end_time)
        db.add(course)
        db.commit()
        db.refresh(course)
    
        return course
    
    @staticmethod
    def get_teacher_courses(db: DBSession, teacher_id: int) -> List[course_info]:
        return db.query(course_info).filter(course_info.teacher_id == teacher_id).all()
    
    @staticmethod
    def get_student_courses(db: DBSession, student_id: int) -> List[course_info]:
        return db.query(course_info).filter(course_info.student_id == student_id).all()
    
class SessionService :
    @staticmethod
    def start_session(db:DBSession, course_id: int) -> Session:
        session = Session(start_time=datetime.utcnow(), course_id=course_id)
        db.add(session)
        db.commit()
        db.refresh(session)
        return session
    
    @staticmethod
    def end_session(db:DBSession , session_id:int) -> Optional[Session]:
        session = db.query(Session).filter(Session.session_id == session_id).first()
        if session :
            session.end_time = datetime.utcnow()
            db.commit()
            db.refresh(session)
        return session
    
    @staticmethod
    def get_active_session(db : DBSession) -> List[Session]:
        return db.query(Session).filter(Session.end_time.is_(None)).all()
    
    @staticmethod
    def log_interaction(db:DBSession, session_id:int,student_id:int,teacher_id:int, transcription_text: str) -> InteractionLog:
        log = InteractionLog(
            session_id=session_id,
            teacher_id=teacher_id,
            student_id=student_id,
            transcription_text=transcription_text
        )
        db.add(log)
        db.commit()
        db.refresh(log)
        return log

class QuizService :
    @staticmethod
    def create_quiz(db:DBSession, session_id:int,student_id:int, quiz_data: Dict) -> Quiz:
        quiz = Quiz(
            session_id=session_id,
            student_id=student_id,
            quiz_data =json.dumps(quiz_data)  # Convert dict to string
        )
        db.add(quiz)
        db.commit()
        db.refresh(quiz)
        return quiz
 
    @staticmethod
    def get_student_quizzes(db: DBSession, student_id: int) -> List[Quiz]:
        return db.query(Quiz).filter(Quiz.student_id == student_id).all()
    
    @staticmethod
    def get_quiz_analytics(db: DBSession, student_id: int = None) -> Dict[str, Any]:
        query = db.query(Quiz)
        
        if student_id:
            query = query.filter(Quiz.student_id == student_id)
        
        quizzes = query.all()
        
        total_quizzes = len(quizzes)
        if total_quizzes == 0:
            return {"total_quizzes": 0}
        
        scores = []
        for quiz in quizzes:
            try:
                quiz_dict = json.loads(quiz.quiz_data)
                if isinstance(quiz_dict, dict) and 'score' in quiz_dict:
                    scores.append(quiz_dict['score'])
            except:
                continue
        
        avg_score = sum(scores) / len(scores) if scores else 0
        
        return {
            "total_quizzes": total_quizzes,
            "average_score": avg_score,
            "score_history": scores
        }

class ScoresService:
    @staticmethod
    def create_score(db: DBSession, quiz_id: int, student_id: int, score: float) -> Scores:
        score_record  = Scores(
            quiz_id   =quiz_id,
            student_id=student_id,
            score     =score
        )
        db.add(score_record)
        db.commit()
        db.refresh(score_record)
        return score_record
    
    @staticmethod
    def get_student_scores(db: DBSession, student_id: int) -> List[Scores]:
        return db.query(Scores).filter(Scores.student_id == student_id).all()



class DSARService:
    @staticmethod
    def create_dsar_request(db: DBSession, user_id: int, request_type: str) -> DSARRequest:
        request = DSARRequest(user_id=user_id,request_type=request_type,status='pending')
        db.add(request)
        db.commit()
        db.refresh(request)
        return request
    
    @staticmethod
    def update_dsar_status(db: DBSession, request_id: int, status: str,admin_id: int = None) -> Optional[DSARRequest]:
        request = db.query(DSARRequest).filter(DSARRequest.request_id == request_id).first()
        if request:
            request.status = status
            request.admin_id = admin_id
            if status == 'completed':
                request.completed_at = datetime.utcnow()
            db.commit()
            db.refresh(request)
        return request
    
    @staticmethod
    def get_user_data_export(db: DBSession, user_id: int) -> Dict[str, Any]:
        user = db.query(User).filter(User.user_id == user_id).first()
        if not user:
            return {}
        
        data = {
            "user": {
                "email"     : user.email,
                "role"      : user.role,
                "created_at": user.created_at.isoformat() if user.created_at else None
            }
        }
        
        if user.teacher_profile:
            teacher = user.teacher_profile
            data["teacher_profile"] = {
                "teacher_id": teacher.teacher_id,
                "created_at": teacher.created_at.isoformat() if teacher.created_at else None
            }
            
            files = db.query(File).filter(File.teacher_id == teacher.teacher_id).all()
            data["files"] = [
                {
                    "original_name": f.original_name,
                    "mime_type"    : f.mime_type,
                    "size_bytes"   : f.size_bytes,
                    "uploaded_at"  : f.uploaded_at.isoformat() if f.uploaded_at else None
                }
                for f in files
            ]
        
        if user.student_profile:
            student = user.student_profile
            data["student_profile"] = {
                "name": f"{user.First_name} {user.Last_name}",
                "student_id": student.student_id,
                "created_at": student.created_at.isoformat() if student.created_at else None
            }
            
            interactions = db.query(InteractionLog).filter(InteractionLog.student_id == student.student_id).all()
            quizzes = db.query(Quiz).filter(Quiz.student_id == student.student_id).all()
            scores = db.query(Scores).filter(Scores.student_id == student.student_id).all()
            
            data["interactions"] = [
                {
                    "transcription_text": i.transcription_text,
                    "timestamp": i.timestamp.isoformat() if i.timestamp else None
                }
                for i in interactions
            ]
            
            data["quizzes"] = [
                {
                    "quiz_data": q.quiz_data
                }
                for q in quizzes
            ]
            
            data["scores"] = [
                {
                    "quiz_id": s.quiz_id,
                    "score": s.score
                }
                for s in scores
            ]
        
        return data
class FileService :
    @staticmethod
    def get_file(file_id: int, db: DBSession) -> File | None:
        """REturns File ORM object with id file_id or None"""
        try:
            file_record = db.query(File).filter(File.id == file_id).first()
            return file_record
        except Exception as e:
            db.rollback()
            raise

    @staticmethod
    def create_file_record(db: DBSession, teacher_id: int, original_name: str,mime_type: str, storage_path: str, size_bytes: int,checksum: str = None) -> File:
        file_record   = File(teacher_id=teacher_id,original_name=original_name,mime_type=mime_type,storage_path=storage_path,size_bytes=size_bytes,checksum=checksum,status='uploaded')
        db.add(file_record)
        db.commit()
        db.refresh(file_record)
        return file_record
    
    @staticmethod
    def add_file_metadata(db: DBSession, file_id: int, metadata: Dict[str, str]):
        for key, value in metadata.items():
            meta = FileMetadata(file_id=file_id, key=key, value=value)
            db.add(meta)
        db.commit()
    
    @staticmethod
    def create_document(db: DBSession, file_id: int, language: str = None) -> Document:
        document = Document(file_id=file_id, language=language)
        db.add(document)
        db.commit()
        db.refresh(document)
        return document
    
    @staticmethod # ,actor_user_id: int
    def update_file(db: DBSession ,payload: FFFF) -> dict :
        file_obj = db.query(FFF).filter(FFF.id == payload.id).first()
        if not file_obj :  
            return {"status": "err", "msg": f"File with id {payload.id} is not found."}
        
        file_obj.original_name = payload.original_name
        file_obj.mime_type     = payload.mime_type
        file_obj.storage_path  = payload.storage_path
        file_obj.size_bytes    = payload.size_bytes
        file_obj.status        = payload.status
        file_obj.checksum      = payload.checksum

        db.commit()
        db.refresh(file_obj)

        return {"status": "success", "msg": f"File with id {payload.id} is updated successfully."}
    # THIS IS A HOLY CODE DON`T TOUCH - WARNING !!!!!!!!!!!!!!!!!!!!!!! 
    @staticmethod
    def create_file_service(db: DBSession,teacher_id: int,original_name: str,mime_type: str,storage_path: str,size_bytes: int,checksum: str) -> File:
     try:
        # Create new file record
        new_file = FFF(teacher_id=teacher_id,
                        original_name=original_name,
                        mime_type=mime_type,
                        storage_path=storage_path,
                        size_bytes=size_bytes,
                        status="pending",
                        checksum=checksum)
        
        db.add(new_file)
        db.commit()
        db.refresh(new_file)
        
        return new_file
     except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to create file: {str(e)}")

def setup_test_data(db: DBSession):
    #Set up test data for development
    try:
        # Create test teacher
        teacher_user    = UserService.create_user(db, "teacher@test.com", "teacher", "password123", "Osama", "Khreishah")
        teacher_profile = TeacherService.create_teacher_profile(db, teacher_user.user_id)
        
        # Create test student
        student_user    = UserService.create_user(db, "student@test.com", "student", "password123","Osama", "Khreishah")
        student_profile = StudentService.create_student_profile(db, student_user.user_id)
        
        # Create test course
        course = CourseService.create_course(
            db, teacher_profile.teacher_id, student_profile.student_id, 
            "Math Basics", datetime.utcnow(), datetime.utcnow() + timedelta(hours=1)
        )
        
        # Create test session
        session = SessionService.start_session(db, course.course_id)
        
        # Log some interactions
        SessionService.log_interaction(
            db, session.session_id, student_profile.student_id, teacher_profile.teacher_id, 
            "What is 2+2?"
        )
        
        # Create test quiz
        quiz_data = {
            "questions": [
                {"question": "What is 2+2?", "answer": "4", "user_answer": "4", "correct": True},
                {"question": "What is 3+3?", "answer": "6", "user_answer": "5", "correct": False}
            ],
            "score": 50,
            "total_questions": 2
        }
        quiz = QuizService.create_quiz(db, session.session_id, student_profile.student_id, quiz_data)
        
        # Create score record
        ScoresService.create_score(db, quiz.quiz_id, student_profile.student_id, 50.0)
        
        print("Test data created successfully!")
        print(f"Teacher: {teacher_user.email}")
        print(f"Student: {student_user.email}")
        
    except Exception as e:
        print(f"Error creating test data: {e}")
        db.rollback()

def create_file_metadata_service(db: DBSession,file_id: int,key: str,value: str) -> FileMetadata:
    try:
        # Check if file exists
        file_record = db.query(File).filter(File.id == file_id).first()
        if not file_record:
            raise HTTPException(status_code=404, detail="File not found")
        
        # Create new file metadata record
        new_metadata = FileMetadata(file_id=file_id,key=key,value=value)
        db.add(new_metadata)
        db.commit()
        db.refresh(new_metadata)
        return new_metadata
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to create file metadata: {str(e)}")

def delete_file_service(db: DBSession, file_id: int) -> dict:
    try:
        # Find the file
        file_record = db.query(File).filter(File.id == file_id).first()
        if not file_record:
            raise HTTPException(status_code=404, detail="File not found")
        
        deleted_records = []
        
        # Delete related records (cascade will handle most, but let's track them)
        if file_record.file_metadata:
            deleted_records.append("file_metadata")
        if file_record.parsers:
            deleted_records.append("parsers")
        if file_record.document:
            deleted_records.append("document")
        if file_record.assets:
            deleted_records.append("assets")
        if file_record.parser_runs:
            deleted_records.append("parser_runs")
        
        # Delete the file (cascade will handle related records)
        db.delete(file_record)
        db.commit()
        
        return {
            "message": "File and related records deleted successfully",
            "deleted_file_id": file_id,
            "deleted_related_records": deleted_records
        }
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to delete file: {str(e)}")

def delete_file_metadata_service(db: DBSession, metadata_id: int) -> dict:
    try:
        # Find the metadata record
        metadata_record = db.query(FileMetadata).filter(FileMetadata.id == metadata_id).first()
        if not metadata_record:
            raise HTTPException(status_code=404, detail="File metadata not found")
        
        file_id = metadata_record.file_id
        
        # Delete the metadata record
        db.delete(metadata_record)
        db.commit()
        
        return {"message": "File metadata deleted successfully","deleted_metadata_id": metadata_id,"file_id": file_id}
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to delete file metadata: {str(e)}")

#======================================================== 10/9/2025 

class DocumentService:
    # THIS IS A HOLY CODE DON`T TOUCH - WARNING !!!!!!!!!!!!!!!!!!!!!!! 
    @staticmethod
    def create_document(db: DBSession, doc_data: Document) -> Document:
        new_doc = DDD(
            file_id=doc_data.file_id,
            language=doc_data.language
        )
        db.add(new_doc)
        db.commit()
        db.refresh(new_doc)
        return new_doc
    
class ErrorLogService:
    @staticmethod
    def create_error_log(db: Session, error_data: ErrorLog) -> ErrorLog:
        new_error = ErrorLog(
            stage=error_data.stage,
            message=error_data.message,
            file_id=error_data.file_id
        )
        db.add(new_error)
        db.commit()
        db.refresh(new_error)
        return new_error


#=================================================================================================================================

if __name__ == "__main__":
    from models import DatabaseManager
    
    # Initialize database
    db_manager = DatabaseManager()
    db_manager.create_tables()
    
    # Get session
    db_session = db_manager.get_session()
    
    try:
        # Setup test data
        setup_test_data(db_session)
        
        # Test some services
        print("\n--- Testing Services ---")
        
        # Test user authentication
        user = UserService.authenticate_user(db_session, "student@test.com", "password123")
        if user:
            print(f"Authentication successful for: {user.email}")
            
            # Get student performance
            student = StudentService.get_student_by_user_id(db_session, user.user_id)
            if student:
                performance = StudentService.get_student_performance(db_session, student.student_id)
                print(f"Student performance: {performance}")
        
        # Test quiz analytics
        quiz_stats = QuizService.get_quiz_analytics(db_session)
        print(f"Quiz analytics: {quiz_stats}")
        
    except Exception as e:
        print(f"Error: {e}")
        db_session.rollback()
    finally:
        db_session.close()
