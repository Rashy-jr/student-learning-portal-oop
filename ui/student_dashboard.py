import os
import shutil
import uuid
from pathlib import Path

from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QFrame,
    QGridLayout,
    QScrollArea,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QMessageBox,
    QFileDialog,
    QDialog,
    QTextEdit,
    QDialogButtonBox
)

from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtGui import QDesktopServices

from ui.dashboard_base import DashboardBase

from services.dashboard_service import (
    get_student_statistics,
    get_student_courses,
    get_student_learning_materials,
    get_student_assignments,
    get_student_submissions,
    submit_student_assignment,
    get_student_results,
    get_student_notifications,
    mark_notification_as_read
)


class StudentDashboard(DashboardBase):

    def __init__(self, user):

        self.user = user

        menu_items = [
            "Overview",
            "My Courses",
            "Learning Materials",
            "Assignments",
            "My Submissions",
            "My Results",
            "Notifications",
            "My Profile"
        ]

        super().__init__(
            user,
            "Student",
            menu_items
        )

        self.build_pages()
        self.change_page(0)

    # ======================================================
    # BUILD DASHBOARD PAGES
    # ======================================================

    def build_pages(self):

        self.add_page("Overview", self.create_overview())
        self.add_page("My Courses", self.create_courses_page())

        self.add_page(
            "Learning Materials",
            self.create_learning_materials_page()
        )

        self.add_page("Assignments", self.create_assignments_page())
        self.add_page("My Submissions", self.create_submissions_page())
        self.add_page("My Results", self.create_results_page())

        self.add_page(
            "Notifications",
            self.create_notifications_page()
        )

        self.add_page("My Profile", self.create_profile_page())

    # ======================================================
    # REUSABLE COMPONENTS
    # ======================================================

    def create_page_heading(self, title, subtitle):

        heading_layout = QVBoxLayout()
        heading_layout.setSpacing(6)

        heading = QLabel(title)
        heading.setStyleSheet("""
            font-size: 23px;
            font-weight: bold;
            color: #172B4D;
        """)

        description = QLabel(subtitle)
        description.setWordWrap(True)
        description.setStyleSheet("""
            font-size: 12px;
            color: #7B8799;
        """)

        heading_layout.addWidget(heading)
        heading_layout.addWidget(description)

        return heading_layout

    def create_message(self, message):

        label = QLabel(message)
        label.setWordWrap(True)
        label.setStyleSheet("""
            color: #64748B;
            font-size: 13px;
            padding: 15px;
        """)

        return label

    def create_card(self):

        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #E4EAF2;
                border-radius: 10px;
            }
        """)

        return card

    def create_action_button(self, text):

        button = QPushButton(text)
        button.setCursor(Qt.CursorShape.PointingHandCursor)

        button.setStyleSheet("""
            QPushButton {
                background-color: #2457B2;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 9px 15px;
                font-size: 12px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #19458F;
            }

            QPushButton:disabled {
                background-color: #AAB7CC;
            }
        """)

        return button

    def format_date(self, value):

        if value is None:
            return "Not available"

        if hasattr(value, "strftime"):
            return value.strftime("%d %b %Y, %I:%M %p")

        return str(value)

    # ======================================================
    # TABLE DESIGN
    # ======================================================

    def create_table(self, headers):

        table = QTableWidget()
        table.setColumnCount(len(headers))
        table.setHorizontalHeaderLabels(headers)

        table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )

        table.setSelectionMode(
            QTableWidget.SelectionMode.NoSelection
        )

        table.setAlternatingRowColors(True)
        table.verticalHeader().setVisible(False)
        table.verticalHeader().setDefaultSectionSize(42)

        table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        table.setStyleSheet("""
            QTableWidget {
                background-color: #FFFFFF;
                alternate-background-color: #F7F9FC;
                color: #172B4D;
                border: 1px solid #E4EAF2;
                border-radius: 8px;
                gridline-color: #EDF0F5;
                font-size: 12px;
                selection-background-color: #DCE8F8;
                selection-color: #172B4D;
            }

            QTableWidget::item {
                color: #172B4D;
                padding: 8px;
            }

            QHeaderView::section {
                background-color: #F0F4FA;
                color: #172B4D;
                padding: 10px;
                border: none;
                font-weight: bold;
            }
        """)

        return table

    # ======================================================
    # OVERVIEW
    # ======================================================

    def create_overview(self):

        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(20)

        layout.addLayout(
            self.create_page_heading(
                "Academic Overview",
                "Here's an overview of your learning activities."
            )
        )

        statistics = get_student_statistics(
            self.user["user_id"]
        )

        if statistics is None:

            statistics = {
                "enrolled_courses": None,
                "assignments": None,
                "submissions": None,
                "average_score": None
            }

        average = statistics["average_score"]

        average_display = (
            f"{average:.2f}%"
            if average is not None
            else "N/A"
        )

        cards = [
            (
                "Enrolled Courses",
                statistics["enrolled_courses"],
                "Your registered courses"
            ),
            (
                "Assignments",
                statistics["assignments"],
                "Available assignments"
            ),
            (
                "Submissions",
                statistics["submissions"],
                "Assignments submitted"
            ),
            (
                "Average Score",
                average_display,
                "Average marks obtained"
            )
        ]

        stats_layout = QGridLayout()
        stats_layout.setSpacing(15)

        for index, (title, value, note) in enumerate(cards):

            display_value = (
                str(value)
                if value is not None
                else "--"
            )

            card = self.create_stat_card(
                title,
                display_value,
                note
            )

            stats_layout.addWidget(card, 0, index)

        layout.addLayout(stats_layout)

        activity_card = self.create_card()

        activity_layout = QVBoxLayout(activity_card)
        activity_layout.setContentsMargins(20, 18, 20, 18)
        activity_layout.setSpacing(10)

        activity_title = QLabel("Recent Notifications")
        activity_title.setStyleSheet("""
            font-size: 16px;
            font-weight: bold;
            color: #172B4D;
        """)

        activity_layout.addWidget(activity_title)

        notifications = get_student_notifications(
            self.user["user_id"]
        )

        if notifications is None:

            activity_layout.addWidget(
                self.create_message(
                    "Unable to retrieve recent notifications."
                )
            )

        elif not notifications:

            activity_layout.addWidget(
                self.create_message(
                    "You have no notifications at the moment."
                )
            )

        else:

            for notification in notifications[:4]:

                notification_label = QLabel(
                    f'{notification["title"]} — '
                    f'{notification["message"]}'
                )

                notification_label.setWordWrap(True)
                notification_label.setStyleSheet("""
                    color: #526176;
                    font-size: 12px;
                    padding: 7px;
                    border-bottom: 1px solid #EDF0F5;
                """)

                activity_layout.addWidget(notification_label)

        layout.addWidget(activity_card)

        information = QLabel(
            "Use the navigation menu to access your courses, "
            "learning resources, assignments, submissions and results."
        )

        information.setWordWrap(True)
        information.setStyleSheet("""
            color: #315A9B;
            background-color: #E8F0FC;
            border-radius: 8px;
            padding: 15px;
            font-size: 12px;
        """)

        layout.addWidget(information)
        layout.addStretch()

        return page

    # ======================================================
    # STATISTICS CARDS
    # ======================================================

    def create_stat_card(self, title, value, note):

        card = QFrame()
        card.setMinimumHeight(130)

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(17, 15, 17, 15)
        card_layout.setSpacing(8)

        title_label = QLabel(title)
        title_label.setStyleSheet("""
            color: #7B8799;
            font-size: 11px;
            font-weight: bold;
        """)

        value_label = QLabel(value)
        value_label.setStyleSheet("""
            color: #2457B2;
            font-size: 25px;
            font-weight: bold;
        """)

        note_label = QLabel(note)
        note_label.setStyleSheet("""
            color: #9AA5B4;
            font-size: 10px;
        """)

        card_layout.addWidget(title_label)
        card_layout.addWidget(value_label)
        card_layout.addWidget(note_label)
        card_layout.addStretch()

        card.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #E4EAF2;
                border-radius: 10px;
            }
        """)

        return card

    # ======================================================
    # MY COURSES
    # ======================================================

    def create_courses_page(self):

        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(17)

        layout.addLayout(
            self.create_page_heading(
                "My Courses",
                "View the courses you are currently enrolled in."
            )
        )

        courses = get_student_courses(
            self.user["user_id"]
        )

        if courses is None:

            layout.addWidget(
                self.create_message(
                    "Unable to retrieve your courses. "
                    "Please check your database connection."
                )
            )

        elif not courses:

            layout.addWidget(
                self.create_message(
                    "You are not currently enrolled in any courses."
                )
            )

        else:

            for course in courses:

                card = self.create_card()

                card_layout = QVBoxLayout(card)
                card_layout.setContentsMargins(20, 17, 20, 17)
                card_layout.setSpacing(9)

                header = QHBoxLayout()

                name = QLabel(course["course_name"])
                name.setStyleSheet("""
                    color: #172B4D;
                    font-size: 16px;
                    font-weight: bold;
                """)

                code = QLabel(course["course_code"])
                code.setStyleSheet("""
                    color: #2457B2;
                    background-color: #E8F0FC;
                    border-radius: 5px;
                    padding: 5px 9px;
                    font-size: 11px;
                    font-weight: bold;
                """)

                header.addWidget(name)
                header.addStretch()
                header.addWidget(code)

                card_layout.addLayout(header)

                description = QLabel(
                    course["description"]
                    or "No description available."
                )

                description.setWordWrap(True)
                description.setStyleSheet(
                    "color: #7B8799; font-size: 12px;"
                )

                card_layout.addWidget(description)

                details = [
                    f'Lecturer: {course["lecturer"]}',
                    f'Department: {course["department"]}',
                    f'Credit Hours: {course["credit_hours"]}',
                    f'Enrolment Status: {course["status"]}'
                ]

                for detail in details:

                    label = QLabel(detail)
                    label.setStyleSheet(
                        "color: #526176; font-size: 11px;"
                    )

                    card_layout.addWidget(label)

                layout.addWidget(card)

        layout.addStretch()

        return page

    # ======================================================
    # LEARNING MATERIALS
    # ======================================================

    def create_learning_materials_page(self):

        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(17)

        layout.addLayout(
            self.create_page_heading(
                "Learning Materials",
                "Access resources uploaded for your enrolled courses."
            )
        )

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        container = QWidget()
        materials_layout = QGridLayout(container)
        materials_layout.setSpacing(15)

        materials = get_student_learning_materials(
            self.user["user_id"]
        )

        if materials is None:

            materials_layout.addWidget(
                self.create_message(
                    "Unable to load learning materials."
                ),
                0,
                0
            )

        elif not materials:

            materials_layout.addWidget(
                self.create_message(
                    "No learning materials are available yet."
                ),
                0,
                0
            )

        else:

            for index, material in enumerate(materials):

                card = self.create_card()

                card_layout = QVBoxLayout(card)
                card_layout.setContentsMargins(18, 16, 18, 16)
                card_layout.setSpacing(9)

                title = QLabel(material["title"])
                title.setWordWrap(True)
                title.setStyleSheet("""
                    font-size: 16px;
                    font-weight: bold;
                    color: #172B4D;
                """)

                course = QLabel(
                    f'{material["course_code"]} - '
                    f'{material["course_name"]}'
                )

                course.setStyleSheet(
                    "color: #2457B2; font-size: 12px;"
                )

                description = QLabel(
                    material["description"]
                    or "No description provided."
                )

                description.setWordWrap(True)
                description.setStyleSheet(
                    "color: #526176; font-size: 12px;"
                )

                lecturer = QLabel(
                    f'Uploaded by: {material["lecturer"]}'
                )

                file_type = QLabel(
                    f'File type: {material["file_type"] or "Not specified"}'
                )

                for label in [lecturer, file_type]:
                    label.setStyleSheet(
                        "color: #7B8799; font-size: 11px;"
                    )

                card_layout.addWidget(title)
                card_layout.addWidget(course)
                card_layout.addWidget(description)
                card_layout.addWidget(lecturer)
                card_layout.addWidget(file_type)

                file_path = material.get("file_path")

                if file_path and os.path.isfile(file_path):

                    open_button = self.create_action_button(
                        "Open Material"
                    )

                    open_button.clicked.connect(
                        lambda checked=False, path=file_path:
                        QDesktopServices.openUrl(
                            QUrl.fromLocalFile(path)
                        )
                    )

                    card_layout.addWidget(open_button)

                else:

                    unavailable = QLabel(
                        "File is not currently available."
                    )

                    unavailable.setStyleSheet(
                        "color: #B45309; font-size: 11px;"
                    )

                    card_layout.addWidget(unavailable)

                materials_layout.addWidget(
                    card,
                    index // 2,
                    index % 2
                )

        scroll.setWidget(container)
        layout.addWidget(scroll)

        return page

    # ======================================================
    # ASSIGNMENTS
    # ======================================================

    def create_assignments_page(self):

        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(17)

        layout.addLayout(
            self.create_page_heading(
                "Assignments",
                "View published assignments, deadlines and submission status."
            )
        )

        assignments = get_student_assignments(
            self.user["user_id"]
        )

        if assignments is None:

            layout.addWidget(
                self.create_message(
                    "Unable to retrieve assignments."
                )
            )

        elif not assignments:

            layout.addWidget(
                self.create_message(
                    "There are currently no published assignments."
                )
            )

        else:

            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setFrameShape(QFrame.Shape.NoFrame)

            container = QWidget()
            cards_layout = QVBoxLayout(container)
            cards_layout.setSpacing(14)

            for assignment in assignments:

                card = self.create_card()

                card_layout = QVBoxLayout(card)
                card_layout.setContentsMargins(20, 17, 20, 17)
                card_layout.setSpacing(9)

                title = QLabel(assignment["title"])
                title.setWordWrap(True)
                title.setStyleSheet("""
                    color: #172B4D;
                    font-size: 16px;
                    font-weight: bold;
                """)

                course = QLabel(
                    f'{assignment["course_code"]} - '
                    f'{assignment["course_name"]}'
                )

                course.setStyleSheet(
                    "color: #2457B2; font-size: 12px;"
                )

                description = QLabel(
                    assignment["description"]
                    or "No instructions provided."
                )

                description.setWordWrap(True)
                description.setStyleSheet(
                    "color: #526176; font-size: 12px;"
                )

                details = [
                    f'Total Marks: {assignment["total_marks"]}',
                    f'Due Date: {self.format_date(assignment["due_date"])}',
                    f'Lecturer: {assignment["lecturer"]}'
                ]

                card_layout.addWidget(title)
                card_layout.addWidget(course)
                card_layout.addWidget(description)

                for detail in details:

                    label = QLabel(detail)
                    label.setStyleSheet(
                        "color: #64748B; font-size: 11px;"
                    )

                    card_layout.addWidget(label)

                submission_status = assignment["submission_status"]

                status_text = (
                    f"Submission Status: {submission_status}"
                    if submission_status
                    else "Submission Status: Not submitted"
                )

                status_label = QLabel(status_text)
                status_label.setStyleSheet("""
                    color: #2457B2;
                    font-size: 12px;
                    font-weight: bold;
                """)

                card_layout.addWidget(status_label)

                submit_button = self.create_action_button(
                    "Submit Assignment"
                )

                submit_button.clicked.connect(
                    lambda checked=False, item=assignment:
                    self.open_submission_dialog(item)
                )

                card_layout.addWidget(submit_button)

                cards_layout.addWidget(card)

            cards_layout.addStretch()

            scroll.setWidget(container)
            layout.addWidget(scroll)

        return page

    # ======================================================
    # SUBMISSION DIALOG
    # ======================================================

    def open_submission_dialog(self, assignment):

        dialog = QDialog(self)
        dialog.setWindowTitle("Submit Assignment")
        dialog.resize(520, 420)

        layout = QVBoxLayout(dialog)
        layout.setSpacing(13)

        title = QLabel(assignment["title"])
        title.setStyleSheet("""
            font-size: 18px;
            font-weight: bold;
            color: #172B4D;
        """)

        layout.addWidget(title)

        instruction = QLabel(
            "Enter your written answer or attach your assignment file."
        )

        instruction.setWordWrap(True)
        instruction.setStyleSheet(
            "color: #64748B; font-size: 12px;"
        )

        layout.addWidget(instruction)

        answer = QTextEdit()
        answer.setPlaceholderText(
            "Write your assignment answer here..."
        )
        answer.setMinimumHeight(150)

        layout.addWidget(answer)

        selected_file = {"path": None}

        file_label = QLabel("No file selected.")
        file_label.setWordWrap(True)

        browse_button = self.create_action_button(
            "Choose Assignment File"
        )

        def browse_file():

            file_path, _ = QFileDialog.getOpenFileName(
                dialog,
                "Select Assignment File",
                "",
                (
                    "Supported Files "
                    "(*.pdf *.doc *.docx *.txt *.py *.zip "
                    "*.jpg *.jpeg *.png *.ppt *.pptx *.xls *.xlsx)"
                )
            )

            if file_path:

                selected_file["path"] = file_path

                file_label.setText(
                    f"Selected: {Path(file_path).name}"
                )

        browse_button.clicked.connect(browse_file)

        layout.addWidget(browse_button)
        layout.addWidget(file_label)

        # Use Ok and Cancel, then rename Ok to Submit.

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok |
            QDialogButtonBox.StandardButton.Cancel
        )

        buttons.button(
            QDialogButtonBox.StandardButton.Ok
        ).setText("Submit")

        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)

        layout.addWidget(buttons)

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        submission_text = answer.toPlainText().strip()
        source_file = selected_file["path"]

        if not submission_text and not source_file:

            QMessageBox.warning(
                self,
                "Submission Required",
                "Please enter an answer or select a file."
            )

            return

        file_name = None
        saved_file_path = None

        if source_file:

            allowed_extensions = {
                ".pdf", ".doc", ".docx", ".txt",
                ".py", ".zip", ".jpg", ".jpeg",
                ".png", ".ppt", ".pptx", ".xls", ".xlsx"
            }

            extension = Path(source_file).suffix.lower()

            if extension not in allowed_extensions:

                QMessageBox.warning(
                    self,
                    "Unsupported File",
                    "This file type is not supported."
                )

                return

            file_size = os.path.getsize(source_file)

            if file_size > 20 * 1024 * 1024:

                QMessageBox.warning(
                    self,
                    "File Too Large",
                    "The maximum upload size is 20 MB."
                )

                return

            upload_directory = (
                Path(__file__).resolve().parent.parent
                / "assets"
                / "uploads"
                / "student_submissions"
            )

            upload_directory.mkdir(
                parents=True,
                exist_ok=True
            )

            file_name = Path(source_file).name

            unique_name = (
                f"{uuid.uuid4().hex}{extension}"
            )

            destination = upload_directory / unique_name

            try:

                shutil.copy2(
                    source_file,
                    destination
                )

                saved_file_path = str(destination)

            except OSError as error:

                QMessageBox.critical(
                    self,
                    "File Error",
                    f"Unable to save the selected file: {error}"
                )

                return

        success, message = submit_student_assignment(
            self.user["user_id"],
            assignment["assignment_id"],
            submission_text or None,
            file_name,
            saved_file_path
        )

        if success:

            QMessageBox.information(
                self,
                "Submission Successful",
                message
            )

            self.refresh_page(3)
            self.refresh_page(4)
            self.refresh_page(0)

        else:

            QMessageBox.warning(
                self,
                "Submission Failed",
                message
            )

    # ======================================================
    # MY SUBMISSIONS
    # ======================================================

    def create_submissions_page(self):

        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(17)

        layout.addLayout(
            self.create_page_heading(
                "My Submissions",
                "Review the assignments you have submitted."
            )
        )

        submissions = get_student_submissions(
            self.user["user_id"]
        )

        if submissions is None:

            layout.addWidget(
                self.create_message(
                    "Unable to retrieve your submission history."
                )
            )

        elif not submissions:

            layout.addWidget(
                self.create_message(
                    "You have not submitted any assignments yet."
                )
            )

        else:

            table = self.create_table([
                "Assignment",
                "Course",
                "Attempt",
                "Submitted",
                "Status"
            ])

            table.setMinimumHeight(350)
            table.setRowCount(len(submissions))

            for row, submission in enumerate(submissions):

                values = [
                    submission["assignment"],
                    submission["course_code"],
                    str(submission["attempt_number"]),
                    self.format_date(submission["submitted_at"]),
                    submission["status"]
                ]

                for column, value in enumerate(values):
                    table.setItem(
                        row,
                        column,
                        QTableWidgetItem(str(value or ""))
                    )

            layout.addWidget(table, 1)

            layout.addWidget(
                self.create_message(
                    "Your submitted written answers and attached files "
                    "are recorded in the database."
                )
            )

        layout.addStretch()

        return page

    # ======================================================
    # MY RESULTS
    # ======================================================

    def create_results_page(self):

        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(17)

        layout.addLayout(
            self.create_page_heading(
                "My Results",
                "View your marks, percentages and lecturer feedback."
            )
        )

        results = get_student_results(
            self.user["user_id"]
        )

        if results is None:

            layout.addWidget(
                self.create_message(
                    "Unable to retrieve your academic results."
                )
            )

        elif not results:

            layout.addWidget(
                self.create_message(
                    "No graded assignments are available yet."
                )
            )

        else:

            table = self.create_table([
                "Assignment",
                "Course",
                "Marks",
                "Percentage",
                "Lecturer",
                "Graded Date"
            ])

            table.setMinimumHeight(350)
            table.setRowCount(len(results))

            for row, result in enumerate(results):

                values = [
                    result["assignment"],
                    result["course_code"],
                    (
                        f'{result["marks_obtained"]} / '
                        f'{result["total_marks"]}'
                    ),
                    f'{result["percentage"]:.2f}%',
                    result["lecturer"],
                    self.format_date(result["graded_at"])
                ]

                for column, value in enumerate(values):
                    table.setItem(
                        row,
                        column,
                        QTableWidgetItem(str(value or ""))
                    )

            layout.addWidget(table, 1)

            feedback_title = QLabel("Lecturer Feedback")
            feedback_title.setStyleSheet("""
                font-size: 16px;
                font-weight: bold;
                color: #172B4D;
                padding-top: 10px;
            """)

            layout.addWidget(feedback_title)

            for result in results:
                feedback_card = self.create_card()

                feedback_layout = QVBoxLayout(feedback_card)
                feedback_layout.setContentsMargins(15, 12, 15, 12)

                assignment_label = QLabel(
                    result["assignment"]
                )

                assignment_label.setStyleSheet(
                    "font-weight: bold; color: #172B4D;"
                )

                feedback_label = QLabel(
                    result["feedback"]
                    or "No feedback provided."
                )

                feedback_label.setWordWrap(True)
                feedback_label.setStyleSheet(
                    "color: #526176; font-size: 12px;"
                )

                feedback_layout.addWidget(assignment_label)
                feedback_layout.addWidget(feedback_label)

                layout.addWidget(feedback_card)

        layout.addStretch()

        return page

    # ======================================================
    # NOTIFICATIONS
    # ======================================================

    def create_notifications_page(self):

        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(17)

        layout.addLayout(
            self.create_page_heading(
                "Notifications",
                "Stay updated with important academic information."
            )
        )

        notifications = get_student_notifications(
            self.user["user_id"]
        )

        if notifications is None:

            layout.addWidget(
                self.create_message(
                    "Unable to retrieve notifications."
                )
            )

        elif not notifications:

            layout.addWidget(
                self.create_message(
                    "You have no notifications at the moment."
                )
            )

        else:

            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setFrameShape(QFrame.Shape.NoFrame)

            container = QWidget()
            notifications_layout = QVBoxLayout(container)
            notifications_layout.setSpacing(12)

            for notification in notifications:

                card = self.create_card()

                card_layout = QVBoxLayout(card)
                card_layout.setContentsMargins(18, 15, 18, 15)
                card_layout.setSpacing(8)

                header = QHBoxLayout()

                title = QLabel(notification["title"])
                title.setStyleSheet("""
                    color: #172B4D;
                    font-size: 15px;
                    font-weight: bold;
                """)

                status = QLabel(
                    "Read" if notification["is_read"] else "Unread"
                )

                status.setStyleSheet("""
                    color: #2457B2;
                    font-size: 11px;
                    font-weight: bold;
                """)

                header.addWidget(title)
                header.addStretch()
                header.addWidget(status)

                message = QLabel(notification["message"])
                message.setWordWrap(True)
                message.setStyleSheet(
                    "color: #526176; font-size: 12px;"
                )

                notification_type = QLabel(
                    f'Type: {notification["notification_type"]}'
                )

                date = QLabel(
                    f'Created: {self.format_date(notification["created_at"])}'
                )

                for label in [notification_type, date]:
                    label.setStyleSheet(
                        "color: #8793A5; font-size: 10px;"
                    )

                card_layout.addLayout(header)
                card_layout.addWidget(message)
                card_layout.addWidget(notification_type)
                card_layout.addWidget(date)

                if not notification["is_read"]:
                    read_button = self.create_action_button(
                        "Mark as Read"
                    )

                    read_button.clicked.connect(
                        lambda checked=False, item=notification:
                        self.handle_mark_notification_read(item)
                    )

                    card_layout.addWidget(read_button)

                notifications_layout.addWidget(card)

            notifications_layout.addStretch()

            scroll.setWidget(container)
            layout.addWidget(scroll)

        return page

    def handle_mark_notification_read(self, notification):

        success = mark_notification_as_read(
            self.user["user_id"],
            notification["notification_id"]
        )

        if success:

            self.refresh_page(6)
            self.refresh_page(0)

        else:

            QMessageBox.warning(
                self,
                "Notification",
                "Unable to update this notification."
            )

    # ======================================================
    # MY PROFILE
    # ======================================================

    def create_profile_page(self):

        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(17)

        layout.addLayout(
            self.create_page_heading(
                "My Profile",
                "View your student account information."
            )
        )

        card = self.create_card()

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(25, 22, 25, 22)
        card_layout.setSpacing(15)

        full_name = (
            f'{self.user.get("first_name", "")} '
            f'{self.user.get("last_name", "")}'
        ).strip()

        details = [
            ("Full Name", full_name),
            (
                "Email Address",
                self.user.get("email", "Not available")
            ),
            (
                "Account Role",
                self.user.get("role", "Student").title()
            ),
            (
                "User ID",
                str(self.user.get("user_id", "Not available"))
            )
        ]

        for title, value in details:
            item_layout = QVBoxLayout()
            item_layout.setSpacing(4)

            title_label = QLabel(title)
            title_label.setStyleSheet("""
                color: #8793A5;
                font-size: 11px;
                font-weight: bold;
            """)

            value_label = QLabel(value)

            value_label.setTextInteractionFlags(
                Qt.TextInteractionFlag.TextSelectableByMouse
            )

            value_label.setStyleSheet("""
                color: #172B4D;
                font-size: 14px;
            """)

            item_layout.addWidget(title_label)
            item_layout.addWidget(value_label)

            card_layout.addLayout(item_layout)

        layout.addWidget(card)

        layout.addWidget(
            self.create_message(
                "Your profile information is based on your authenticated "
                "account. Profile editing will be added separately."
            )
        )

        layout.addStretch()

        return page

    # ======================================================
    # REFRESH PAGE DATA
    # ======================================================

    def refresh_page(self, page_index):

        page_builders = [
            self.create_overview,
            self.create_courses_page,
            self.create_learning_materials_page,
            self.create_assignments_page,
            self.create_submissions_page,
            self.create_results_page,
            self.create_notifications_page,
            self.create_profile_page
        ]

        if 0 <= page_index < len(page_builders):
            old_page = self.page_stack.widget(page_index)

            new_page = page_builders[page_index]()

            self.page_stack.removeWidget(old_page)
            old_page.deleteLater()

            self.page_stack.insertWidget(
                page_index,
                new_page
            )

            self.page_stack.setCurrentIndex(page_index)