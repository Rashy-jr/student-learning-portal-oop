from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QStackedWidget,
    QFrame
)
from PyQt6.QtCore import Qt


class DashboardBase(QWidget):

    def __init__(self, user, role, menu_items):
        super().__init__()

        self.user = user
        self.role = role
        self.menu_items = menu_items

        self.setWindowTitle(f"Student Learning Portal - {role}")
        self.resize(1250, 800)
        self.setMinimumSize(1000, 650)

        self.sidebar_buttons = []

        self.build_interface()

    def build_interface(self):

        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # SIDEBAR
        sidebar = QFrame()
        sidebar.setFixedWidth(245)
        sidebar.setStyleSheet("""
            QFrame {
                background-color: #172B4D;
                border: none;
            }
        """)

        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(18, 25, 18, 20)
        sidebar_layout.setSpacing(12)

        brand = QLabel("SLP")
        brand.setStyleSheet("""
            color: white;
            font-size: 27px;
            font-weight: bold;
            padding: 5px;
        """)

        brand_description = QLabel("STUDENT LEARNING PORTAL")
        brand_description.setStyleSheet("""
            color: #AAB8CC;
            font-size: 9px;
            font-weight: bold;
            padding-left: 5px;
        """)

        sidebar_layout.addWidget(brand)
        sidebar_layout.addWidget(brand_description)
        sidebar_layout.addSpacing(30)

        role_label = QLabel(f"{self.role.upper()} MENU")
        role_label.setStyleSheet("""
            color: #AAB8CC;
            font-size: 10px;
            font-weight: bold;
            padding: 5px;
        """)

        sidebar_layout.addWidget(role_label)

        for index, item in enumerate(self.menu_items):

            button = QPushButton(item)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setMinimumHeight(43)

            button.setStyleSheet("""
                QPushButton {
                    background-color: transparent;
                    color: #DCE5F1;
                    border: none;
                    border-radius: 6px;
                    text-align: left;
                    padding-left: 14px;
                    font-size: 12px;
                }

                QPushButton:hover {
                    background-color: #29466F;
                    color: white;
                }

                QPushButton:checked {
                    background-color: #2457B2;
                    color: white;
                    font-weight: bold;
                }
            """)

            button.setCheckable(True)

            button.clicked.connect(
                lambda checked=False, i=index: self.change_page(i)
            )

            self.sidebar_buttons.append(button)
            sidebar_layout.addWidget(button)

        sidebar_layout.addStretch()

        user_name = (
            f'{self.user.get("first_name", "")} '
            f'{self.user.get("last_name", "")}'
        ).strip()

        user_label = QLabel(user_name or "User")
        user_label.setStyleSheet("""
            color: white;
            font-size: 12px;
            font-weight: bold;
            padding: 5px;
        """)

        role_display = QLabel(self.role)
        role_display.setStyleSheet("""
            color: #AAB8CC;
            font-size: 10px;
            padding-left: 5px;
        """)

        sidebar_layout.addWidget(user_label)
        sidebar_layout.addWidget(role_display)

        logout_button = QPushButton("Log Out")
        logout_button.setCursor(Qt.CursorShape.PointingHandCursor)
        logout_button.setMinimumHeight(40)

        logout_button.setStyleSheet("""
            QPushButton {
                background-color: #A83232;
                color: white;
                border: none;
                border-radius: 6px;
                font-weight: bold;
                font-size: 12px;
            }

            QPushButton:hover {
                background-color: #842626;
            }
        """)

        logout_button.clicked.connect(self.logout)
        sidebar_layout.addWidget(logout_button)

        # MAIN CONTENT AREA
        content_area = QWidget()

        content_layout = QVBoxLayout(content_area)
        content_layout.setContentsMargins(25, 22, 25, 22)
        content_layout.setSpacing(15)

        self.page_stack = QStackedWidget()

        content_layout.addWidget(self.page_stack)

        main_layout.addWidget(sidebar)
        main_layout.addWidget(content_area, 1)

    def add_page(self, title, widget):
        self.page_stack.addWidget(widget)

    def change_page(self, index):

        if 0 <= index < self.page_stack.count():

            self.page_stack.setCurrentIndex(index)

            for button_index, button in enumerate(self.sidebar_buttons):
                button.setChecked(button_index == index)

    def logout(self):
        self.close()