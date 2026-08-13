from datetime import datetime, timezone

from fastapi import (
    FastAPI,
    Depends,
    HTTPException,
    status,
    Query,
    Request
)

from sqlalchemy.orm import Session

from database import Base, engine, get_db

from schemas import (
    StudentCreate,
    StudentUpdate,
    StudentResponse,
    APIResponse
)

from services import (
    get_students,
    get_student_by_id,
    create_student,
    update_student
)

from exception_handlers import (
    validation_exception_handler,
    general_exception_handler
)

from fastapi.exceptions import RequestValidationError

import models


Base.metadata.create_all(bind=engine)

app = FastAPI()


app.add_exception_handler(
    RequestValidationError,
    validation_exception_handler
)

app.add_exception_handler(
    Exception,
    general_exception_handler
)


def response_data(
    status_code: int,
    message: str,
    data,
    path: str,
    error=None
):
    return {
        "statusCode": status_code,
        "message": message,
        "data": data,
        "error": error,
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),
        "path": path
    }


@app.get(
    "/students",
    response_model=APIResponse,
    status_code=status.HTTP_200_OK
)
def get_all_students(
    request: Request,
    search: str | None = Query(
        default=None
    ),
    class_id: int | None = Query(
        default=None,
        ge=1
    ),
    db: Session = Depends(get_db)
):
    students = get_students(
        db,
        search,
        class_id
    )

    return response_data(
        200,
        "Get students successfully",
        students,
        request.url.path
    )


@app.get(
    "/students/{student_id}",
    response_model=APIResponse,
    status_code=status.HTTP_200_OK
)
def get_student(
    student_id: int,
    request: Request,
    db: Session = Depends(get_db)
):
    student = get_student_by_id(
        db,
        student_id
    )

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return response_data(
        200,
        "Get student successfully",
        student,
        request.url.path
    )


@app.post(
    "/students",
    response_model=APIResponse,
    status_code=status.HTTP_201_CREATED
)
def create_new_student(
    student_data: StudentCreate,
    request: Request,
    db: Session = Depends(get_db)
):
    student, error = create_student(
        db,
        student_data
    )

    if error:
        raise HTTPException(
            status_code=400,
            detail=error
        )

    return response_data(
        201,
        "Create student successfully",
        student,
        request.url.path
    )


@app.put(
    "/students/{student_id}",
    response_model=APIResponse,
    status_code=status.HTTP_200_OK
)
def update_student_api(
    student_id: int,
    student_data: StudentUpdate,
    request: Request,
    db: Session = Depends(get_db)
):
    student, error = update_student(
        db,
        student_id,
        student_data
    )

    if error == "Student not found":
        raise HTTPException(
            status_code=404,
            detail=error
        )

    if error:
        raise HTTPException(
            status_code=400,
            detail=error
        )

    return response_data(
        200,
        "Update student successfully",
        student,
        request.url.path
    )