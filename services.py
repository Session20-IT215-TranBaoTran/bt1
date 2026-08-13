from sqlalchemy.orm import Session, joinedload
from sqlalchemy import or_

from models import Student, Classroom
from schemas import StudentCreate, StudentUpdate


def get_students(
    db: Session,
    search: str | None = None,
    class_id: int | None = None
):
    query = db.query(Student).options(
        joinedload(Student.classroom)
    )

    if search:
        query = query.filter(
            or_(
                Student.student_code.ilike(f"%{search}%"),
                Student.full_name.ilike(f"%{search}%"),
                Student.email.ilike(f"%{search}%")
            )
        )

    if class_id:
        query = query.filter(
            Student.class_id == class_id
        )

    return query.all()


def get_student_by_id(
    db: Session,
    student_id: int
):
    return db.query(Student).options(
        joinedload(Student.classroom)
    ).filter(
        Student.id == student_id
    ).first()


def create_student(
    db: Session,
    student_data: StudentCreate
):
    classroom = db.query(Classroom).filter(
        Classroom.id == student_data.class_id
    ).first()

    if not classroom:
        return None, "Classroom not found"

    if classroom.status != "active":
        return None, "Classroom is not active"

    student_count = db.query(Student).filter(
        Student.class_id == classroom.id
    ).count()

    if student_count >= classroom.max_students:
        return None, "Classroom is full"

    existing_code = db.query(Student).filter(
        Student.student_code == student_data.student_code
    ).first()

    if existing_code:
        return None, "Student code already exists"

    existing_email = db.query(Student).filter(
        Student.email == student_data.email
    ).first()

    if existing_email:
        return None, "Email already exists"

    try:
        new_student = Student(
            **student_data.model_dump()
        )

        db.add(new_student)
        db.commit()
        db.refresh(new_student)

        return new_student, None

    except Exception:
        db.rollback()
        raise


def update_student(
    db: Session,
    student_id: int,
    student_data: StudentUpdate
):
    student = db.query(Student).filter(
        Student.id == student_id
    ).first()

    if not student:
        return None, "Student not found"

    update_data = student_data.model_dump(
        exclude_unset=True
    )

    if "student_code" in update_data:
        existing_code = db.query(Student).filter(
            Student.student_code == update_data["student_code"],
            Student.id != student_id
        ).first()

        if existing_code:
            return None, "Student code already exists"

    if "email" in update_data:
        existing_email = db.query(Student).filter(
            Student.email == update_data["email"],
            Student.id != student_id
        ).first()

        if existing_email:
            return None, "Email already exists"

    if "class_id" in update_data:

        classroom = db.query(Classroom).filter(
            Classroom.id == update_data["class_id"]
        ).first()

        if not classroom:
            return None, "Classroom not found"

        if classroom.status != "active":
            return None, "Classroom is not active"

        if classroom.id != student.class_id:
            student_count = db.query(Student).filter(
                Student.class_id == classroom.id
            ).count()

            if student_count >= classroom.max_students:
                return None, "Classroom is full"

    try:
        for key, value in update_data.items():
            setattr(student, key, value)

        db.commit()
        db.refresh(student)

        return student, None

    except Exception:
        db.rollback()
        raise