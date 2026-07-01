from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional

app = FastAPI(title="Student Management API")

# =====================
# DATA MẪU
# =====================
students = [
    {"id": 1, "code": "SV001", "name": "Nguyen Van A", "email": "a@gmail.com", "age": 20},
    {"id": 2, "code": "SV002", "name": "Tran Thi B", "email": "b@gmail.com", "age": 22},
    {"id": 3, "code": "SV003", "name": "Le Van C", "email": "c@gmail.com", "age": 18}
]

# =====================
# SCHEMA
# =====================
class Student(BaseModel):
    code: str
    name: str
    email: str
    age: int


# =====================
# CREATE STUDENT
# =====================
@app.post("/students")
def create_student(student: Student):
    # validate dữ liệu
    if not student.code:
        raise HTTPException(status_code=400, detail="Code cannot be empty")
    if not student.name:
        raise HTTPException(status_code=400, detail="Name cannot be empty")
    if not student.email:
        raise HTTPException(status_code=400, detail="Email cannot be empty")
    if student.age <= 0:
        raise HTTPException(status_code=400, detail="Age must be greater than 0")

    # check trùng code
    for s in students:
        if s["code"] == student.code:
            raise HTTPException(status_code=400, detail="Code already exists")

    new_id = max(s["id"] for s in students) + 1 if students else 1

    new_student = {
        "id": new_id,
        **student.dict()
    }

    students.append(new_student)
    return new_student


# =====================
# GET ALL + SEARCH + FILTER
# =====================
@app.get("/students")
def get_students(
    keyword: Optional[str] = None,
    min_age: Optional[int] = None,
    max_age: Optional[int] = None
):
    result = students

    # tìm keyword (name, code, email)
    if keyword:
        keyword = keyword.lower()
        result = [
            s for s in result
            if keyword in s["name"].lower()
            or keyword in s["code"].lower()
            or keyword in s["email"].lower()
        ]

    # lọc tuổi tối thiểu
    if min_age is not None:
        result = [s for s in result if s["age"] >= min_age]

    # lọc tuổi tối đa
    if max_age is not None:
        result = [s for s in result if s["age"] <= max_age]

    return result


# =====================
# GET BY ID
# =====================
@app.get("/students/{student_id}")
def get_student(student_id: int):
    for s in students:
        if s["id"] == student_id:
            return s
    raise HTTPException(status_code=404, detail="Student not found")


# =====================
# UPDATE
# =====================
@app.put("/students/{student_id}")
def update_student(student_id: int, student: Student):
    for index, s in enumerate(students):
        if s["id"] == student_id:

            # validate giống create
            if not student.code or not student.name or not student.email:
                raise HTTPException(status_code=400, detail="Fields cannot be empty")
            if student.age <= 0:
                raise HTTPException(status_code=400, detail="Age must be > 0")

            # check trùng code (trừ chính nó)
            for other in students:
                if other["code"] == student.code and other["id"] != student_id:
                    raise HTTPException(status_code=400, detail="Code already exists")

            updated = {"id": student_id, **student.dict()}
            students[index] = updated
            return updated

    raise HTTPException(status_code=404, detail="Student not found")


# =====================
# DELETE
# =====================
@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    for index, s in enumerate(students):
        if s["id"] == student_id:
            deleted = students.pop(index)
            return {"message": "Deleted successfully", "student": deleted}

    raise HTTPException(status_code=404, detail="Student not found")