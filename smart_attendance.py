
import csv
import os
import matplotlib.pyplot as plt


# Custom Exception
class InvalidRollNumberError(Exception):
    pass


# Student Class
class Student:
    def __init__(self, roll, name):
        self.roll = roll
        self.name = name


# Course Class
class Course:
    def __init__(self, code, name):
        self.code = code
        self.name = name


# Main Attendance Tracker Class
class AttendanceTracker:

    def __init__(self):
        self.students = {}
        self.courses = {}

        # Attendance stored as dictionary of lists
        self.attendance = {}

        self.load_data()

    # Load CSV data
    def load_data(self):

        if os.path.exists("students.csv"):
            with open("students.csv", "r") as f:
                reader = csv.reader(f)
                next(reader, None)

                for row in reader:
                    if len(row) == 2:
                        self.students[row[0]] = Student(row[0], row[1])

        if os.path.exists("courses.csv"):
            with open("courses.csv", "r") as f:
                reader = csv.reader(f)
                next(reader, None)

                for row in reader:
                    if len(row) == 2:
                        self.courses[row[0]] = Course(row[0], row[1])

        if os.path.exists("attendance.csv"):
            with open("attendance.csv", "r") as f:
                reader = csv.DictReader(f)

                for row in reader:
                    key = (row["roll"], row["course"])
                    if key not in self.attendance:
                        self.attendance[key] = []

                    self.attendance[key].append({
                        "date": row["date"],
                        "status": row["status"]
                    })

    # Save students
    def save_students(self):
        with open("students.csv", "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["roll", "name"])

            for student in self.students.values():
                writer.writerow([student.roll, student.name])

    # Save courses
    def save_courses(self):
        with open("courses.csv", "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["code", "name"])

            for course in self.courses.values():
                writer.writerow([course.code, course.name])

    # Save attendance
    def save_attendance(self):
        with open("attendance.csv", "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["roll", "course", "date", "status"])

            for key, records in self.attendance.items():
                roll, course = key

                for record in records:
                    writer.writerow([
                        roll,
                        course,
                        record["date"],
                        record["status"]
                    ])

    # Add student
    def add_student(self):
        roll = input("Enter roll number: ").strip()
        name = input("Enter student name: ").strip()

        if not roll or not name:
            print("Roll number and name cannot be empty.")
            return

        if roll in self.students:
            print("Student already exists.")
            return

        self.students[roll] = Student(roll, name)
        self.save_students()

        print("Student added successfully!")

    # Add course
    def add_course(self):
        code = input("Enter course code: ").strip().upper()
        name = input("Enter course name: ").strip()

        if not code or not name:
            print("Course details cannot be empty.")
            return

        if code in self.courses:
            print("Course already exists.")
            return

        self.courses[code] = Course(code, name)
        self.save_courses()

        print("Course added successfully!")

    # Check roll number
    def check_roll(self, roll):
        if roll not in self.students:
            raise InvalidRollNumberError("Invalid roll number!")

    # Mark attendance
    def mark_attendance(self):
        roll = input("Enter roll number: ").strip()

        try:
            self.check_roll(roll)
        except InvalidRollNumberError as e:
            print(e)
            return

        course = input("Enter course code: ").strip().upper()

        if course not in self.courses:
            print("Course does not exist.")
            return

        date = input("Enter date (YYYY-MM-DD): ").strip()

        from datetime import datetime

        try:
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            print("Invalid date format.")
            return

        status = input("Enter P for Present or A for Absent: ").strip().upper()

        if status not in ["P", "A"]:
            print("Invalid attendance status.")
            return

        key = (roll, course)

        if key not in self.attendance:
            self.attendance[key] = []

        for record in self.attendance[key]:
            if record["date"] == date:
                print("Attendance already marked for this date.")
                return

        self.attendance[key].append({
            "date": date,
            "status": status
        })

        self.save_attendance()
        print("Attendance marked successfully!")

    # Calculate attendance percentage
    def get_percentage(self, roll, course):

        key = (roll, course)
        records = self.attendance.get(key, [])

        if len(records) == 0:
            return 0

        present = sum(1 for r in records if r["status"] == "P")

        return (present / len(records)) * 100

    # Show student attendance
    def show_percentage(self):
        roll = input("Enter roll number: ").strip()

        try:
            self.check_roll(roll)
        except InvalidRollNumberError as e:
            print(e)
            return

        print("\nAttendance Report:")
        print("Student:", self.students[roll].name)

        for code, course in self.courses.items():
            percentage = self.get_percentage(roll, code)

            print(course.name, ":", round(percentage, 2), "%")

    # Show defaulters
    def show_defaulters(self):
        print("\nStudents with attendance below 75%:")

        found = False

        for roll, student in self.students.items():

            for code, course in self.courses.items():

                records = self.attendance.get((roll, code), [])

                if records:
                    percentage = self.get_percentage(roll, code)

                    if percentage < 75:
                        print(
                            student.name,
                            "-",
                            course.name,
                            "-",
                            round(percentage, 2), "%"
                        )
                        found = True

        if not found:
            print("No defaulters found.")

    # Subject-wise bar chart
    def subject_bar_chart(self):
        subjects = []
        percentages = []

        for code, course in self.courses.items():

            total = 0
            present = 0

            for (roll, subject), records in self.attendance.items():

                if subject == code:
                    total += len(records)
                    present += sum(
                        1 for r in records if r["status"] == "P"
                    )

            percentage = (present / total * 100) if total else 0

            subjects.append(course.name)
            percentages.append(percentage)

        plt.bar(subjects, percentages)
        plt.xlabel("Subjects")
        plt.ylabel("Attendance Percentage")
        plt.title("Subject-wise Attendance")
        plt.ylim(0, 100)
        plt.show()

    # Day-wise trend line
    def daily_trend_chart(self):
        daily = {}

        for records in self.attendance.values():

            for record in records:
                date = record["date"]

                if date not in daily:
                    daily[date] = [0, 0]

                daily[date][1] += 1

                if record["status"] == "P":
                    daily[date][0] += 1

        dates = sorted(daily.keys())
        percentages = []

        for date in dates:
            present, total = daily[date]
            percentages.append(present / total * 100)

        if not dates:
            print("No attendance data available.")
            return

        plt.plot(dates, percentages, marker="o")
        plt.xlabel("Date")
        plt.ylabel("Attendance Percentage")
        plt.title("Daily Attendance Trend")
        plt.ylim(0, 100)
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.show()

    # Display students
    def show_students(self):
        print("\nStudent List:")

        for student in self.students.values():
            print(student.roll, "-", student.name)

    # Display courses
    def show_courses(self):
        print("\nCourse List:")

        for course in self.courses.values():
            print(course.code, "-", course.name)

    # Main menu
    def menu(self):

        while True:
            print("\n===== SMART ATTENDANCE TRACKER =====")
            print("1. Add Student")
            print("2. Add Course")
            print("3. Mark Attendance")
            print("4. Show Attendance Percentage")
            print("5. Show Defaulters")
            print("6. Subject-wise Bar Chart")
            print("7. Daily Trend Chart")
            print("8. Show Students")
            print("9. Show Courses")
            print("10. Exit")

            choice = input("Enter your choice: ")

            if choice == "1":
                self.add_student()

            elif choice == "2":
                self.add_course()

            elif choice == "3":
                self.mark_attendance()

            elif choice == "4":
                self.show_percentage()

            elif choice == "5":
                self.show_defaulters()

            elif choice == "6":
                self.subject_bar_chart()

            elif choice == "7":
                self.daily_trend_chart()

            elif choice == "8":
                self.show_students()

            elif choice == "9":
                self.show_courses()

            elif choice == "10":
                print("Thank you for using Attendance Tracker!")
                break

            else:
                print("Invalid choice. Try again.")


# Program starts here
if __name__ == "__main__":
    tracker = AttendanceTracker()
    tracker.menu()
