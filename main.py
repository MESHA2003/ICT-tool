import sys
import os
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTableWidget, QTableWidgetItem, QLabel, QLineEdit,
    QTabWidget, QMessageBox, QFileDialog, QComboBox, QDialog, QFormLayout,
    QDialogButtonBox, QHeaderView
)
from PyQt5.QtCore import Qt, QDateTime
from PyQt5.QtGui import QIcon

# DB & utils - ensure these modules exist and their functions match names used here
from db import (
    init_db, add_condition_column, get_all_tools, add_tool, delete_tool,
    get_tools_by_search, update_tool
)
from utils import export_tools_to_pdf, export_tools_to_excel

# Import DashboardTab (dashboard.py provided below)
from dashboard import DashboardTab

# ------------------- RESOURCE PATH ------------------- #
def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and PyInstaller """
    try:
        base_path = sys._MEIPASS  # PyInstaller temp folder
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


# ------------------- MAIN WINDOW ------------------- #
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Bumbuli ICT Admin Panel")
        self.setGeometry(200, 100, 1000, 600)

        # Set window icon (works in dev and when packaged)
        ico_path = resource_path("Bumbuli.ico")
        if os.path.exists(ico_path):
            self.setWindowIcon(QIcon(ico_path))

        # Initialize DB
        init_db()
        add_condition_column()

        # Tabs
        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)
        # Pass dashboard image path to the DashboardTab
        self.dashboard_tab = DashboardTab(resource_path("Bumbuli.png"))
        self.tools_tab = QWidget()
        self.logs_tab = QWidget()

        self.tabs.addTab(self.dashboard_tab, "Dashboard")
        self.tabs.addTab(self.tools_tab, "Tools")
        self.tabs.addTab(self.logs_tab, "Actions Log")

        # Undo/Redo stacks (store actions as tuples with clear schemas)
        # Schemas:
        # Add: ("delete", tool_row)  -- undo will delete that tool
        # Delete: ("add", tool_row)  -- undo will re-add that tool (tool_row includes id)
        # Edit: ("edit", tool_id, old_data, new_data)
        self.actions_log = []
        self.undo_stack = []
        self.redo_stack = []

        # Init UI
        self.init_tools_tab()
        self.init_logs_tab()
        self.apply_styles()
        self.tabs.currentChanged.connect(self.refresh_dashboard_on_tab_change)

    # ------------------ STYLES ------------------ #
    def apply_styles(self):
        self.setStyleSheet("""
            QMainWindow { background-color: #f5f7fa; font-family: "Segoe UI"; font-size: 14px; }
            QTabWidget::pane { border: 1px solid #c4c4c4; background: white; }
            QTabBar::tab { background: #e0e6f1; border: 1px solid #c4c4c4; padding: 8px 20px;
                           border-top-left-radius: 6px; border-top-right-radius: 6px; color: #444; }
            QTabBar::tab:selected, QTabBar::tab:hover { background: #4a90e2; color: white; font-weight: bold; }
            QPushButton { background-color: #4a90e2; color: white; border-radius: 5px; padding: 6px 12px; min-width: 80px; }
            QPushButton:hover { background-color: #357ABD; }
            QLineEdit { border: 1px solid #c4c4c4; border-radius: 5px; padding: 6px 10px; background-color: white; }
            QLineEdit:focus { border-color: #4a90e2; background-color: #f0f5ff; }
            QTableWidget { border: 1px solid #c4c4c4; background-color: white; }
            QTableWidget::item:selected { background-color: #4a90e2; color: white; }
            QLabel { font-weight: 600; }
        """)

    # ------------------ DASHBOARD ------------------ #
    def refresh_dashboard_on_tab_change(self, index):
        if self.tabs.widget(index) == self.dashboard_tab:
            try:
                self.dashboard_tab.refresh()
            except Exception:
                # Avoid crashing if dashboard refresh fails for some reason
                pass

    # ------------------ TOOLS TAB ------------------ #
    def init_tools_tab(self):
        layout = QVBoxLayout()
        search_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search by Name or Serial #")
        search_btn = QPushButton("🔍 Search")
        search_btn.clicked.connect(self.search_tools)
        clear_btn = QPushButton("❌ Clear")
        clear_btn.clicked.connect(self.load_tools)
        search_layout.addWidget(self.search_input)
        search_layout.addWidget(search_btn)
        search_layout.addWidget(clear_btn)
        layout.addLayout(search_layout)

        # Tools Table
        self.tools_table = QTableWidget()
        self.tools_table.setColumnCount(10)
        self.tools_table.setHorizontalHeaderLabels([
            "Item Name", "Item Model", "Item Type", "Item Code", "Assigned To",
            "Department", "Assigned Date", "Status", "Antivirus", "Condition"
        ])
        self.tools_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.tools_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.tools_table.setAlternatingRowColors(True)

        header = self.tools_table.horizontalHeader()
        font = header.font()
        font.setBold(True)
        header.setFont(font)
        self.tools_table.setStyleSheet("""
            QHeaderView::section { background-color: #f0f0f0; border-bottom: 2px solid #4a90e2; padding: 4px; }
            QTableWidget::item { border-bottom: 1px solid #dcdcdc; }
        """)
        self.tools_table.horizontalHeader().setStretchLastSection(True)
        self.tools_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(self.tools_table)

        # Action buttons
        btn_layout = QHBoxLayout()
        buttons = [
            ("🟢 Add", self.open_add_tool_form),
            ("✏️ Edit", self.open_edit_tool_form),
            ("❌ Delete", self.delete_selected_tool),
            ("🔄 Undo", self.undo_last_action),
            ("↩️ Redo", self.redo_last_action),
            ("📄 PDF", self.export_tools_to_pdf),
            ("📊 Excel", self.export_tools_to_excel)
        ]
        for text, func in buttons:
            btn = QPushButton(text)
            btn.clicked.connect(func)
            btn_layout.addWidget(btn)
        layout.addLayout(btn_layout)

        self.tools_tab.setLayout(layout)
        self.load_tools()

    def load_tools(self):
        try:
            tools = get_all_tools()
        except Exception as e:
            QMessageBox.warning(self, "DB Error", f"Could not load tools: {e}")
            tools = []
        self.tools_table.setRowCount(0)
        for row_data in tools:
            row = self.tools_table.rowCount()
            self.tools_table.insertRow(row)
            # row_data expected as tuple: (id, name, model, type, code, assigned_to, dept, assigned_date, status, antivirus, condition)
            for col, val in enumerate(row_data[1:11]):  # ensure we don't go past expected columns
                display_val = val
                # Normalize long maintenance text
                if col == 9 and str(val).lower() == "under maintenance":
                    display_val = "In Maint."
                self.tools_table.setItem(row, col, QTableWidgetItem(str(display_val)))

    def search_tools(self):
        query = self.search_input.text().strip()
        if not query:
            self.load_tools()
            return
        try:
            results = get_tools_by_search(query)
        except Exception as e:
            QMessageBox.warning(self, "Search Error", f"Search failed: {e}")
            return
        self.tools_table.setRowCount(0)
        for row_data in results:
            row = self.tools_table.rowCount()
            self.tools_table.insertRow(row)
            for col, val in enumerate(row_data[1:11]):
                display_val = val
                if col == 9 and str(val).lower() == "under maintenance":
                    display_val = "In Maint."
                self.tools_table.setItem(row, col, QTableWidgetItem(str(display_val)))

    # ------------------ ADD TOOL ------------------ #
    def open_add_tool_form(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Add New Tool")
        dialog.setFixedWidth(380)
        layout = QFormLayout(dialog)
        self.add_fields = {}
        labels = ["Name", "Model", "Type", "Item code", "Assigned To", "Department", "Assigned Date", "Status"]
        for label in labels:
            line_edit = QLineEdit()
            line_edit.setPlaceholderText(f"Enter {label}")
            self.add_fields[label.lower().replace(" ", "_")] = line_edit
            layout.addRow(label + ":", line_edit)

        self.antivirus_combo = QComboBox()
        self.antivirus_combo.addItems(["Ready", "Not Ready", "Pending", "Not Required"])
        layout.addRow("Antivirus:", self.antivirus_combo)

        self.condition_combo = QComboBox()
        self.condition_combo.addItems(["Good", "Needs Repair", "In Maint.", "Out of Service"])
        layout.addRow("Condition:", self.condition_combo)

        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.accepted.connect(lambda: self.save_tool_dialog(dialog))
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        dialog.exec_()

    def save_tool_dialog(self, dialog):
        data = [f.text().strip() for f in self.add_fields.values()]
        data.append(self.antivirus_combo.currentText())
        data.append(self.condition_combo.currentText())
        if any(not x for x in data):
            QMessageBox.warning(dialog, "Error", "All fields are required.")
            return
        try:
            add_tool(data)  # add_tool is expected to accept list of fields excluding id
            dialog.accept()
            self.load_tools()
            last_tool = get_all_tools()[-1]
            self.add_action_log(f"🟢 Added new tool: {last_tool[1]}")
            # Undo for add -> delete that last tool (store full row)
            self.undo_stack.append(("delete", last_tool))
            self.redo_stack.clear()
        except Exception as e:
            QMessageBox.warning(dialog, "Error", f"Failed to add tool: {e}")

    # ------------------ EDIT TOOL ------------------ #
    def open_edit_tool_form(self):
        row = self.tools_table.currentRow()
        if row == -1:
            QMessageBox.warning(self, "Error", "Select a tool to edit.")
            return

        # Determine tool id from DB list (indexing must align)
        try:
            tools = get_all_tools()
            tool_row = tools[row]
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Could not retrieve tool: {e}")
            return

        tool_id = tool_row[0]

        dialog = QDialog(self)
        dialog.setWindowTitle("Edit Tool")
        dialog.setFixedWidth(380)
        layout = QFormLayout(dialog)
        self.edit_fields = {}
        labels = ["Name", "Model", "Type", "Item code", "Assigned To", "Department", "Assigned Date", "Status"]
        old_data = []
        # Fill fields from table cells (they represent columns 0..7)
        for i, label in enumerate(labels):
            line_edit = QLineEdit()
            current_value = self.tools_table.item(row, i).text()
            old_data.append(current_value)
            line_edit.setText(current_value)
            self.edit_fields[label.lower().replace(" ", "_")] = line_edit
            layout.addRow(label + ":", line_edit)

        self.edit_antivirus_combo = QComboBox()
        self.edit_antivirus_combo.addItems(["Ready", "Not Ready", "Pending", "Not Required"])
        current_antivirus = self.tools_table.item(row, 8).text()
        idx = self.edit_antivirus_combo.findText(current_antivirus)
        if idx >= 0:
            self.edit_antivirus_combo.setCurrentIndex(idx)
        layout.addRow("Antivirus:", self.edit_antivirus_combo)

        self.edit_condition_combo = QComboBox()
        self.edit_condition_combo.addItems(["Good", "Needs Repair", "In Maint.", "Out of Service"])
        current_condition = self.tools_table.item(row, 9).text()
        idx = self.edit_condition_combo.findText(current_condition)
        if idx >= 0:
            self.edit_condition_combo.setCurrentIndex(idx)
        layout.addRow("Condition:", self.edit_condition_combo)

        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.accepted.connect(lambda: self.save_tool_changes_dialog(tool_id, old_data, dialog))
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        dialog.exec_()

    def save_tool_changes_dialog(self, tool_id, old_data, dialog):
        new_data = [f.text().strip() for f in self.edit_fields.values()]
        new_data.append(self.edit_antivirus_combo.currentText())
        new_data.append(self.edit_condition_combo.currentText())
        if any(not x for x in new_data):
            QMessageBox.warning(dialog, "Error", "All fields are required.")
            return
        try:
            update_tool(tool_id, new_data)
            dialog.accept()
            self.load_tools()
            self.add_action_log(f"✏️ Edited tool ID {tool_id}")
            # Store both old and new for undo/redo
            self.undo_stack.append(("edit", tool_id, old_data, new_data))
            self.redo_stack.clear()
        except Exception as e:
            QMessageBox.warning(dialog, "Error", f"Failed to update tool: {e}")

    # ------------------ DELETE TOOL ------------------ #
    def delete_selected_tool(self):
        row = self.tools_table.currentRow()
        if row == -1:
            QMessageBox.warning(self, "Error", "Select a row first.")
            return
        try:
            tools = get_all_tools()
            tool = tools[row]
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Could not find selected tool: {e}")
            return

        confirm = QMessageBox.question(self, "Confirm Delete", f"Delete tool {tool[1]}?", QMessageBox.Yes | QMessageBox.No)
        if confirm == QMessageBox.Yes:
            try:
                delete_tool(tool[0])
                self.load_tools()
                self.add_action_log(f"❌ Deleted tool: {tool[1]}")
                # Undo for delete -> re-add tool row (store entire tuple)
                self.undo_stack.append(("add", tool))
                self.redo_stack.clear()
            except Exception as e:
                QMessageBox.warning(self, "Error", f"Failed to delete: {e}")

    # ------------------ UNDO/REDO ------------------ #
    def undo_last_action(self):
        if not self.undo_stack:
            QMessageBox.information(self, "Undo", "Nothing to undo.")
            return
        action = self.undo_stack.pop()
        try:
            self.apply_undo(action)
            self.redo_stack.append(action)
        except Exception as e:
            QMessageBox.warning(self, "Undo Error", f"Undo failed: {e}")

    def redo_last_action(self):
        if not self.redo_stack:
            QMessageBox.information(self, "Redo", "Nothing to redo.")
            return
        action = self.redo_stack.pop()
        try:
            self.apply_redo(action)
            self.undo_stack.append(action)
        except Exception as e:
            QMessageBox.warning(self, "Redo Error", f"Redo failed: {e}")

    def apply_undo(self, action):
        act_type = action[0]
        if act_type == "delete":
            # undo an add -> delete tool by id
            tool_row = action[1]
            delete_tool(tool_row[0])
            self.add_action_log(f"🔄 Undo Add: deleted {tool_row[1]}")
        elif act_type == "add":
            # undo a delete -> re-add the tool (exclude id)
            tool_row = action[1]
            add_tool(list(tool_row[1:]))  # add_tool expects fields excluding id
            self.add_action_log(f"🔄 Undo Delete: restored {tool_row[1]}")
        elif act_type == "edit":
            # action = ("edit", tool_id, old_data, new_data)
            tool_id = action[1]
            old_data = action[2]
            update_tool(tool_id, old_data)
            self.add_action_log(f"🔄 Undo Edit: restored tool ID {tool_id}")
        else:
            raise ValueError("Unknown undo action type")
        self.load_tools()

    def apply_redo(self, action):
        act_type = action[0]
        if act_type == "delete":
            # redo the add's undo: i.e., re-add (we previously deleted), so we need to re-add?
            # For simplicity, when action is ("delete", tool_row) redo will re-add the tool row.
            tool_row = action[1]
            add_tool(list(tool_row[1:]))
            self.add_action_log(f"↩️ Redo Add: restored {tool_row[1]}")
        elif act_type == "add":
            # redo the delete -> delete the tool again (tool_row[0] might not be same id after re-add,
            # so try to find by unique code or name; we'll search for first matching name+code)
            tool_row = action[1]
            # naive attempt: find tool matching name and item code (indices depend on db schema)
            tools = get_all_tools()
            target = None
            for t in tools:
                try:
                    if str(t[1]) == str(tool_row[1]) and str(t[4]) == str(tool_row[4]):
                        target = t
                        break
                except Exception:
                    continue
            if target:
                delete_tool(target[0])
                self.add_action_log(f"↩️ Redo Delete: removed {target[1]}")
            else:
                # fallback: no matching found
                raise RuntimeError("Could not find tool to redo delete")
        elif act_type == "edit":
            # action = ("edit", tool_id, old_data, new_data)
            tool_id = action[1]
            new_data = action[3]
            update_tool(tool_id, new_data)
            self.add_action_log(f"↩️ Redo Edit: tool ID {tool_id}")
        else:
            raise ValueError("Unknown redo action type")
        self.load_tools()

    # ------------------ EXPORT ------------------ #
    def export_tools_to_pdf(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save PDF", "", "PDF Files (*.pdf)")
        if not path:
            return
        try:
            tools = get_all_tools()
            export_tools_to_pdf(tools, path)
            self.add_action_log("📄 Exported PDF")
        except Exception as e:
            QMessageBox.warning(self, "Export Error", f"Failed to export PDF: {e}")

    def export_tools_to_excel(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save Excel", "", "Excel Files (*.xlsx)")
        if not path:
            return
        try:
            tools = get_all_tools()
            export_tools_to_excel(tools, path)
            self.add_action_log("📊 Exported Excel")
        except Exception as e:
            QMessageBox.warning(self, "Export Error", f"Failed to export Excel: {e}")

    # ------------------ LOGS TAB ------------------ #
    def init_logs_tab(self):
        layout = QVBoxLayout()
        self.logs_table = QTableWidget()
        self.logs_table.setColumnCount(2)
        self.logs_table.setHorizontalHeaderLabels(["Action", "Timestamp"])
        self.logs_table.setEditTriggers(QTableWidget.NoEditTriggers)
        header = self.logs_table.horizontalHeader()
        font = header.font()
        font.setBold(True)
        header.setFont(font)
        self.logs_table.setStyleSheet("""
            QHeaderView::section { background-color: #f0f0f0; border-bottom: 2px solid #4a90e2; padding: 4px; }
            QTableWidget::item { border-bottom: 1px solid dcdcdc; }
        """)
        self.logs_table.horizontalHeader().setStretchLastSection(True)
        self.logs_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(self.logs_table)
        self.logs_tab.setLayout(layout)

    def add_action_log(self, action_text):
        timestamp = QDateTime.currentDateTime().toString("yyyy-MM-dd hh:mm:ss")
        self.actions_log.append((action_text, timestamp))
        row = self.logs_table.rowCount()
        self.logs_table.insertRow(row)
        self.logs_table.setItem(row, 0, QTableWidgetItem(action_text))
        self.logs_table.setItem(row, 1, QTableWidgetItem(timestamp))


# ------------------- APP LAUNCH ------------------- #
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.showMaximized()
    sys.exit(app.exec_())
