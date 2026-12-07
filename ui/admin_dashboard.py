
# ui/admin_dashboard.py

import os

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QHBoxLayout, QGridLayout,
    QFrame, QPushButton, QTableWidget, QTableWidgetItem,
    QMessageBox, QInputDialog, QLineEdit, QComboBox,
    QDialog, QFormLayout, QDialogButtonBox, QTextEdit,
    QDateEdit, QSpinBox, QHeaderView
)

from ui.dashboard_base import DashboardBase

from services.dashboard_service import (
    get_admin_statistics,
    get_admin_profile,

    get_admin_students,
    create_admin_student,
    update_admin_student,
    set_admin_student_status,

    get_admin_lecturers,
    create_admin_lecturer,
    update_admin_lecturer,
    set_admin_lecturer_status,

    get_admin_departments,
    create_admin_department,
    update_admin_department,

    get_admin_courses,
    create_admin_course,
    update_admin_course,
    get_admin_lecturer_options,
    get_admin_department_options,
    get_admin_term_options,

    get_admin_terms,
    create_admin_term,
    update_admin_term,
    set_admin_term_status,

    get_admin_enrollments,
    get_admin_student_options,
    create_admin_enrollment,
    update_admin_enrollment_status,

    get_admin_announcements,
    create_admin_announcement,
    update_admin_announcement,
    delete_admin_announcement,

    get_admin_notifications,
    mark_admin_notification_as_read,

    get_admin_user_accounts,
    set_admin_user_account_status
)


