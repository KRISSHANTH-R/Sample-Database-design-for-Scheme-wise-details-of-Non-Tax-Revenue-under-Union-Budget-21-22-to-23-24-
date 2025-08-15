import sys
import sqlite3
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QFormLayout, QLineEdit,
    QPushButton, QTableWidget, QTableWidgetItem, QMessageBox, QTextEdit, QLabel
)


class DatabaseApp(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.create_db()

    def init_ui(self):
        self.setWindowTitle("SQLite3 Database GUI")
        self.setGeometry(100, 100, 700, 600)

        self.layout = QVBoxLayout()
        self.form_layout = QFormLayout()

        # Input Fields
        self.table_input = QLineEdit()
        self.value_input = QLineEdit()
        self.sql_input = QTextEdit()

        self.update_column = QLineEdit()
        self.update_value = QLineEdit()
        self.update_condition = QLineEdit()

        self.form_layout.addRow("Table Name:", self.table_input)
        self.form_layout.addRow("Values (Comma-Separated):", self.value_input)
        self.form_layout.addRow("SQL Query:", self.sql_input)

        self.form_layout.addRow(QLabel("--- Update Record ---"))
        self.form_layout.addRow("Column to Update:", self.update_column)
        self.form_layout.addRow("New Value:", self.update_value)
        self.form_layout.addRow("Condition (e.g., id=1):", self.update_condition)

        # Buttons
        self.insert_button = QPushButton("Insert Record")
        self.insert_button.clicked.connect(self.insert_record)

        self.print_button = QPushButton("Print Records")
        self.print_button.clicked.connect(self.print_records)

        self.update_button = QPushButton("Update Record")
        self.update_button.clicked.connect(self.update_record)

        self.execute_button = QPushButton("Execute SQL")
        self.execute_button.clicked.connect(self.execute_sql)

        self.table = QTableWidget()

        self.layout.addLayout(self.form_layout)
        self.layout.addWidget(self.insert_button)
        self.layout.addWidget(self.print_button)
        self.layout.addWidget(self.update_button)
        self.layout.addWidget(self.execute_button)
        self.layout.addWidget(self.table)

        self.setLayout(self.layout)

    def create_db(self):
        self.conn = sqlite3.connect("DBSPcasestudy.db")
        self.cursor = self.conn.cursor()

        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS SocialServices (
            ServiceID INTEGER PRIMARY KEY,
            ServiceName TEXT
        );''')

        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS Schemes (
            SchemeID INTEGER PRIMARY KEY,
            SchemeName TEXT,
            ServiceID INTEGER,
            FOREIGN KEY (ServiceID) REFERENCES SocialServices(ServiceID)
        );''')

        self.conn.commit()

    def insert_record(self):
        table_name = self.table_input.text().strip()
        values = self.value_input.text().strip().split(",")

        try:
            placeholders = ', '.join(['?'] * len(values))
            query = f"INSERT INTO {table_name} VALUES ({placeholders})"
            self.cursor.execute(query, values)
            self.conn.commit()
            QMessageBox.information(self, "Success", "Record inserted successfully!")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def print_records(self):
        table_name = self.table_input.text().strip()
        try:
            self.cursor.execute(f"SELECT * FROM {table_name}")
            rows = self.cursor.fetchall()

            self.table.setRowCount(len(rows))
            self.table.setColumnCount(len(rows[0]))
            self.table.setHorizontalHeaderLabels([desc[0] for desc in self.cursor.description])

            for row_num, row_data in enumerate(rows):
                for col_num, data in enumerate(row_data):
                    self.table.setItem(row_num, col_num, QTableWidgetItem(str(data)))
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def update_record(self):
        table_name = self.table_input.text().strip()
        column = self.update_column.text().strip()
        new_value = self.update_value.text().strip()
        condition = self.update_condition.text().strip()

        if not (table_name and column and new_value and condition):
            QMessageBox.critical(self, "Error", "Please fill in all update fields.")
            return

        try:
            query = f"UPDATE {table_name} SET {column} = ? WHERE {condition}"
            self.cursor.execute(query, (new_value,))
            self.conn.commit()
            QMessageBox.information(self, "Success", "Record updated successfully!")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def execute_sql(self):
        sql_query = self.sql_input.toPlainText().strip()
        try:
            self.cursor.execute(sql_query)
            if sql_query.strip().lower().startswith("select"):
                rows = self.cursor.fetchall()
                self.table.setRowCount(len(rows))
                self.table.setColumnCount(len(rows[0]))
                self.table.setHorizontalHeaderLabels([desc[0] for desc in self.cursor.description])

                for row_num, row_data in enumerate(rows):
                    for col_num, data in enumerate(row_data):
                        self.table.setItem(row_num, col_num, QTableWidgetItem(str(data)))
            else:
                self.conn.commit()
                QMessageBox.information(self, "Success", "SQL executed successfully!")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = DatabaseApp()
    window.show()
    sys.exit(app.exec_())
