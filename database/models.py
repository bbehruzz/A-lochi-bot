from sqlalchemy import BigInteger, String, ForeignKey, Integer, DateTime, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from enum import Enum as PyEnum
from typing import List, Optional

class Base(DeclarativeBase):
    pass

class UserRole(str, PyEnum):
    SUPER_ADMIN = "super_admin"
    SCHOOL_ADMIN = "school_admin"
    TEACHER = "teacher"
    STUDENT = "student"

class User(Base):
    __tablename__ = "users"
    
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True) # Telegram ID
    full_name: Mapped[str] = mapped_column(String)
    username: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    role: Mapped[str] = mapped_column(String, default=UserRole.STUDENT.value)
    school_id: Mapped[Optional[int]] = mapped_column(ForeignKey("schools.id"), nullable=True)
    
    school: Mapped["School"] = relationship(back_populates="users")
    student_profile: Mapped["StudentProfile"] = relationship(back_populates="user", uselist=False, cascade="all, delete-orphan")
    teacher_profile: Mapped["TeacherProfile"] = relationship(back_populates="user", uselist=False, cascade="all, delete-orphan")

class School(Base):
    __tablename__ = "schools"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String, unique=True)
    created_at: Mapped[DateTime] = mapped_column(DateTime, server_default=func.now())
    
    users: Mapped[List["User"]] = relationship(back_populates="school", cascade="all, delete-orphan")
    classes: Mapped[List["Class"]] = relationship(back_populates="school", cascade="all, delete-orphan")
    subjects: Mapped[List["Subject"]] = relationship(back_populates="school", cascade="all, delete-orphan")

class Class(Base):
    __tablename__ = "classes"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String)
    school_id: Mapped[int] = mapped_column(ForeignKey("schools.id"))
    
    school: Mapped["School"] = relationship(back_populates="classes")
    students: Mapped[List["StudentProfile"]] = relationship(back_populates="student_class")

class Subject(Base):
    __tablename__ = "subjects"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String)
    school_id: Mapped[int] = mapped_column(ForeignKey("schools.id"))
    
    school: Mapped["School"] = relationship(back_populates="subjects")

class StudentProfile(Base):
    __tablename__ = "student_profiles"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True)
    class_id: Mapped[int] = mapped_column(ForeignKey("classes.id"))
    
    user: Mapped["User"] = relationship(back_populates="student_profile")
    student_class: Mapped["Class"] = relationship(back_populates="students")
    grades: Mapped[List["Grade"]] = relationship(back_populates="student", cascade="all, delete-orphan")

class TeacherProfile(Base):
    __tablename__ = "teacher_profiles"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True)
    
    user: Mapped["User"] = relationship(back_populates="teacher_profile")
    grades_given: Mapped[List["Grade"]] = relationship(back_populates="teacher")

class Grade(Base):
    __tablename__ = "grades"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    value: Mapped[int] = mapped_column(Integer)
    student_id: Mapped[int] = mapped_column(ForeignKey("student_profiles.id"))
    teacher_id: Mapped[int] = mapped_column(ForeignKey("teacher_profiles.id"))
    subject_id: Mapped[int] = mapped_column(ForeignKey("subjects.id"))
    date: Mapped[DateTime] = mapped_column(DateTime, server_default=func.now())
    comment: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    student: Mapped["StudentProfile"] = relationship(back_populates="grades")
    teacher: Mapped["TeacherProfile"] = relationship(back_populates="grades_given")
    subject: Mapped["Subject"] = relationship()

class BroadcastMessage(Base):
    __tablename__ = "broadcast_messages"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    sender_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    message: Mapped[str] = mapped_column(Text)
    created_at: Mapped[DateTime] = mapped_column(DateTime, server_default=func.now())

class TeachingAssignment(Base):
    __tablename__ = "teaching_assignments"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    teacher_id: Mapped[int] = mapped_column(ForeignKey("teacher_profiles.id"))
    class_id: Mapped[int] = mapped_column(ForeignKey("classes.id"))
    subject_id: Mapped[int] = mapped_column(ForeignKey("subjects.id"))
    
    teacher: Mapped["TeacherProfile"] = relationship()
    class_: Mapped["Class"] = relationship()
    subject: Mapped["Subject"] = relationship()

class Attendance(Base):
    __tablename__ = "attendance"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("student_profiles.id"))
    teacher_id: Mapped[int] = mapped_column(ForeignKey("teacher_profiles.id"))
    subject_id: Mapped[int] = mapped_column(ForeignKey("subjects.id"))
    date: Mapped[DateTime] = mapped_column(DateTime, server_default=func.now())
    is_present: Mapped[bool] = mapped_column(Integer, default=1) # 1=Present, 0=Absent

    student: Mapped["StudentProfile"] = relationship()
    teacher: Mapped["TeacherProfile"] = relationship()
    subject: Mapped["Subject"] = relationship()

class Homework(Base):
    __tablename__ = "homeworks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    class_id: Mapped[int] = mapped_column(ForeignKey("classes.id"))
    subject_id: Mapped[int] = mapped_column(ForeignKey("subjects.id"))
    teacher_id: Mapped[int] = mapped_column(ForeignKey("teacher_profiles.id"))
    description: Mapped[str] = mapped_column(Text)
    due_date: Mapped[Optional[DateTime]] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[DateTime] = mapped_column(DateTime, server_default=func.now())

    class_: Mapped["Class"] = relationship()
    subject: Mapped["Subject"] = relationship()
    teacher: Mapped["TeacherProfile"] = relationship()

class Schedule(Base):
    __tablename__ = "schedules"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    class_id: Mapped[int] = mapped_column(ForeignKey("classes.id"))
    subject_id: Mapped[int] = mapped_column(ForeignKey("subjects.id"))
    day_of_week: Mapped[int] = mapped_column(Integer) # 1=Monday, 7=Sunday
    start_time: Mapped[str] = mapped_column(String) # e.g. "08:00"
    end_time: Mapped[str] = mapped_column(String) # e.g. "08:45"

    class_: Mapped["Class"] = relationship()
    subject: Mapped["Subject"] = relationship()