class AdminDashboard(DashboardBase):

    def __init__(self, user):

        self.user = user
        self.user_id = user["user_id"]

        self.tables = {}

        menu_items = [
            "Overview",
            "Manage Students",
            "Manage Lecturers",
            "Manage Departments",
            "Manage Courses",
            "Academic Terms",
            "Manage Enrollments",
            "User Accounts",
            "Announcements",
            "Notifications",
            "My Profile"
        ]

        super().__init__(
            user,
            "Administrator",
            menu_items
        )

        self.build_pages()
        self.change_page(0)

    # =====================================================
    # GENERAL INTERFACE HELPERS
    # =====================================================

    def page_layout(self, title, description):

        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(15)

        heading = QLabel(title)
        heading.setStyleSheet("""
            color: #172B4D;
            font-size: 21px;
            font-weight: bold;
        """)

        subtitle = QLabel(description)
        subtitle.setWordWrap(True)
        subtitle.setStyleSheet("""
            color: #7B8799;
            font-size: 12px;
        """)

        layout.addWidget(heading)
        layout.addWidget(subtitle)

        return page, layout

    def make_button(self, text, callback, primary=False):

        button = QPushButton(text)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.clicked.connect(callback)

        if primary:
            button.setStyleSheet("""
                QPushButton {
                    background-color: #7041A5;
                    color: white;
                    border: none;
                    border-radius: 6px;
                    padding: 10px 17px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #5D348D;
                }
            """)
        else:
            button.setStyleSheet("""
                QPushButton {
                    background-color: white;
                    color: #172B4D;
                    border: 1px solid #DCE3ED;
                    border-radius: 6px;
                    padding: 9px 14px;
                }
                QPushButton:hover {
                    background-color: #F3EDFF;
                }
            """)

        return button

    def create_table(self, name, headers):

        table = QTableWidget()
        table.setColumnCount(len(headers))
        table.setHorizontalHeaderLabels(headers)

        table.setAlternatingRowColors(True)
        table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        table.setSelectionMode(
            QTableWidget.SelectionMode.SingleSelection
        )
        table.verticalHeader().setVisible(False)

        table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                alternate-background-color: #F8FAFD;
                border: 1px solid #E4EAF2;
                border-radius: 8px;
                gridline-color: #EDF0F5;
                color: #26364B;
            }
            QHeaderView::section {
                background-color: #F1F4F9;
                color: #172B4D;
                padding: 10px;
                border: none;
                font-weight: bold;
            }
        """)

        self.tables[name] = table

        return table

    def populate_table(self, table, rows, fields):

        table.setRowCount(0)

        if not rows:
            return

        for row_index, record in enumerate(rows):

            table.insertRow(row_index)

            for column_index, field in enumerate(fields):

                value = record.get(field, "")

                if value is None:
                    value = ""

                if isinstance(value, bool):
                    value = "Active" if value else "Inactive"

                item = QTableWidgetItem(str(value))

                item.setTextAlignment(
                    Qt.AlignmentFlag.AlignVCenter |
                    Qt.AlignmentFlag.AlignLeft
                )

                table.setItem(
                    row_index,
                    column_index,
                    item
                )

    def selected_id(self, table):

        row = table.currentRow()

        if row < 0:
            QMessageBox.warning(
                self,
                "Selection Required",
                "Please select a record first."
            )
            return None

        item = table.item(row, 0)

        if item is None:
            return None

        try:
            return int(item.text())
        except ValueError:
            return None

    def confirm_action(self, message):

        result = QMessageBox.question(
            self,
            "Confirm Action",
            message,
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No
        )

        return result == QMessageBox.StandardButton.Yes

    def show_result(self, result, success_message=None):

        if isinstance(result, tuple):

            success, message = result

            if success:
                QMessageBox.information(
                    self,
                    "Success",
                    message
                )
            else:
                QMessageBox.warning(
                    self,
                    "Operation Failed",
                    message
                )

            return success

        if result is False or result is None:

            QMessageBox.warning(
                self,
                "Operation Failed",
                "The operation could not be completed. "
                "Check the terminal for details."
            )

            return False

        QMessageBox.information(
            self,
            "Success",
            success_message or "Operation completed successfully."
        )

        return True

    def make_action_bar(self, layout, add_callback, edit_callback,
                        refresh_callback, status_callback=None):

        bar = QHBoxLayout()

        bar.addWidget(
            self.make_button("Add New", add_callback, True)
        )

        bar.addWidget(
            self.make_button("Edit Selected", edit_callback)
        )

        if status_callback:
            bar.addWidget(
                self.make_button("Change Status", status_callback)
            )

        bar.addStretch()

        bar.addWidget(
            self.make_button("Refresh", refresh_callback)
        )

        layout.addLayout(bar)

    def input_dialog(self, title, fields, existing=None):

        dialog = QDialog(self)
        dialog.setWindowTitle(title)
        dialog.setMinimumWidth(420)

        layout = QFormLayout(dialog)

        widgets = {}

        for field in fields:

            name = field["name"]
            label = field["label"]
            kind = field.get("type", "text")
            default = (
                existing.get(name)
                if existing else field.get("default", "")
            )

            if kind == "combo":

                widget = QComboBox()

                for option_text, option_value in field["options"]:
                    widget.addItem(
                        str(option_text),
                        option_value
                    )

                index = widget.findData(default)

                if index >= 0:
                    widget.setCurrentIndex(index)

            elif kind == "multiline":

                widget = QTextEdit()
                widget.setPlainText(str(default or ""))
                widget.setMaximumHeight(100)

            elif kind == "date":

                from PyQt6.QtCore import QDate

                widget = QDateEdit()
                widget.setCalendarPopup(True)

                if default:
                    date_text = str(default)[:10]
                    date = QDate.fromString(
                        date_text,
                        "yyyy-MM-dd"
                    )

                    if date.isValid():
                        widget.setDate(date)

            elif kind == "number":

                widget = QSpinBox()
                widget.setRange(
                    field.get("minimum", 1),
                    field.get("maximum", 100000)
                )
                widget.setValue(
                    int(default) if default not in ("", None) else 1
                )

            else:

                widget = QLineEdit()
                widget.setText(str(default or ""))

                if kind == "password":
                    widget.setEchoMode(
                        QLineEdit.EchoMode.Password
                    )

            widgets[name] = widget
            layout.addRow(label, widget)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save |
            QDialogButtonBox.StandardButton.Cancel
        )

        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)

        layout.addRow(buttons)

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return None

        values = {}

        for name, widget in widgets.items():

            if isinstance(widget, QComboBox):
                values[name] = widget.currentData()

            elif isinstance(widget, QTextEdit):
                values[name] = widget.toPlainText().strip()

            elif isinstance(widget, QDateEdit):
                values[name] = widget.date().toString("yyyy-MM-dd")

            elif isinstance(widget, QSpinBox):
                values[name] = widget.value()

            else:
                values[name] = widget.text().strip()

        return values

    # =====================================================
    # BUILD ALL DASHBOARD PAGES
    # =====================================================

    def build_pages(self):

        pages = [
            self.create_overview(),
            self.create_students_page(),
            self.create_lecturers_page(),
            self.create_departments_page(),
            self.create_courses_page(),
            self.create_terms_page(),
            self.create_enrollments_page(),
            self.create_accounts_page(),
            self.create_announcements_page(),
            self.create_notifications_page(),
            self.create_profile_page()
        ]

        titles = [
            "Overview",
            "Manage Students",
            "Manage Lecturers",
            "Manage Departments",
            "Manage Courses",
            "Academic Terms",
            "Manage Enrollments",
            "User Accounts",
            "Announcements",
            "Notifications",
            "My Profile"
        ]

        for title, page in zip(titles, pages):
            self.add_page(title, page)

    # =====================================================
    # 1. OVERVIEW
    # =====================================================

    def create_overview(self):

        page, layout = self.page_layout(
            "Administration Overview",
            "Monitor and manage the Student Learning Portal."
        )

        statistics = get_admin_statistics() or {}

        cards = [
            ("Registered Students", statistics.get("students", "--")),
            ("Lecturers", statistics.get("lecturers", "--")),
            ("Departments", statistics.get("departments", "--")),
            ("Courses", statistics.get("courses", "--"))
        ]

        grid = QGridLayout()
        grid.setSpacing(15)

        for index, (title, value) in enumerate(cards):

            card = QFrame()
            card.setMinimumHeight(125)

            card_layout = QVBoxLayout(card)

            heading = QLabel(title)
            heading.setStyleSheet(
                "color: #7B8799; font-size: 12px; font-weight: bold;"
            )

            number = QLabel(str(value))
            number.setStyleSheet(
                "color: #7041A5; font-size: 29px; font-weight: bold;"
            )

            card_layout.addWidget(heading)
            card_layout.addWidget(number)
            card_layout.addStretch()

            card.setStyleSheet("""
                QFrame {
                    background-color: white;
                    border: 1px solid #E4EAF2;
                    border-radius: 10px;
                }
            """)

            grid.addWidget(card, 0, index)

        layout.addLayout(grid)

        information = QFrame()
        info_layout = QVBoxLayout(information)

        info_heading = QLabel("System Administration")
        info_heading.setStyleSheet(
            "color: #172B4D; font-size: 16px; font-weight: bold;"
        )

        info_text = QLabel(
            "Use the administration menu to register students and lecturers, "
            "manage academic departments and courses, organize academic "
            "terms, monitor enrolments and control portal accounts."
        )
        info_text.setWordWrap(True)
        info_text.setStyleSheet(
            "color: #7B8799; font-size: 12px;"
        )

        info_layout.addWidget(info_heading)
        info_layout.addWidget(info_text)

        information.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #E4EAF2;
                border-radius: 10px;
            }
        """)

        layout.addWidget(information)
        layout.addStretch()

        return page

    # =====================================================
    # 2. STUDENT MANAGEMENT
    # =====================================================

    def create_students_page(self):

        page, layout = self.page_layout(
            "Manage Students",
            "Register students, update student records and manage their accounts."
        )

        table = self.create_table(
            "students",
            [
                "Student ID", "Student Number", "First Name",
                "Last Name", "Email", "Department", "Status"
            ]
        )

        self.make_action_bar(
            layout,
            self.add_student,
            self.edit_student,
            self.refresh_students,
            self.toggle_student_status
        )

        layout.addWidget(table)
        self.refresh_students()

        return page

    def refresh_students(self):

        rows = get_admin_students() or []

        self.populate_table(
            self.tables["students"],
            rows,
            [
                "student_id",
                "student_number",
                "first_name",
                "last_name",
                "email",
                "department_name",
                "is_active"
            ]
        )

    def student_fields(self, existing=None):

        departments = get_admin_department_options() or []

        department_options = [
            (item["department_name"], item["department_id"])
            for item in departments
        ]

        fields = [
            {"name": "first_name", "label": "First Name"},
            {"name": "last_name", "label": "Last Name"},
            {"name": "email", "label": "Email"},
            {"name": "student_number", "label": "Student Number"},
            {
                "name": "department_id",
                "label": "Department",
                "type": "combo",
                "options": department_options
            },
            {"name": "date_of_birth", "label": "Date of Birth"},
            {"name": "gender", "label": "Gender"},
            {"name": "phone_number", "label": "Phone Number"},
            {"name": "address", "label": "Address"}
        ]

        return self.input_dialog(
            "Student Information",
            fields,
            existing
        )

    def add_student(self):

        values = self.student_fields()

        if not values:
            return

        password, accepted = QInputDialog.getText(
            self,
            "Initial Password",
            "Enter the student's initial password:",
            QLineEdit.EchoMode.Password
        )

        if not accepted or not password:
            return

        result = create_admin_student(
            values["first_name"],
            values["last_name"],
            values["email"],
            password,
            values["student_number"],
            values["department_id"],
            values["date_of_birth"] or None,
            values["gender"] or None,
            values["phone_number"] or None,
            values["address"] or None
        )

        if self.show_result(result, "Student registered successfully."):
            self.refresh_students()

    def edit_student(self):

        table = self.tables["students"]
        student_id = self.selected_id(table)

        if student_id is None:
            return

        rows = get_admin_students() or []
        record = next(
            (item for item in rows if item["student_id"] == student_id),
            None
        )

        if not record:
            return

        values = self.student_fields(record)

        if not values:
            return

        result = update_admin_student(
            student_id,
            values["first_name"],
            values["last_name"],
            values["email"],
            values["student_number"],
            values["department_id"],
            values["date_of_birth"] or None,
            values["gender"] or None,
            values["phone_number"] or None,
            values["address"] or None
        )

        if self.show_result(result, "Student record updated."):
            self.refresh_students()

    def toggle_student_status(self):

        student_id = self.selected_id(self.tables["students"])

        if student_id is None:
            return

        rows = get_admin_students() or []
        record = next(
            (item for item in rows if item["student_id"] == student_id),
            None
        )

        if not record:
            return

        new_status = not record["is_active"]

        if not self.confirm_action(
            "Are you sure you want to change this student's account status?"
        ):
            return

        result = set_admin_student_status(
            record["user_id"],
            new_status
        )

        if self.show_result(result):
            self.refresh_students()

    # =====================================================
    # 3. LECTURER MANAGEMENT
    # =====================================================

    def create_lecturers_page(self):

        page, layout = self.page_layout(
            "Manage Lecturers",
            "Register and maintain academic staff records."
        )

        table = self.create_table(
            "lecturers",
            [
                "Lecturer ID", "Staff Number", "First Name",
                "Last Name", "Email", "Department", "Status"
            ]
        )

        self.make_action_bar(
            layout,
            self.add_lecturer,
            self.edit_lecturer,
            self.refresh_lecturers,
            self.toggle_lecturer_status
        )

        layout.addWidget(table)
        self.refresh_lecturers()

        return page

    def refresh_lecturers(self):

        rows = get_admin_lecturers() or []

        self.populate_table(
            self.tables["lecturers"],
            rows,
            [
                "lecturer_id",
                "staff_number",
                "first_name",
                "last_name",
                "email",
                "department_name",
                "is_active"
            ]
        )

    def lecturer_fields(self, existing=None):

        departments = get_admin_department_options() or []

        options = [
            (item["department_name"], item["department_id"])
            for item in departments
        ]

        fields = [
            {"name": "first_name", "label": "First Name"},
            {"name": "last_name", "label": "Last Name"},
            {"name": "email", "label": "Email"},
            {"name": "staff_number", "label": "Staff Number"},
            {
                "name": "department_id",
                "label": "Department",
                "type": "combo",
                "options": options
            },
            {"name": "qualification", "label": "Qualification"},
            {"name": "specialization", "label": "Specialization"},
            {"name": "phone_number", "label": "Phone Number"}
        ]

        return self.input_dialog(
            "Lecturer Information",
            fields,
            existing
        )

    def add_lecturer(self):

        values = self.lecturer_fields()

        if not values:
            return

        password, accepted = QInputDialog.getText(
            self,
            "Initial Password",
            "Enter the lecturer's initial password:",
            QLineEdit.EchoMode.Password
        )

        if not accepted or not password:
            return

        result = create_admin_lecturer(
            values["first_name"],
            values["last_name"],
            values["email"],
            password,
            values["staff_number"],
            values["department_id"],
            values["qualification"] or None,
            values["specialization"] or None,
            values["phone_number"] or None
        )

        if self.show_result(result, "Lecturer registered successfully."):
            self.refresh_lecturers()

    def edit_lecturer(self):

        lecturer_id = self.selected_id(self.tables["lecturers"])

        if lecturer_id is None:
            return

        rows = get_admin_lecturers() or []
        record = next(
            (item for item in rows if item["lecturer_id"] == lecturer_id),
            None
        )

        if not record:
            return

        values = self.lecturer_fields(record)

        if not values:
            return

        result = update_admin_lecturer(
            lecturer_id,
            values["first_name"],
            values["last_name"],
            values["email"],
            values["staff_number"],
            values["department_id"],
            values["qualification"] or None,
            values["specialization"] or None,
            values["phone_number"] or None
        )

        if self.show_result(result, "Lecturer record updated."):
            self.refresh_lecturers()

    def toggle_lecturer_status(self):

        lecturer_id = self.selected_id(self.tables["lecturers"])

        if lecturer_id is None:
            return

        rows = get_admin_lecturers() or []
        record = next(
            (item for item in rows if item["lecturer_id"] == lecturer_id),
            None
        )

        if not record:
            return

        new_status = not record["is_active"]

        if not self.confirm_action(
            "Are you sure you want to change this lecturer's account status?"
        ):
            return

        result = set_admin_lecturer_status(
            record["user_id"],
            new_status
        )

        if self.show_result(result):
            self.refresh_lecturers()

    # =====================================================
    # 4. DEPARTMENT MANAGEMENT
    # =====================================================

    def create_departments_page(self):

        page, layout = self.page_layout(
            "Manage Departments",
            "Create and maintain academic departments."
        )

        table = self.create_table(
            "departments",
            [
                "Department ID", "Department Name",
                "Department Code", "Students",
                "Lecturers", "Courses"
            ]
        )

        bar = QHBoxLayout()

        bar.addWidget(
            self.make_button("Add Department", self.add_department, True)
        )

        bar.addWidget(
            self.make_button("Edit Selected", self.edit_department)
        )

        bar.addStretch()

        bar.addWidget(
            self.make_button("Refresh", self.refresh_departments)
        )

        layout.addLayout(bar)
        layout.addWidget(table)

        self.refresh_departments()

        return page

    def refresh_departments(self):

        rows = get_admin_departments() or []

        self.populate_table(
            self.tables["departments"],
            rows,
            [
                "department_id",
                "department_name",
                "department_code",
                "student_count",
                "lecturer_count",
                "course_count"
            ]
        )

    def department_fields(self, existing=None):

        fields = [
            {"name": "department_name", "label": "Department Name"},
            {"name": "department_code", "label": "Department Code"},
            {
                "name": "description",
                "label": "Description",
                "type": "multiline"
            }
        ]

        return self.input_dialog(
            "Department Information",
            fields,
            existing
        )

    def add_department(self):

        values = self.department_fields()

        if not values:
            return

        result = create_admin_department(
            values["department_name"],
            values["department_code"],
            values["description"] or None
        )

        if self.show_result(result, "Department created successfully."):
            self.refresh_departments()

    def edit_department(self):

        department_id = self.selected_id(self.tables["departments"])

        if department_id is None:
            return

        rows = get_admin_departments() or []
        record = next(
            (item for item in rows if item["department_id"] == department_id),
            None
        )

        if not record:
            return

        values = self.department_fields(record)

        if not values:
            return

        result = update_admin_department(
            department_id,
            values["department_name"],
            values["department_code"],
            values["description"] or None
        )

        if self.show_result(result, "Department updated successfully."):
            self.refresh_departments()

    # =====================================================
    # 5. COURSE MANAGEMENT
    # =====================================================

    def create_courses_page(self):

        page, layout = self.page_layout(
            "Manage Courses",
            "Create and update academic courses and their assignments."
        )

        table = self.create_table(
            "courses",
            [
                "Course ID", "Course Code", "Course Name",
                "Department", "Lecturer", "Credit Hours"
            ]
        )

        bar = QHBoxLayout()

        bar.addWidget(
            self.make_button("Add Course", self.add_course, True)
        )

        bar.addWidget(
            self.make_button("Edit Selected", self.edit_course)
        )

        bar.addStretch()

        bar.addWidget(
            self.make_button("Refresh", self.refresh_courses)
        )

        layout.addLayout(bar)
        layout.addWidget(table)

        self.refresh_courses()

        return page

    def refresh_courses(self):

        rows = get_admin_courses() or []

        self.populate_table(
            self.tables["courses"],
            rows,
            [
                "course_id",
                "course_code",
                "course_name",
                "department_name",
                "lecturer_name",
                "credit_hours"
            ]
        )

    def course_fields(self, existing=None):

        departments = get_admin_department_options() or []
        lecturers = get_admin_lecturer_options() or []
        terms = get_admin_term_options() or []

        fields = [
            {"name": "course_code", "label": "Course Code"},
            {"name": "course_name", "label": "Course Name"},
            {
                "name": "description",
                "label": "Description",
                "type": "multiline"
            },
            {
                "name": "department_id",
                "label": "Department",
                "type": "combo",
                "options": [
                    (item["department_name"], item["department_id"])
                    for item in departments
                ]
            },
            {
                "name": "lecturer_id",
                "label": "Lecturer",
                "type": "combo",
                "options": [
                    (
                        item["lecturer_name"],
                        item["lecturer_id"]
                    )
                    for item in lecturers
                ]
            },
            {
                "name": "term_id",
                "label": "Academic Term",
                "type": "combo",
                "options": [
                    (item["term_name"], item["term_id"])
                    for item in terms
                ]
            },
            {
                "name": "credit_hours",
                "label": "Credit Hours",
                "type": "number",
                "minimum": 1,
                "maximum": 20
            }
        ]

        return self.input_dialog(
            "Course Information",
            fields,
            existing
        )

    def add_course(self):

        values = self.course_fields()

        if not values:
            return

        result = create_admin_course(
            values["course_code"],
            values["course_name"],
            values["description"] or None,
            values["department_id"],
            values["lecturer_id"],
            values["term_id"],
            values["credit_hours"]
        )

        if self.show_result(result, "Course created successfully."):
            self.refresh_courses()

    def edit_course(self):

        course_id = self.selected_id(self.tables["courses"])

        if course_id is None:
            return

        rows = get_admin_courses() or []
        record = next(
            (item for item in rows if item["course_id"] == course_id),
            None
        )

        if not record:
            return

        values = self.course_fields(record)

        if not values:
            return

        result = update_admin_course(
            course_id,
            values["course_code"],
            values["course_name"],
            values["description"] or None,
            values["department_id"],
            values["lecturer_id"],
            values["term_id"],
            values["credit_hours"]
        )

        if self.show_result(result, "Course updated successfully."):
            self.refresh_courses()

    # =====================================================
    # 6. ACADEMIC TERMS
    # =====================================================

    def create_terms_page(self):

        page, layout = self.page_layout(
            "Academic Terms",
            "Manage academic years, semesters and term status."
        )

        table = self.create_table(
            "terms",
            [
                "Term ID", "Term Name", "Academic Year",
                "Start Date", "End Date", "Status"
            ]
        )

        bar = QHBoxLayout()

        bar.addWidget(
            self.make_button("Add Term", self.add_term, True)
        )

        bar.addWidget(
            self.make_button("Edit Selected", self.edit_term)
        )

        bar.addWidget(
            self.make_button("Change Status", self.change_term_status)
        )

        bar.addStretch()

        bar.addWidget(
            self.make_button("Refresh", self.refresh_terms)
        )

        layout.addLayout(bar)
        layout.addWidget(table)

        self.refresh_terms()

        return page

    def refresh_terms(self):

        rows = get_admin_terms() or []

        self.populate_table(
            self.tables["terms"],
            rows,
            [
                "term_id",
                "term_name",
                "academic_year",
                "start_date",
                "end_date",
                "status"
            ]
        )

    def term_fields(self, existing=None):

        fields = [
            {"name": "term_name", "label": "Term Name"},
            {"name": "academic_year", "label": "Academic Year"},
            {"name": "start_date", "label": "Start Date"},
            {"name": "end_date", "label": "End Date"},
            {
                "name": "status",
                "label": "Status",
                "type": "combo",
                "options": [
                    ("Upcoming", "Upcoming"),
                    ("Active", "Active"),
                    ("Completed", "Completed")
                ]
            }
        ]

        return self.input_dialog(
            "Academic Term",
            fields,
            existing
        )

    def add_term(self):

        values = self.term_fields()

        if not values:
            return

        result = create_admin_term(
            values["term_name"],
            values["academic_year"],
            values["start_date"],
            values["end_date"],
            values["status"]
        )

        if self.show_result(result, "Academic term created."):
            self.refresh_terms()

    def edit_term(self):

        term_id = self.selected_id(self.tables["terms"])

        if term_id is None:
            return

        rows = get_admin_terms() or []
        record = next(
            (item for item in rows if item["term_id"] == term_id),
            None
        )

        if not record:
            return

        values = self.term_fields(record)

        if not values:
            return

        result = update_admin_term(
            term_id,
            values["term_name"],
            values["academic_year"],
            values["start_date"],
            values["end_date"],
            values["status"]
        )

        if self.show_result(result, "Academic term updated."):
            self.refresh_terms()

    def change_term_status(self):

        term_id = self.selected_id(self.tables["terms"])

        if term_id is None:
            return

        status, accepted = QInputDialog.getItem(
            self,
            "Term Status",
            "Select the new status:",
            ["Upcoming", "Active", "Completed"],
            0,
            False
        )

        if not accepted:
            return

        result = set_admin_term_status(term_id, status)

        if self.show_result(result):
            self.refresh_terms()

    # =====================================================
    # 7. ENROLLMENT MANAGEMENT
    # =====================================================

    def create_enrollments_page(self):

        page, layout = self.page_layout(
            "Manage Enrollments",
            "View student course registrations and manage enrolment status."
        )

        table = self.create_table(
            "enrollments",
            [
                "Enrollment ID", "Student Number",
                "Student Name", "Course Code",
                "Course Name", "Enrollment Date", "Status"
            ]
        )

        bar = QHBoxLayout()

        bar.addWidget(
            self.make_button("Enroll Student", self.add_enrollment, True)
        )

        bar.addWidget(
            self.make_button("Change Status", self.change_enrollment_status)
        )

        bar.addStretch()

        bar.addWidget(
            self.make_button("Refresh", self.refresh_enrollments)
        )

        layout.addLayout(bar)
        layout.addWidget(table)

        self.refresh_enrollments()

        return page

    def refresh_enrollments(self):

        rows = get_admin_enrollments() or []

        self.populate_table(
            self.tables["enrollments"],
            rows,
            [
                "enrollment_id",
                "student_number",
                "student_name",
                "course_code",
                "course_name",
                "enrollment_date",
                "status"
            ]
        )

    def add_enrollment(self):

        students = get_admin_student_options() or []
        courses = get_admin_courses() or []

        fields = [
            {
                "name": "student_id",
                "label": "Student",
                "type": "combo",
                "options": [
                    (
                        item["student_name"],
                        item["student_id"]
                    )
                    for item in students
                ]
            },
            {
                "name": "course_id",
                "label": "Course",
                "type": "combo",
                "options": [
                    (
                        item["course_code"] + " - " + item["course_name"],
                        item["course_id"]
                    )
                    for item in courses
                ]
            }
        ]

        values = self.input_dialog(
            "Student Enrollment",
            fields
        )

        if not values:
            return

        result = create_admin_enrollment(
            values["student_id"],
            values["course_id"]
        )

        if self.show_result(result, "Student enrolled successfully."):
            self.refresh_enrollments()

    def change_enrollment_status(self):

        enrollment_id = self.selected_id(
            self.tables["enrollments"]
        )

        if enrollment_id is None:
            return

        status, accepted = QInputDialog.getItem(
            self,
            "Enrollment Status",
            "Select the new status:",
            ["Enrolled", "Dropped", "Completed"],
            0,
            False
        )

        if not accepted:
            return

        result = update_admin_enrollment_status(
            enrollment_id,
            status
        )

        if self.show_result(result):
            self.refresh_enrollments()

    # =====================================================
    # 8. USER ACCOUNT MANAGEMENT
    # =====================================================

    def create_accounts_page(self):

        page, layout = self.page_layout(
            "User Accounts",
            "Monitor portal accounts and control account access."
        )

        table = self.create_table(
            "accounts",
            [
                "User ID", "First Name", "Last Name",
                "Email", "Role", "Status", "Created At"
            ]
        )

        bar = QHBoxLayout()

        bar.addWidget(
            self.make_button(
                "Activate / Deactivate",
                self.toggle_user_account,
                True
            )
        )

        bar.addStretch()

        bar.addWidget(
            self.make_button("Refresh", self.refresh_accounts)
        )

        layout.addLayout(bar)
        layout.addWidget(table)

        self.refresh_accounts()

        return page

    def refresh_accounts(self):

        rows = get_admin_user_accounts() or []

        self.populate_table(
            self.tables["accounts"],
            rows,
            [
                "user_id",
                "first_name",
                "last_name",
                "email",
                "role",
                "is_active",
                "created_at"
            ]
        )

    def toggle_user_account(self):

        user_id = self.selected_id(self.tables["accounts"])

        if user_id is None:
            return

        rows = get_admin_user_accounts() or []

        record = next(
            (item for item in rows if item["user_id"] == user_id),
            None
        )

        if not record:
            return

        new_status = not record["is_active"]

        action = "activate" if new_status else "deactivate"

        if not self.confirm_action(
            f"Are you sure you want to {action} this account?"
        ):
            return

        result = set_admin_user_account_status(
            user_id,
            new_status,
            self.user_id
        )

        if self.show_result(result):
            self.refresh_accounts()

    # =====================================================
    # 9. ANNOUNCEMENTS
    # =====================================================

    def create_announcements_page(self):

        page, layout = self.page_layout(
            "Announcements",
            "Publish and manage institutional and academic announcements."
        )

        table = self.create_table(
            "announcements",
            [
                "Announcement ID", "Title",
                "Target Audience", "Course",
                "Status", "Published At"
            ]
        )

        bar = QHBoxLayout()

        bar.addWidget(
            self.make_button(
                "Create Announcement",
                self.add_announcement,
                True
            )
        )

        bar.addWidget(
            self.make_button(
                "Edit Selected",
                self.edit_announcement
            )
        )

        bar.addWidget(
            self.make_button(
                "Delete Selected",
                self.delete_announcement
            )
        )

        bar.addStretch()

        bar.addWidget(
            self.make_button("Refresh", self.refresh_announcements)
        )

        layout.addLayout(bar)
        layout.addWidget(table)

        self.refresh_announcements()

        return page

    def refresh_announcements(self):

        rows = get_admin_announcements() or []

        self.populate_table(
            self.tables["announcements"],
            rows,
            [
                "announcement_id",
                "title",
                "target_audience",
                "course_name",
                "status",
                "published_at"
            ]
        )

    def announcement_fields(self, existing=None):

        courses = get_admin_courses() or []

        options = [("All Courses / Institutional", None)]

        options.extend([
            (
                item["course_code"] + " - " + item["course_name"],
                item["course_id"]
            )
            for item in courses
        ])

        fields = [
            {
                "name": "title",
                "label": "Announcement Title"
            },
            {
                "name": "message",
                "label": "Message",
                "type": "multiline"
            },
            {
                "name": "target_audience",
                "label": "Target Audience",
                "type": "combo",
                "options": [
                    ("Everyone", "Everyone"),
                    ("Students", "Students"),
                    ("Lecturers", "Lecturers")
                ]
            },
            {
                "name": "course_id",
                "label": "Course",
                "type": "combo",
                "options": options
            },
            {
                "name": "status",
                "label": "Status",
                "type": "combo",
                "options": [
                    ("Published", "Published"),
                    ("Draft", "Draft")
                ]
            }
        ]

        return self.input_dialog(
            "Announcement",
            fields,
            existing
        )

    def add_announcement(self):

        values = self.announcement_fields()

        if not values:
            return

        result = create_admin_announcement(
            self.user_id,
            values["title"],
            values["message"],
            values["target_audience"],
            values["course_id"],
            values["status"]
        )

        if self.show_result(result, "Announcement created successfully."):
            self.refresh_announcements()

    def edit_announcement(self):

        announcement_id = self.selected_id(
            self.tables["announcements"]
        )

        if announcement_id is None:
            return

        rows = get_admin_announcements() or []

        record = next(
            (
                item for item in rows
                if item["announcement_id"] == announcement_id
            ),
            None
        )

        if not record:
            return

        values = self.announcement_fields(record)

        if not values:
            return

        result = update_admin_announcement(
            announcement_id,
            values["title"],
            values["message"],
            values["target_audience"],
            values["course_id"],
            values["status"]
        )

        if self.show_result(result, "Announcement updated."):
            self.refresh_announcements()

    def delete_announcement(self):

        announcement_id = self.selected_id(
            self.tables["announcements"]
        )

        if announcement_id is None:
            return

        if not self.confirm_action(
            "Are you sure you want to delete this announcement?"
        ):
            return

        result = delete_admin_announcement(announcement_id)

        if self.show_result(result, "Announcement deleted."):
            self.refresh_announcements()

    # =====================================================
    # 10. NOTIFICATIONS
    # =====================================================

    def create_notifications_page(self):

        page, layout = self.page_layout(
            "Notifications",
            "Monitor notifications generated by the Student Learning Portal."
        )

        table = self.create_table(
            "notifications",
            [
                "Notification ID", "User",
                "Title", "Message",
                "Type", "Read Status", "Created At"
            ]
        )

        bar = QHBoxLayout()

        bar.addWidget(
            self.make_button(
                "Mark Selected as Read",
                self.mark_selected_notification,
                True
            )
        )

        bar.addStretch()

        bar.addWidget(
            self.make_button("Refresh", self.refresh_notifications)
        )

        layout.addLayout(bar)
        layout.addWidget(table)

        self.refresh_notifications()

        return page

    def refresh_notifications(self):

        rows = get_admin_notifications() or []

        self.populate_table(
            self.tables["notifications"],
            rows,
            [
                "notification_id",
                "user_name",
                "title",
                "message",
                "notification_type",
                "is_read",
                "created_at"
            ]
        )

    def mark_selected_notification(self):

        notification_id = self.selected_id(
            self.tables["notifications"]
        )

        if notification_id is None:
            return

        result = mark_admin_notification_as_read(
            notification_id
        )

        if self.show_result(result):
            self.refresh_notifications()

    # =====================================================
    # 11. ADMINISTRATOR PROFILE
    # =====================================================

    def create_profile_page(self):

        page, layout = self.page_layout(
            "My Profile",
            "View your administrator account information."
        )

        profile = get_admin_profile(self.user_id) or {}

        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #E4EAF2;
                border-radius: 10px;
            }
        """)

        card_layout = QFormLayout(card)
        card_layout.setContentsMargins(35, 30, 35, 30)
        card_layout.setHorizontalSpacing(30)
        card_layout.setVerticalSpacing(20)
        card_layout.setLabelAlignment(
            Qt.AlignmentFlag.AlignRight |
            Qt.AlignmentFlag.AlignVCenter
        )

        fields = [
            ("Administrator Number", "admin_number"),
            ("First Name", "first_name"),
            ("Last Name", "last_name"),
            ("Email Address", "email"),
            ("Department", "department"),
            ("Administrator Level", "admin_level"),
            ("Appointment Date", "appointment_date")
        ]

        for label, key in fields:
            label_widget = QLabel(label + ":")

            label_widget.setStyleSheet("""
                QLabel {
                    color: #172B4D;
                    background-color: transparent;
                    border: none;
                    font-size: 14px;
                    font-weight: 600;
                    padding: 8px;
                }
            """)

            value = QLabel(str(profile.get(key) or "Not available"))
            value.setWordWrap(True)
            value.setMinimumHeight(48)
            value.setMinimumWidth(160)
            value.setAlignment(Qt.AlignmentFlag.AlignCenter)

            value.setStyleSheet("""
                QLabel {
                    color: #172B4D;
                    background-color: #F4F7FB;
                    border: 1px solid #DCE4EF;
                    border-radius: 6px;
                    font-size: 14px;
                    font-weight: bold;
                    padding: 10px 14px;
                }
            """)
            card_layout.addRow(label_widget, value)

        layout.addWidget(card)
        layout.addStretch()

        return page
