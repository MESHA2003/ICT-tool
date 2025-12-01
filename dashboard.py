from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QSizePolicy, QFrame,
    QGraphicsDropShadowEffect
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap, QColor
from db import get_all_tools  # Ensure this returns rows like (id, name, model, ..., status, antivirus, condition)
import sys
import os

# ------------------- RESOURCE PATH ------------------- #
def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and PyInstaller """
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


# ------------------- INFO CARD ------------------- #
class InfoCard(QFrame):
    def __init__(self, title, value, bg_gradient):
        super().__init__()
        self.setObjectName("infoCard")
        self.setStyleSheet(f"""
            QFrame#infoCard {{
                background: {bg_gradient};
                border-radius: 15px;
                padding: 25px;
                color: white;
                min-width: 180px;
                max-width: 220px;
                min-height: 110px;
            }}
        """)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(10)
        shadow.setXOffset(0)
        shadow.setYOffset(4)
        shadow.setColor(QColor(0, 0, 0, 80))
        self.setGraphicsEffect(shadow)

        layout = QVBoxLayout()
        self.title_label = QLabel(title)
        self.title_label.setStyleSheet("font-size: 18px; font-weight: 700;")
        self.title_label.setAlignment(Qt.AlignCenter)

        self.value_label = QLabel(str(value))
        self.value_label.setStyleSheet("font-size: 40px; font-weight: bold; letter-spacing: 1px;")
        self.value_label.setAlignment(Qt.AlignCenter)

        layout.addWidget(self.title_label)
        layout.addWidget(self.value_label)
        self.setLayout(layout)

    def update_value(self, value):
        self.value_label.setText(str(value))


# ------------------- DASHBOARD TAB ------------------- #
class DashboardTab(QWidget):
    def __init__(self, image_path=None):
        """
        image_path: optional full path to an image (Bumbuli.png). Pass resource_path("Bumbuli.png") from main.
        """
        super().__init__()

        self.main_layout = QVBoxLayout()
        self.main_layout.setContentsMargins(10, 10, 10, 10)
        self.setLayout(self.main_layout)

        # Load logo using image_path or fallback to resource_path
        logo_label = QLabel()
        chosen_path = image_path if image_path else resource_path("Bumbuli.png")
        pixmap = QPixmap(chosen_path)
        if pixmap.isNull():
            logo_label.setText("[Logo not found]")
        else:
            logo_label.setPixmap(pixmap.scaled(120, 120, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        logo_label.setAlignment(Qt.AlignCenter)
        self.main_layout.addWidget(logo_label)

        # Header
        header = QLabel("Bumbuli ICT Tools Inventory System")
        header.setAlignment(Qt.AlignCenter)
        header.setStyleSheet("font-size: 28px; font-weight: 900; margin: 10px 0; color: #2c3e50;")
        self.main_layout.addWidget(header)

        description = QLabel(
            "This system helps track and manage ICT equipment within the Bumbuli District Council, "
            "including their status and condition."
        )
        description.setWordWrap(True)
        description.setAlignment(Qt.AlignCenter)
        description.setStyleSheet("font-size: 16px; color: #555; margin-bottom: 20px;")
        self.main_layout.addWidget(description)

        # Cards layout
        self.cards_layout = QHBoxLayout()
        self.cards_layout.setSpacing(20)
        self.main_layout.addLayout(self.cards_layout)

        self.total_tools_card = InfoCard(
            "Total Tools", 0,
            "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #2980b9, stop:1 #6dd5fa)"
        )
        self.active_tools_card = InfoCard(
            "Active Tools", 0,
            "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #27ae60, stop:1 #a8e063)"
        )
        self.inactive_tools_card = InfoCard(
            "Inactive Tools", 0,
            "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #8e44ad, stop:1 #c39bd3)"
        )
        self.virus_tools_card = InfoCard(
            "Antivirus Ready", 0,
            "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #d35400, stop:1 #f39c12)"
        )
        self.condition_needs_repair_card = InfoCard(
            "Needs Repair", 0,
            "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #c0392b, stop:1 #e74c3c)"
        )

        self.cards_layout.addWidget(self.total_tools_card)
        self.cards_layout.addWidget(self.active_tools_card)
        self.cards_layout.addWidget(self.inactive_tools_card)
        self.cards_layout.addWidget(self.virus_tools_card)
        self.cards_layout.addWidget(self.condition_needs_repair_card)

        # Footer
        footer = QLabel("© 2025 Bumbuli District Council - ICT Department")
        footer.setAlignment(Qt.AlignCenter)
        footer.setStyleSheet("""
            font-size: 14px;
            color: #fff;
            background-color: #2c3e50;
            padding: 15px 0px;
            border-top-left-radius: 10px;
            border-top-right-radius: 10px;
        """)
        self.main_layout.addWidget(footer)

        # Initial populate
        self.refresh()

    # ------------------- REFRESH CARD VALUES ------------------- #
    def refresh(self):
        try:
            tools = get_all_tools()
        except Exception:
            tools = []

        total_tools = len(tools)
        # Defensive indexing: ensure there are enough columns before checking indices used below
        def safe_val(t, idx):
            try:
                return str(t[idx]).lower()
            except Exception:
                return ""

        active_tools = sum(1 for t in tools if safe_val(t, 8) == "active")
        inactive_tools = sum(1 for t in tools if safe_val(t, 8) == "inactive")
        antivirus_ready = sum(1 for t in tools if safe_val(t, 9) in ["ready", "installed"])
        needs_repair = sum(1 for t in tools if safe_val(t, 10) == "needs repair")

        self.total_tools_card.update_value(total_tools)
        self.active_tools_card.update_value(active_tools)
        self.inactive_tools_card.update_value(inactive_tools)
        self.virus_tools_card.update_value(antivirus_ready)
        self.condition_needs_repair_card.update_value(needs_repair)
