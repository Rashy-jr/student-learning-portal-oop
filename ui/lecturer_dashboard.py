
import os
import shutil
import uuid

from PyQt6.QtCore import Qt, QDateTime, QUrl
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QFrame,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QMessageBox,
    QFileDialog,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLineEdit,
    QTextEdit,
    QComboBox,
    QSpinBox,
    QDateTimeEdit,
    QTabWidget,
    QAbstractItemView
)

from ui.dashboard_base import DashboardBase

from services.dashboard_service import (
    get_lecturer_statistics,
    get_lecturer_profile,
    get_lecturer_courses,
    get_lecturer_course_students,
    get_lecturer_materials,
    add_lecturer_material,
    delete_lecturer_material,
    get_lecturer_assignments,
    create_lecturer_assignment,
    update_lecturer_assignment,
    delete_lecturer_assignment,
    get_lecturer_submissions,
    record_lecturer_result,
    get_lecturer_notifications,
    mark_notification_as_read
)


class LecturerDashboard(DashboardBase):

    def __init__(self, user):
        self.user = user

        menu_items = [
            "Overview",
            "My Courses",
            "Learning Materials",
            "Assignments",
            "Student Submissions",
            "Manage Results",
            "Notifications",
            "My Profile"
        ]

        super().__init__(
            user,
            "Lecturer",
            menu_items
        )

        self.build_pages()
        self.change_page(0)

    # ======================================================
    # GENERAL UI HELPERS
    # ======================================================

    def build_pages(self):

        self.add_page("Overview", self.create_overview())
        self.add_page("My Courses", self.create_courses_page())
        self.add_page("Learning Materials", self.create_materials_page())
        self.add_page("Assignments", self.create_assignments_page())
        self.add_page("Student Submissions", self.create_submissions_page())
        self.add_page("Manage Results", self.create_results_page())
        self.add_page("Notifications", self.create_notifications_page())
        self.add_page("My Profile", self.create_profile_page())

    def create_heading(self, title, subtitle):
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 8)
        layout.setSpacing(6)

        heading = QLabel(title)
        heading.setStyleSheet("""
            color: #172B4D;
            font-size: 21px;
            font-weight: bold;
        """)

        description = QLabel(subtitle)
        description.setWordWrap(True)
        description.setStyleSheet("""
            color: #7B8799;
            font-size: 12px;
        """)

        layout.addWidget(heading)
        layout.addWidget(description)

        return container

    def create_button(self, text, primary=False):
        button = QPushButton(text)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.setMinimumHeight(36)

        if primary:
            button.setStyleSheet("""
                QPushButton {
                    background-color: #267044;
                    color: white;
                    border: none;
                    border-radius: 6px;
                    padding: 8px 16px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #1E5B37;
                }
                QPushButton:disabled {
                    background-color: #AAB7AE;
                }
            """)
        else:
            button.setStyleSheet("""
                QPushButton {
                    background-color: white;
                    color: #344563;
                    border: 1px solid #DCE3EC;
                    border-radius: 6px;
                    padding: 8px 14px;
                }
                QPushButton:hover {
                    background-color: #F2F5F9;
                }
            """)

        return button

    def create_table(self, headers):
        table = QTableWidget()
        table.setColumnCount(len(headers))
        table.setHorizontalHeaderLabels(headers)
        table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )
        table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )
        table.setAlternatingRowColors(True)
        table.verticalHeader().setVisible(False)
        table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                alternate-background-color: #F7F9FC;
                border: 1px solid #E4EAF2;
                border-radius: 8px;
                gridline-color: #EEF1F5;
                color: #344563;
                font-size: 11px;
            }
            QHeaderView::section {
                background-color: #F0F3F8;
                color: #344563;
                padding: 10px;
                border: none;
                border-bottom: 1px solid #DCE3EC;
                font-weight: bold;
            }
        """)
        return table

    def fill_table(self, table, rows):
        table.setRowCount(len(rows))

        for row_index, row in enumerate(rows):
            for column_index, value in enumerate(row):
                if value is None:
                    value = ""

                if hasattr(value, "strftime"):
                    value = value.strftime("%d %b %Y %H:%M")

                item = QTableWidgetItem(str(value))
                item.setTextAlignment(
                    Qt.AlignmentFlag.AlignVCenter |
                    Qt.AlignmentFlag.AlignLeft
                )
                table.setItem(row_index, column_index, item)

    def selected_id(self, table, column=0):
        row = table.currentRow()

        if row < 0:
            return None

        item = table.item(row, column)

        if item is None:
            return None

        try:
            return int(item.text())
        except ValueError:
            return None

    def show_error(self, message):
        QMessageBox.critical(self, "Error", str(message))

    def show_success(self, message):
        QMessageBox.information(self, "Success", str(message))

    def show_warning(self, message):
        QMessageBox.warning(self, "Notice", str(message))

    def confirm_action(self, message):
        answer = QMessageBox.question(
            self,
            "Confirm Action",
            message,
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No
        )
        return answer == QMessageBox.StandardButton.Yes

    def make_content_page(self, title, subtitle):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(25, 22, 25, 22)
        layout.setSpacing(16)

        layout.addWidget(self.create_heading(title, subtitle))
        return page, layout

    def make_action_row(self, *buttons):
        row = QHBoxLayout()
        row.setSpacing(10)

        for button in buttons:
            row.addWidget(button)

        row.addStretch()
        return row

    def get_upload_directory(self, folder_name):
        project_root = os.path.dirname(
            os.path.dirname(os.path.abspath(__file__))
        )

        directory = os.path.join(
            project_root,
            "assets",
            "uploads",
            folder_name
        )

        os.makedirs(directory, exist_ok=True)
        return directory

    def save_uploaded_file(self, source_path, folder_name):
        if not source_path or not os.path.isfile(source_path):
            return None

        directory = self.get_upload_directory(folder_name)

        original_name = os.path.basename(source_path)
        extension = os.path.splitext(original_name)[1]
        unique_name = f"{uuid.uuid4().hex}{extension}"

        destination = os.path.join(directory, unique_name)
        shutil.copy2(source_path, destination)

        return destination

    def open_file(self, path):
        if not path:
            self.show_warning("No file is attached to this record.")
            return

        if not os.path.exists(path):
            self.show_warning(
                "The file could not be found at this location:\n" + path
            )
            return

        QDesktopServices.openUrl(QUrl.fromLocalFile(os.path.abspath(path)))

    # ======================================================
    # OVERVIEW
    # ======================================================

    def create_overview(self):

        page, layout = self.make_content_page(
            "Lecturer Overview",
            "Monitor your teaching activities and student assessments."
        )

        statistics = get_lecturer_statistics(
            self.user["user_id"]
        )

        if statistics is None:
            statistics = {
                "courses": "--",
                "students": "--",
                "assignments": "--",
                "pending_submissions": "--"
            }

        stats_layout = QGridLayout()
        stats_layout.setSpacing(15)

        cards = [
            (
                "Assigned Courses",
                statistics["courses"],
                "Courses under your responsibility"
            ),
            (
                "Total Students",
                statistics["students"],
                "Students across your courses"
            ),
            (
                "Assignments",
                statistics["assignments"],
                "Assignments created"
            ),
            (
                "Pending Submissions",
                statistics["pending_submissions"],
                "Awaiting assessment"
            )
        ]

        for index, (title, value, note) in enumerate(cards):
            card = self.create_stat_card(title, str(value), note)
            stats_layout.addWidget(card, 0, index)

        layout.addLayout(stats_layout)

        activity_frame = QFrame()
        activity_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #E4EAF2;
                border-radius: 10px;
            }
        """)

        activity_layout = QVBoxLayout(activity_frame)
        activity_layout.setContentsMargins(20, 18, 20, 18)
        activity_layout.setSpacing(12)

        activity_title = QLabel("Teaching Activity")
        activity_title.setStyleSheet("""
            color: #172B4D;
            font-size: 16px;
            font-weight: bold;
            border: none;
        """)

        activity_text = QLabel(
            "Use your lecturer workspace to manage assigned courses, "
            "share learning materials, create assignments, review "
            "student submissions and record results."
        )
        activity_text.setWordWrap(True)
        activity_text.setStyleSheet("""
            color: #7B8799;
            font-size: 12px;
            border: none;
        """)

        activity_layout.addWidget(activity_title)
        activity_layout.addWidget(activity_text)
        layout.addWidget(activity_frame)

        quick_guide = QLabel(
            "Important: Only courses assigned to your lecturer account "
            "are available for management."
        )
        quick_guide.setWordWrap(True)
        quick_guide.setStyleSheet("""
            color: #267044;
            background-color: #E8F5EC;
            border-radius: 8px;
            padding: 14px;
            font-size: 12px;
        """)

        layout.addWidget(quick_guide)
        layout.addStretch()

        return page

    def create_stat_card(self, title, value, note):

        card = QFrame()
        card.setMinimumHeight(125)
        card.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #E4EAF2;
                border-radius: 10px;
            }
        """)

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(16, 14, 16, 14)
        card_layout.setSpacing(7)

        title_label = QLabel(title)
        title_label.setStyleSheet("""
            color: #7B8799;
            font-size: 11px;
            font-weight: bold;
            border: none;
        """)

        value_label = QLabel(value)
        value_label.setStyleSheet("""
            color: #267044;
            font-size: 26px;
            font-weight: bold;
            border: none;
        """)

        note_label = QLabel(note)
        note_label.setWordWrap(True)
        note_label.setStyleSheet("""
            color: #9AA5B4;
            font-size: 10px;
            border: none;
        """)

        card_layout.addWidget(title_label)
        card_layout.addWidget(value_label)
        card_layout.addWidget(note_label)
        card_layout.addStretch()

        return card

    # ======================================================
    # MY COURSES
    # ======================================================

    def create_courses_page(self):

        page, layout = self.make_content_page(
            "My Courses",
            "View your assigned courses and the students enrolled in them."
        )

        refresh_button = self.create_button("Refresh")
        refresh_button.clicked.connect(self.load_courses)

        students_button = self.create_button("View Enrolled Students", True)
        students_button.clicked.connect(self.view_course_students)

        layout.addLayout(
            self.make_action_row(refresh_button, students_button)
        )

        self.courses_table = self.create_table([
            "Course ID",
            "Course Code",
            "Course Name",
            "Department",
            "Credit Hours",
            "Academic Term",
            "Students"
        ])

        layout.addWidget(self.courses_table)
        self.load_courses()

        return page

    def load_courses(self):

        courses = get_lecturer_courses(self.user["user_id"])

        if courses is None:
            self.show_error("Could not load your courses.")
            return

        rows = []

        for course in courses:
            term = course["term"] or ""
            year = course["academic_year"] or ""

            rows.append([
                course["course_id"],
                course["course_code"],
                course["course_name"],
                course["department"],
                course["credit_hours"],
                f"{term} {year}".strip(),
                course["student_count"]
            ])

        self.fill_table(self.courses_table, rows)

    def view_course_students(self):

        course_id = self.selected_id(self.courses_table)

        if course_id is None:
            self.show_warning("Select a course first.")
            return

        students = get_lecturer_course_students(
            self.user["user_id"],
            course_id
        )

        if students is None:
            self.show_error("Could not load the enrolled students.")
            return

        dialog = QDialog(self)
        dialog.setWindowTitle("Enrolled Students")
        dialog.resize(750, 450)

        layout = QVBoxLayout(dialog)

        table = self.create_table([
            "Student Number",
            "Student Name",
            "Email",
            "Enrollment Date",
            "Status"
        ])

        rows = [
            [
                student["student_number"],
                student["name"],
                student["email"],
                student["enrollment_date"],
                student["status"]
            ]
            for student in students
        ]

        self.fill_table(table, rows)
        layout.addWidget(table)

        close_button = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Close
        )
        close_button.rejected.connect(dialog.reject)
        close_button.accepted.connect(dialog.accept)
        layout.addWidget(close_button)

        dialog.exec()

    # ======================================================
    # LEARNING MATERIALS
    # ======================================================

    def create_materials_page(self):

        page, layout = self.make_content_page(
            "Learning Materials",
            "Upload resources and manage learning materials for your courses."
        )

        upload_button = self.create_button("Upload Material", True)
        upload_button.clicked.connect(self.upload_material)

        delete_button = self.create_button("Delete Selected")
        delete_button.clicked.connect(self.delete_material)

        open_button = self.create_button("Open Selected File")
        open_button.clicked.connect(self.open_selected_material)

        refresh_button = self.create_button("Refresh")
        refresh_button.clicked.connect(self.load_materials)

        layout.addLayout(
            self.make_action_row(
                upload_button,
                open_button,
                delete_button,
                refresh_button
            )
        )

        self.materials_table = self.create_table([
            "Material ID",
            "Title",
            "Course",
            "File Name",
            "File Type",
            "Uploaded At"
        ])

        layout.addWidget(self.materials_table)

        self.load_materials()
        return page

    def load_materials(self):

        materials = get_lecturer_materials(self.user["user_id"])

        if materials is None:
            self.show_error("Could not load learning materials.")
            return

        self.material_rows = materials

        rows = [
            [
                material["material_id"],
                material["title"],
                material["course_code"],
                material["file_name"],
                material["file_type"],
                material["uploaded_at"]
            ]
            for material in materials
        ]

        self.fill_table(self.materials_table, rows)

    def upload_material(self):

        courses = get_lecturer_courses(self.user["user_id"])

        if not courses:
            self.show_warning("You do not have any assigned courses.")
            return

        dialog = QDialog(self)
        dialog.setWindowTitle("Upload Learning Material")
        dialog.resize(480, 430)

        layout = QVBoxLayout(dialog)
        form = QFormLayout()

        course_combo = QComboBox()

        for course in courses:
            course_combo.addItem(
                f'{course["course_code"]} - {course["course_name"]}',
                course["course_id"]
            )

        title_input = QLineEdit()
        title_input.setPlaceholderText("Enter material title")

        description_input = QTextEdit()
        description_input.setPlaceholderText("Enter a short description")
        description_input.setMaximumHeight(100)

        file_label = QLabel("No file selected")
        selected_file = {"path": None}

        choose_file_button = self.create_button("Choose File")

        def choose_file():
            path, _ = QFileDialog.getOpenFileName(
                dialog,
                "Select Learning Material",
                "",
                "All Files (*)"
            )

            if path:
                selected_file["path"] = path
                file_label.setText(os.path.basename(path))

        choose_file_button.clicked.connect(choose_file)

        file_container = QHBoxLayout()
        file_container.addWidget(choose_file_button)
        file_container.addWidget(file_label, 1)

        form.addRow("Course:", course_combo)
        form.addRow("Title:", title_input)
        form.addRow("Description:", description_input)
        form.addRow("File:", file_container)

        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save |
            QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        title = title_input.text().strip()
        description = description_input.toPlainText().strip()
        source_path = selected_file["path"]

        if not title:
            self.show_warning("Enter a title for the material.")
            return

        if not source_path:
            self.show_warning("Choose a file to upload.")
            return

        try:
            saved_path = self.save_uploaded_file(
                source_path,
                "lecturer_materials"
            )
        except Exception as error:
            self.show_error(f"File upload failed: {error}")
            return

        file_name = os.path.basename(source_path)
        file_type = os.path.splitext(file_name)[1].replace(".", "").upper()

        success, message = add_lecturer_material(
            self.user["user_id"],
            course_combo.currentData(),
            title,
            description,
            file_name,
            saved_path,
            file_type
        )

        if success:
            self.show_success(message)
            self.load_materials()
        else:
            self.show_error(message)

    def delete_material(self):

        material_id = self.selected_id(self.materials_table)

        if material_id is None:
            self.show_warning("Select a learning material first.")
            return

        if not self.confirm_action(
            "Are you sure you want to delete this learning material?"
        ):
            return

        success, message = delete_lecturer_material(
            self.user["user_id"],
            material_id
        )

        if success:
            self.show_success(message)
            self.load_materials()
        else:
            self.show_error(message)

    def open_selected_material(self):

        material_id = self.selected_id(self.materials_table)

        if material_id is None:
            self.show_warning("Select a material first.")
            return

        for material in self.material_rows:
            if material["material_id"] == material_id:
                self.open_file(material["file_path"])
                return

    # ======================================================
    # ASSIGNMENTS
    # ======================================================

    def create_assignments_page(self):

        page, layout = self.make_content_page(
            "Assignments",
            "Create coursework, set deadlines and manage your assignments."
        )

        create_button = self.create_button("Create Assignment", True)
        create_button.clicked.connect(self.create_assignment_dialog)

        edit_button = self.create_button("Edit Selected")
        edit_button.clicked.connect(self.edit_assignment_dialog)

        delete_button = self.create_button("Delete Selected")
        delete_button.clicked.connect(self.delete_assignment)

        refresh_button = self.create_button("Refresh")
        refresh_button.clicked.connect(self.load_assignments)

        layout.addLayout(
            self.make_action_row(
                create_button,
                edit_button,
                delete_button,
                refresh_button
            )
        )

        self.assignments_table = self.create_table([
            "Assignment ID",
            "Title",
            "Course",
            "Total Marks",
            "Due Date",
            "Status",
            "Submissions"
        ])

        layout.addWidget(self.assignments_table)

        self.load_assignments()
        return page

    def load_assignments(self):

        assignments = get_lecturer_assignments(self.user["user_id"])

        if assignments is None:
            self.show_error("Could not load assignments.")
            return

        self.assignment_rows = assignments

        rows = [
            [
                assignment["assignment_id"],
                assignment["title"],
                assignment["course_code"],
                assignment["total_marks"],
                assignment["due_date"],
                assignment["status"],
                assignment["submission_count"]
            ]
            for assignment in assignments
        ]

        self.fill_table(self.assignments_table, rows)

    def assignment_dialog(self, assignment=None):

        courses = get_lecturer_courses(self.user["user_id"])

        if not courses:
            self.show_warning("You do not have any assigned courses.")
            return

        editing = assignment is not None

        dialog = QDialog(self)
        dialog.setWindowTitle(
            "Edit Assignment" if editing else "Create Assignment"
        )
        dialog.resize(500, 530)

        layout = QVBoxLayout(dialog)
        form = QFormLayout()

        course_combo = QComboBox()

        for course in courses:
            course_combo.addItem(
                f'{course["course_code"]} - {course["course_name"]}',
                course["course_id"]
            )

        title_input = QLineEdit()
        description_input = QTextEdit()
        description_input.setMaximumHeight(110)

        marks_input = QSpinBox()
        marks_input.setRange(1, 100000)
        marks_input.setValue(100)

        due_date_input = QDateTimeEdit()
        due_date_input.setCalendarPopup(True)
        due_date_input.setDisplayFormat("dd MMM yyyy HH:mm")
        due_date_input.setDateTime(
            QDateTime.currentDateTime().addDays(7)
        )

        status_combo = QComboBox()
        status_combo.addItems(["Draft", "Published"])

        attachment_label = QLabel("No attachment selected")
        selected_attachment = {"path": None}

        choose_attachment_button = self.create_button(
            "Choose Attachment"
        )

        def choose_attachment():
            path, _ = QFileDialog.getOpenFileName(
                dialog,
                "Select Assignment Attachment",
                "",
                "All Files (*)"
            )

            if path:
                selected_attachment["path"] = path
                attachment_label.setText(os.path.basename(path))

        choose_attachment_button.clicked.connect(choose_attachment)

        attachment_row = QHBoxLayout()
        attachment_row.addWidget(choose_attachment_button)
        attachment_row.addWidget(attachment_label, 1)

        if editing:
            for index in range(course_combo.count()):
                if course_combo.itemData(index) == assignment["course_id"]:
                    course_combo.setCurrentIndex(index)
                    break

            title_input.setText(assignment["title"] or "")
            description_input.setPlainText(
                assignment["description"] or ""
            )
            marks_input.setValue(int(assignment["total_marks"]))

            if assignment["due_date"]:
                due_date_input.setDateTime(
                    QDateTime.fromString(
                        str(assignment["due_date"]),
                        Qt.DateFormat.ISODate
                    )
                )

            status_index = status_combo.findText(
                assignment["status"] or "Draft"
            )
            if status_index >= 0:
                status_combo.setCurrentIndex(status_index)

            if assignment["attachment_path"]:
                attachment_label.setText(
                    os.path.basename(assignment["attachment_path"])
                )

        form.addRow("Course:", course_combo)
        form.addRow("Assignment Title:", title_input)
        form.addRow("Description:", description_input)
        form.addRow("Total Marks:", marks_input)
        form.addRow("Due Date:", due_date_input)
        form.addRow("Status:", status_combo)
        form.addRow("Attachment:", attachment_row)

        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save |
            QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        title = title_input.text().strip()

        if not title:
            self.show_warning("Enter an assignment title.")
            return

        course_id = course_combo.currentData()
        description = description_input.toPlainText().strip()
        total_marks = marks_input.value()
        due_date = due_date_input.dateTime().toPyDateTime()
        status = status_combo.currentText()

        attachment_path = assignment["attachment_path"] if editing else None

        if selected_attachment["path"]:
            try:
                attachment_path = self.save_uploaded_file(
                    selected_attachment["path"],
                    "lecturer_assignments"
                )
            except Exception as error:
                self.show_error(f"Attachment upload failed: {error}")
                return

        if editing:
            success, message = update_lecturer_assignment(
                self.user["user_id"],
                assignment["assignment_id"],
                course_id,
                title,
                description,
                total_marks,
                due_date,
                attachment_path,
                status
            )
        else:
            success, message = create_lecturer_assignment(
                self.user["user_id"],
                course_id,
                title,
                description,
                total_marks,
                due_date,
                attachment_path,
                status
            )

        if success:
            self.show_success(message)
            self.load_assignments()
        else:
            self.show_error(message)

    def create_assignment_dialog(self):
        self.assignment_dialog()

    def edit_assignment_dialog(self):

        assignment_id = self.selected_id(self.assignments_table)

        if assignment_id is None:
            self.show_warning("Select an assignment first.")
            return

        for assignment in self.assignment_rows:
            if assignment["assignment_id"] == assignment_id:
                self.assignment_dialog(assignment)
                return

    def delete_assignment(self):

        assignment_id = self.selected_id(self.assignments_table)

        if assignment_id is None:
            self.show_warning("Select an assignment first.")
            return

        if not self.confirm_action(
            "Delete this assignment? Assignments with student submissions "
            "cannot be deleted."
        ):
            return

        success, message = delete_lecturer_assignment(
            self.user["user_id"],
            assignment_id
        )

        if success:
            self.show_success(message)
            self.load_assignments()
        else:
            self.show_error(message)

    # ======================================================
    # STUDENT SUBMISSIONS
    # ======================================================

    def create_submissions_page(self):

        page, layout = self.make_content_page(
            "Student Submissions",
            "Review submitted coursework and open student attachments."
        )

        open_button = self.create_button("View Submission", True)
        open_button.clicked.connect(self.view_submission)

        file_button = self.create_button("Open Attached File")
        file_button.clicked.connect(self.open_submission_attachment)

        refresh_button = self.create_button("Refresh")
        refresh_button.clicked.connect(self.load_submissions)

        layout.addLayout(
            self.make_action_row(
                open_button,
                file_button,
                refresh_button
            )
        )

        self.submissions_table = self.create_table([
            "Submission ID",
            "Student Number",
            "Student Name",
            "Assignment",
            "Course",
            "Attempt",
            "Submitted At",
            "Status",
            "Marks"
        ])

        layout.addWidget(self.submissions_table)

        self.load_submissions()
        return page

    def load_submissions(self):

        submissions = get_lecturer_submissions(self.user["user_id"])

        if submissions is None:
            self.show_error("Could not load student submissions.")
            return

        self.submission_rows = submissions

        rows = [
            [
                submission["submission_id"],
                submission["student_number"],
                submission["student_name"],
                submission["assignment"],
                submission["course_code"],
                submission["attempt_number"],
                submission["submitted_at"],
                submission["status"],
                (
                    f'{submission["marks_obtained"]}/'
                    f'{submission["total_marks"]}'
                    if submission["marks_obtained"] is not None
                    else "Not graded"
                )
            ]
            for submission in submissions
        ]

        self.fill_table(self.submissions_table, rows)

    def get_selected_submission(self):

        submission_id = self.selected_id(self.submissions_table)

        if submission_id is None:
            return None

        for submission in self.submission_rows:
            if submission["submission_id"] == submission_id:
                return submission

        return None

    def view_submission(self):

        submission = self.get_selected_submission()

        if submission is None:
            self.show_warning("Select a student submission first.")
            return

        dialog = QDialog(self)
        dialog.setWindowTitle("Student Submission")
        dialog.resize(600, 500)

        layout = QVBoxLayout(dialog)

        details = QLabel(
            f'<b>Student:</b> {submission["student_name"]}<br>'
            f'<b>Student Number:</b> {submission["student_number"]}<br>'
            f'<b>Email:</b> {submission["student_email"]}<br>'
            f'<b>Assignment:</b> {submission["assignment"]}<br>'
            f'<b>Course:</b> {submission["course_code"]}<br>'
            f'<b>Attempt:</b> {submission["attempt_number"]}<br>'
            f'<b>Submitted:</b> {submission["submitted_at"]}'
        )
        details.setTextFormat(Qt.TextFormat.RichText)
        details.setWordWrap(True)
        layout.addWidget(details)

        answer_heading = QLabel("Student's Written Answer")
        answer_heading.setStyleSheet(
            "font-weight: bold; color: #172B4D; padding-top: 10px;"
        )
        layout.addWidget(answer_heading)

        answer = QTextEdit()
        answer.setReadOnly(True)
        answer.setPlainText(
            submission["submission_text"] or
            "No written answer was provided. Check the attached file."
        )
        layout.addWidget(answer)

        if submission["file_name"]:
            file_label = QLabel(
                f'Attached file: {submission["file_name"]}'
            )
            layout.addWidget(file_label)

            open_button = self.create_button("Open Attached File", True)
            open_button.clicked.connect(
                lambda: self.open_file(submission["file_path"])
            )
            layout.addWidget(open_button)

        close_button = self.create_button("Close")
        close_button.clicked.connect(dialog.accept)
        layout.addWidget(close_button)

        dialog.exec()

    def open_submission_attachment(self):

        submission = self.get_selected_submission()

        if submission is None:
            self.show_warning("Select a submission first.")
            return

        self.open_file(submission["file_path"])

    # ======================================================
    # MANAGE RESULTS
    # ======================================================

    def create_results_page(self):

        page, layout = self.make_content_page(
            "Manage Results",
            "Award marks, provide feedback and update student assessments."
        )

        grade_button = self.create_button("Grade Selected Submission", True)
        grade_button.clicked.connect(self.grade_submission)

        refresh_button = self.create_button("Refresh")
        refresh_button.clicked.connect(self.load_results)

        layout.addLayout(
            self.make_action_row(grade_button, refresh_button)
        )

        self.results_table = self.create_table([
            "Submission ID",
            "Student",
            "Student Number",
            "Assignment",
            "Course",
            "Marks",
            "Total Marks",
            "Grading Status",
            "Feedback"
        ])

        layout.addWidget(self.results_table)

        self.load_results()
        return page

    def load_results(self):

        submissions = get_lecturer_submissions(self.user["user_id"])

        if submissions is None:
            self.show_error("Could not load assessment records.")
            return

        self.result_rows = submissions

        rows = []

        for submission in submissions:
            graded = submission["marks_obtained"] is not None

            rows.append([
                submission["submission_id"],
                submission["student_name"],
                submission["student_number"],
                submission["assignment"],
                submission["course_code"],
                (
                    submission["marks_obtained"]
                    if graded else "--"
                ),
                submission["total_marks"],
                "Graded" if graded else "Pending",
                submission["feedback"] or ""
            ])

        self.fill_table(self.results_table, rows)

    def grade_submission(self):

        submission_id = self.selected_id(self.results_table)

        if submission_id is None:
            self.show_warning("Select a submission to grade.")
            return

        submission = None

        for item in self.result_rows:
            if item["submission_id"] == submission_id:
                submission = item
                break

        if submission is None:
            self.show_error("The selected submission could not be found.")
            return

        dialog = QDialog(self)
        dialog.setWindowTitle("Grade Student Submission")
        dialog.resize(470, 350)

        layout = QVBoxLayout(dialog)
        form = QFormLayout()

        student_label = QLabel(submission["student_name"])
        assignment_label = QLabel(submission["assignment"])
        total_label = QLabel(str(submission["total_marks"]))

        marks_input = QSpinBox()
        marks_input.setRange(0, int(submission["total_marks"]))

        if submission["marks_obtained"] is not None:
            marks_input.setValue(
                int(submission["marks_obtained"])
            )

        feedback_input = QTextEdit()
        feedback_input.setPlaceholderText(
            "Write feedback for the student..."
        )
        feedback_input.setMaximumHeight(130)
        feedback_input.setPlainText(
            submission["feedback"] or ""
        )

        form.addRow("Student:", student_label)
        form.addRow("Assignment:", assignment_label)
        form.addRow("Total Marks:", total_label)
        form.addRow("Marks Awarded:", marks_input)
        form.addRow("Feedback:", feedback_input)

        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save |
            QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        success, message = record_lecturer_result(
            self.user["user_id"],
            submission_id,
            marks_input.value(),
            feedback_input.toPlainText().strip()
        )

        if success:
            self.show_success(message)
            self.load_results()
            self.load_submissions()
        else:
            self.show_error(message)

    # ======================================================
    # NOTIFICATIONS
    # ======================================================

    def create_notifications_page(self):

        page, layout = self.make_content_page(
            "Notifications",
            "View and manage notifications linked to your lecturer account."
        )

        read_button = self.create_button("Mark as Read", True)
        read_button.clicked.connect(self.mark_selected_notification_read)

        refresh_button = self.create_button("Refresh")
        refresh_button.clicked.connect(self.load_notifications)

        layout.addLayout(
            self.make_action_row(read_button, refresh_button)
        )

        self.notifications_table = self.create_table([
            "Notification ID",
            "Title",
            "Message",
            "Type",
            "Read Status",
            "Date"
        ])

        layout.addWidget(self.notifications_table)

        self.load_notifications()
        return page

    def load_notifications(self):

        notifications = get_lecturer_notifications(
            self.user["user_id"]
        )

        if notifications is None:
            self.show_error("Could not load notifications.")
            return

        self.notification_rows = notifications

        rows = [
            [
                item["notification_id"],
                item["title"],
                item["message"],
                item["notification_type"],
                "Read" if item["is_read"] else "Unread",
                item["created_at"]
            ]
            for item in notifications
        ]

        self.fill_table(self.notifications_table, rows)

    def mark_selected_notification_read(self):

        notification_id = self.selected_id(self.notifications_table)

        if notification_id is None:
            self.show_warning("Select a notification first.")
            return

        success = mark_notification_as_read(
            self.user["user_id"],
            notification_id
        )

        if success:
            self.load_notifications()
            self.show_success("Notification marked as read.")
        else:
            self.show_warning(
                "The notification could not be updated."
            )

    # ======================================================
    # MY PROFILE
    # ======================================================

    def create_profile_page(self):

        page, layout = self.make_content_page(
            "My Profile",
            "View your lecturer account and professional information."
        )

        profile = get_lecturer_profile(self.user["user_id"])

        if profile is None:
            message = QLabel(
                "Lecturer profile information could not be loaded."
            )
            message.setStyleSheet("color: #B42318;")
            layout.addWidget(message)
            layout.addStretch()
            return page

        profile_frame = QFrame()
        profile_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #E4EAF2;
                border-radius: 10px;
            }
        """)

        profile_layout = QGridLayout(profile_frame)
        profile_layout.setContentsMargins(24, 22, 24, 22)
        profile_layout.setHorizontalSpacing(35)
        profile_layout.setVerticalSpacing(18)

        fields = [
            ("Full Name", f'{profile["first_name"]} {profile["last_name"]}'),
            ("Email Address", profile["email"]),
            ("Role", "Lecturer"),
            ("Staff Number", profile["staff_number"]),
            ("Department", profile["department"]),
            ("Qualification", profile["qualification"]),
            ("Specialization", profile["specialization"]),
            ("Phone Number", profile["phone_number"]),
            ("Hire Date", profile["hire_date"])
        ]

        for index, (label_text, value) in enumerate(fields):

            row = index // 2
            column = (index % 2) * 2

            field_label = QLabel(label_text)
            field_label.setStyleSheet("""
                color: #7B8799;
                font-size: 11px;
                font-weight: bold;
                border: none;
            """)

            field_value = QLabel(str(value) if value else "Not provided")
            field_value.setWordWrap(True)
            field_value.setStyleSheet("""
                color: #172B4D;
                font-size: 13px;
                border: none;
            """)

            profile_layout.addWidget(field_label, row, column)
            profile_layout.addWidget(field_value, row, column + 1)

        layout.addWidget(profile_frame)
        layout.addStretch()

        return page
