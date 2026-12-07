
# ui/login.py

from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QFrame,
    QSpacerItem,
    QSizePolicy,
    QMessageBox,
    QToolButton,
    QGraphicsDropShadowEffect
)
from services.auth_services import authenticate_user
from ui.student_dashboard import StudentDashboard
from ui.lecturer_dashboard import LecturerDashboard
from ui.admin_dashboard import AdminDashboard

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QFont


class LoginWindow(QWidget):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Student Learning Portal | Sign In")
        self.setMinimumSize(900, 620)
        self.resize(1050, 680)

        self.password_visible = False

        self.setup_ui()
        self.apply_styles()

    def setup_ui(self):

        # Main horizontal layout
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # ==========================================
        # LEFT BRANDING PANEL
        # ==========================================

        left_panel = QFrame()
        left_panel.setObjectName("leftPanel")
        left_panel.setMinimumWidth(390)

        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(55, 55, 55, 45)
        left_layout.setSpacing(20)

        # Brand logo
        logo = QLabel("SLP")
        logo.setObjectName("logo")
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo.setFixedSize(65, 65)

        brand_name = QLabel("STUDENT\nLEARNING PORTAL")
        brand_name.setObjectName("brandName")

        brand_header = QHBoxLayout()
        brand_header.setSpacing(15)
        brand_header.addWidget(logo)
        brand_header.addWidget(brand_name)
        brand_header.addStretch()

        left_layout.addLayout(brand_header)
        left_layout.addStretch()

        welcome_label = QLabel("Learn.\nGrow.\nSucceed.")
        welcome_label.setObjectName("welcomeLabel")

        description = QLabel(
            "Your academic journey, organised in one place. "
            "Access courses, learning materials, assignments "
            "and academic progress through one platform."
        )
        description.setObjectName("description")
        description.setWordWrap(True)

        left_layout.addWidget(welcome_label)
        left_layout.addWidget(description)

        left_layout.addSpacing(35)

        feature_1 = self.create_feature(
            "01",
            "Access your courses",
            "Stay connected with your enrolled courses."
        )

        feature_2 = self.create_feature(
            "02",
            "Manage assignments",
            "Keep track of academic tasks and submissions."
        )

        feature_3 = self.create_feature(
            "03",
            "Monitor your progress",
            "View results and follow your academic journey."
        )

        left_layout.addWidget(feature_1)
        left_layout.addWidget(feature_2)
        left_layout.addWidget(feature_3)

        left_layout.addStretch()

        footer_left = QLabel("A smarter way to manage learning.")
        footer_left.setObjectName("leftFooter")
        left_layout.addWidget(footer_left)

        # ==========================================
        # RIGHT LOGIN PANEL
        # ==========================================

        right_panel = QFrame()
        right_panel.setObjectName("rightPanel")

        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(65, 55, 65, 45)

        right_layout.addStretch()

        form_card = QFrame()
        form_card.setObjectName("formCard")

        form_layout = QVBoxLayout(form_card)
        form_layout.setContentsMargins(35, 35, 35, 35)
        form_layout.setSpacing(13)

        welcome = QLabel("Welcome back")
        welcome.setObjectName("formHeading")

        subtitle = QLabel(
            "Sign in to access your learning portal."
        )
        subtitle.setObjectName("formSubtitle")

        form_layout.addWidget(welcome)
        form_layout.addWidget(subtitle)

        form_layout.addSpacing(22)

        # Email label
        email_label = QLabel("Email address")
        email_label.setObjectName("fieldLabel")

        self.email_input = QLineEdit()
        self.email_input.setObjectName("inputField")
        self.email_input.setPlaceholderText(
            "e.g. student@example.com"
        )
        self.email_input.setMinimumHeight(50)

        self.email_input.setClearButtonEnabled(True)

        form_layout.addWidget(email_label)
        form_layout.addWidget(self.email_input)

        form_layout.addSpacing(10)

        # Password label
        password_label = QLabel("Password")
        password_label.setObjectName("fieldLabel")

        # Password input and visibility button
        password_container = QWidget()
        password_layout = QHBoxLayout(password_container)
        password_layout.setContentsMargins(0, 0, 0, 0)
        password_layout.setSpacing(5)

        self.password_input = QLineEdit()
        self.password_input.setObjectName("passwordField")
        self.password_input.setPlaceholderText(
            "Enter your password"
        )
        self.password_input.setMinimumHeight(50)

        self.password_input.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        self.password_toggle = QToolButton()
        self.password_toggle.setObjectName("passwordToggle")
        self.password_toggle.setText("SHOW")
        self.password_toggle.setCursor(
            Qt.CursorShape.PointingHandCursor
        )
        self.password_toggle.clicked.connect(
            self.toggle_password_visibility
        )

        password_layout.addWidget(self.password_input)
        password_layout.addWidget(self.password_toggle)

        form_layout.addWidget(password_label)
        form_layout.addWidget(password_container)



        # Login button
        self.login_button = QPushButton("Sign In")
        self.login_button.setObjectName("loginButton")
        self.login_button.setMinimumHeight(52)
        self.login_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        self.login_button.clicked.connect(self.handle_login)

        form_layout.addWidget(self.login_button)

        # Divider
        divider = QFrame()
        divider.setObjectName("divider")
        divider.setFrameShape(
            QFrame.Shape.HLine
        )

        form_layout.addSpacing(10)
        form_layout.addWidget(divider)
        form_layout.addSpacing(10)

        account_note = QLabel(
            "Access is provided through your registered "
            "student, lecturer or administrator account."
        )
        account_note.setObjectName("accountNote")
        account_note.setWordWrap(True)
        account_note.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        form_layout.addWidget(account_note)

        right_layout.addWidget(form_card)
        right_layout.addStretch()

        footer_right = QLabel(
            "STUDENT LEARNING PORTAL  |  SECURE ACCESS"
        )
        footer_right.setObjectName("rightFooter")
        footer_right.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        right_layout.addWidget(footer_right)

        # Add both panels to main layout
        main_layout.addWidget(left_panel, 5)
        main_layout.addWidget(right_panel, 6)

        # Pressing Enter in password field attempts sign-in
        self.password_input.returnPressed.connect(
            self.handle_login
        )

    def create_feature(self, number, title, description):

        feature = QWidget()
        layout = QHBoxLayout(feature)
        layout.setContentsMargins(0, 8, 0, 8)
        layout.setSpacing(15)

        number_label = QLabel(number)
        number_label.setObjectName("featureNumber")
        number_label.setFixedSize(38, 38)
        number_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        text_layout = QVBoxLayout()
        text_layout.setSpacing(3)

        title_label = QLabel(title)
        title_label.setObjectName("featureTitle")

        description_label = QLabel(description)
        description_label.setObjectName("featureDescription")
        description_label.setWordWrap(True)

        text_layout.addWidget(title_label)
        text_layout.addWidget(description_label)

        layout.addWidget(number_label)
        layout.addLayout(text_layout, 1)

        return feature

    def toggle_password_visibility(self):

        self.password_visible = not self.password_visible

        if self.password_visible:
            self.password_input.setEchoMode(
                QLineEdit.EchoMode.Normal
            )
            self.password_toggle.setText("HIDE")

        else:
            self.password_input.setEchoMode(
                QLineEdit.EchoMode.Password
            )
            self.password_toggle.setText("SHOW")

    def handle_login(self):

        email = self.email_input.text().strip()
        password = self.password_input.text()

        if not email:
            QMessageBox.warning(
                self,
                "Missing email",
                "Please enter your email address."
            )
            self.email_input.setFocus()
            return

        if not password:
            QMessageBox.warning(
                self,
                "Missing password",
                "Please enter your password."
            )
            self.password_input.setFocus()
            return

        # Authenticate against PostgreSQL
        self.login_button.setEnabled(False)
        self.login_button.setText("Signing in...")

        try:
            user = authenticate_user(email, password)

        finally:
            self.login_button.setEnabled(True)
            self.login_button.setText("Sign In")

        if user is None:
            QMessageBox.warning(
                self,
                "Login failed",
                "Invalid email or password, or your account is inactive."
            )
            self.password_input.clear()
            self.password_input.setFocus()
            return

        # Open the appropriate dashboard
        role = user["role"].lower()

        if role == "student":
            self.dashboard_window = StudentDashboard(user)

        elif role == "lecturer":
            self.dashboard_window = LecturerDashboard(user)

        elif role == "administrator":
            self.dashboard_window = AdminDashboard(user)

        else:
            QMessageBox.critical(
                self,
                "Access error",
                "Your account has an unrecognised user role."
            )
            return

        self.dashboard_window.show()
        self.close()

    def apply_styles(self):

        self.setStyleSheet("""
            QWidget {
                font-family: 'Arial';
            }

            #leftPanel {
                background-color: #101D36;
            }

            #rightPanel {
                background-color: #F4F7FB;
            }

            #logo {
                background-color: #315A9B;
                color: white;
                border-radius: 12px;
                font-size: 19px;
                font-weight: bold;
            }

            #brandName {
                color: white;
                font-size: 14px;
                font-weight: bold;
                letter-spacing: 1px;
            }

            #welcomeLabel {
                color: white;
                font-size: 43px;
                font-weight: bold;
            }

            #description {
                color: #B8C5D9;
                font-size: 14px;
                line-height: 1.5;
            }

            #featureNumber {
                background-color: #243B5F;
                color: #8EB8FF;
                border-radius: 9px;
                font-size: 12px;
                font-weight: bold;
            }

            #featureTitle {
                color: white;
                font-size: 13px;
                font-weight: bold;
            }

            #featureDescription {
                color: #AAB9CE;
                font-size: 11px;
            }

            #leftFooter {
                color: #8295B2;
                font-size: 11px;
            }

            #formCard {
                background-color: white;
                border: 1px solid #E8EDF4;
                border-radius: 16px;
            }

            #formHeading {
                color: #14213D;
                font-size: 29px;
                font-weight: bold;
            }

            #formSubtitle {
                color: #7B8799;
                font-size: 13px;
            }

            #fieldLabel {
                color: #29364B;
                font-size: 12px;
                font-weight: bold;
            }

            #inputField, #passwordField {
                background-color: #FFFFFF;
                color: #172033;
                border: 1px solid #DCE3ED;
                border-radius: 8px;
                padding-left: 13px;
                padding-right: 10px;
                font-size: 13px;
            }

            #inputField:focus, #passwordField:focus {
                border: 1px solid #3267C8;
                background-color: #FFFFFF;
            }

            #inputField::placeholder,
            #passwordField::placeholder {
                color: #A1ACBA;
            }

            #passwordToggle {
                background-color: #FFFFFF;
                color: #315FAE;
                border: 1px solid #DCE3ED;
                border-radius: 8px;
                padding: 0 12px;
                font-size: 10px;
                font-weight: bold;
            }

            #passwordToggle:hover {
                background-color: #EDF3FF;
            }

            #forgotPassword {
                color: #3267C8;
                font-size: 11px;
            }

            #loginButton {
                background-color: #2457B2;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
            }

            #loginButton:hover {
                background-color: #19458F;
            }

            #loginButton:pressed {
                background-color: #12366F;
            }

            #divider {
                background-color: #E9EDF3;
                max-height: 1px;
            }

            #accountNote {
                color: #8994A4;
                font-size: 11px;
            }

            #rightFooter {
                color: #9AA5B4;
                font-size: 9px;
                letter-spacing: 1px;
            }
        """)
