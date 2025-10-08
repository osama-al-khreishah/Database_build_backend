# TeachMe AI - Basic Database Setup API

## Overview
This is a FastAPI-based backend service for the TeachMe AI platform, providing a comprehensive database setup with user management, course management, file handling, and educational content management features.

## Project Structure
```
1.1.1-Basic-Database-Setup/
├── src/
│   ├── api.py                 # Main FastAPI application and route definitions
│   ├── auth.py                # Authentication middleware and user validation
│   ├── config.py              # Application configuration and environment variables
│   ├── database.py            # Database connection and session management
│   ├── models.py              # SQLAlchemy database models and relationships
│   ├── schemas.py             # Pydantic schemas for request/response validation
│   ├── security.py            # Password hashing and JWT token management
│   └── services.py            # Business logic and database operations
|   ├── migrations/
|      ├── env.py              # Alembic migration environment
|      ├── script.py.mako      # Migration script template
|      └── versions/           # Database migration files
|   ├── log/                   # Application logs directory
|   ├── alembic.ini            # Alembic configuration
|   ├── req.txt                # Python dependencies
|   └── README.md              # This documentation file
```

## Architecture
- **Framework**: FastAPI
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Authentication**: JWT tokens with HTTPBearer
- **Security**: Password hashing with bcrypt
- **CORS**: Enabled for cross-origin requests

## Database Models
The system includes the following main entities:

### Core User Models
- **User**: Base user entity with email, role, and authentication
- **TeacherProfile**: Teacher-specific profile linked to User
- **StudentProfile**: Student-specific profile linked to User

### Educational Models
- **course_info**: Course information with teacher and student relationships
- **Session**: Learning sessions within courses
- **InteractionLog**: Logs of student-teacher interactions
- **Quiz**: Quiz data and results
- **Scores**: Student performance scores

### File Management Models
- **File**: File storage and metadata
- **FileMetadata**: Additional file properties
- **Document**: Document processing information
- **Parser**: File parsing configuration
- **ParserRun**: Parser execution logs
- **ErrorLog**: Error tracking for file processing

### Compliance Models
- **DSARRequest**: Data Subject Access Request handling

## API Endpoints

### Authentication Endpoints
- `POST /auth/register` - Register new user (creates teacher/student profile based on role)
- `POST /auth/login` - User login (returns JWT token)

### User Management Endpoints
- `GET /users/me` - Get current user information
- `PUT /users/me` - Update current user profile
- `PUT /users/me/password` - Change user password
- `DELETE /users/me` - Delete current user account

### Teacher Endpoints
- `GET /teachers/profile` - Get teacher profile
- `GET /teachers/courses` - Get teacher's courses
- `GET /teachers/files` - Get teacher's uploaded files

### Student Endpoints
- `GET /students/profile` - Get student profile
- `GET /students/courses` - Get student's enrolled courses
- `GET /students/performance` - Get student performance data
- `GET /students/quizzes` - Get student's quiz history
- `GET /students/scores` - Get student's scores

### Course Management Endpoints
- `POST /courses` - Create new course (teacher only)

### Session Management Endpoints
- `POST /sessions` - Start new session
- `PUT /sessions/{session_id}/end` - End session
- `GET /sessions/active` - Get active sessions

### Interaction Logging Endpoints
- `POST /logs` - Log student-teacher interaction

### Quiz Management Endpoints
- `POST /quizzes` - Create quiz
- `GET /quizzes/analytics` - Get quiz analytics

### Score Management Endpoints
- `POST /scores` - Record student score

### File Management Endpoints
- `POST /create` - Create file record
- `POST /metadata` - Add file metadata
- `GET /{file_id}` - Get file information
- `GET /metadata/{file_id}` - Get file metadata
- `POST /files` - Update file information
- `POST /documents` - Create document from file
- `POST /errorlogs` - Log file processing errors

### DSAR (Data Subject Access Request) Endpoints
- `POST /dsar/request` - Create DSAR request
- `GET /dsar/export` - Export user data

### System Endpoints
- `GET /health` - Health check endpoint

## Configuration
The application uses environment variables for configuration:
- `DATABASE_URL`: PostgreSQL connection string
- `SECRET_KEY`: JWT signing key
- `ACCESS_TOKEN_EXPIRE_MINUTES`: Token expiration time
- `UPLOAD_DIR`: File upload directory
- `MAX_FILE_SIZE`: Maximum file size limit
- `ALLOWED_EXTENSIONS`: Permitted file extensions

## Security Features
- JWT-based authentication
- Password hashing with bcrypt
- Role-based access control (teacher/student)
- CORS middleware for cross-origin requests
- Input validation with Pydantic schemas

## Database Relationships
- Users have one-to-one relationships with TeacherProfile or StudentProfile
- Teachers can have multiple files and courses
- Students can be enrolled in multiple courses
- Courses contain multiple sessions
- Sessions have interaction logs and quizzes
- Files can have metadata, documents, and parser runs

## File Processing Pipeline
1. File upload creates File record
2. File metadata can be added via FileMetadata
3. Documents are created from files with language specification
4. Parsers can be configured for file processing
5. Parser runs track processing execution
6. Error logs capture processing failures

## Error Handling
- Comprehensive HTTP exception handling
- Database transaction rollback on errors
- Detailed error messages for debugging
- Status codes following REST conventions

## Development Features
- Database initialization on startup
- Test data setup functionality
- Comprehensive logging
- SQLAlchemy ORM with relationship management
- Automatic database table creation


# Setup and installation

``` 
git clone --branch team-c --single-branch https://github.com/netixscyber-dev/TeachMeAI.git
```
```
cd TeachMeAI/team-c/data/1.1.1-Basic-Database-Setup/src
```
```
python3 -m venv venv
```
```
source venv/bin/activate
```
```
pip -r install req.txt
```
# Initializing the database 
```
sudo apt update
sudo apt install postgresql postgresql-contrib
```

- ### check if it is running 
```    
sudo systemctl status postgresql
```
- ## Create a PostgreSQL user (if not created already)

 ### If you don’t have a user yet, create one:
```
    sudo -i -u postgres
    createuser --interactive --pwprompt


    Enter username (example: myuser)

    Enter password when prompted
    Then:
    exit
```
- ### nsure you have an existing database
 ```
    sudo -i -u postgres
     psql
 ```
-  ### Then inside psql:
```
    GRANT ALL PRIVILEGES ON DATABASE your_db_name TO myuser;
    \q
    exit
```
- ### In .env, config.py, or alembic.ini set:
```
DATABASE_URL=postgresql+psycopg2://myuser:mypassword@localhost:5432/your_db_name
```

##  Apply the tables (initialize schema)
```
alembic upgrade head
```
### create the tables
```
python3 database.py
```

## Verify tables were created
```
psql -U myuser -d your_db_name -h localhost
```
- Then inside the psql run
```
\dt
```