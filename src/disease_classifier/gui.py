from utils import dataframe
from predict import predict_disease

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QGroupBox,
    QListWidget,
    QTextEdit,
    QPushButton
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QKeyEvent

all_symptoms = dataframe().columns[1:]


class DiseaseClassifier(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle('Disease Classifier')
        self.setMinimumSize(800, 600)
        self.setWindowState(self.windowState() | Qt.WindowState.WindowMaximized)
        self.setStyleSheet("""
            QWidget {
                background-color: #f5f4f0;
                color: #34413f;
                font-family: "Segoe UI";
                font-size: 15px;
            }
            QLabel#title {
                color: #354b48;
                font-size: 30px;
                font-weight: 700;
            }
            QLabel#description {
                color: #667571;
                font-size: 16px;
            }
            QGroupBox {
                background-color: #ffffff;
                border: 1px solid #dce5df;
                border-radius: 14px;
                margin-top: 14px;
                padding: 20px;
                font-size: 17px;
                font-weight: 600;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 18px;
                padding: 0 6px;
                color: #526762;
            }
            QTextEdit, QListWidget {
                background-color: #fbfcfa;
                border: 1px solid #d7e1dc;
                border-radius: 9px;
                padding: 10px;
                selection-background-color: #c9ded4;
            }
            QTextEdit:focus, QListWidget:focus {
                border: 1px solid #9dbdaf;
            }
            QPushButton {
                background-color: #a9c8b7;
                color: #263d35;
                border: none;
                border-radius: 9px;
                padding: 13px 24px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #97bba8;
            }
            QPushButton:pressed {
                background-color: #85aa96;
            }
            QLabel#result {
                background-color: #e8eee9;
                color: #52645c;
                border-radius: 9px;
                padding: 12px;
                font-weight: 600;
            }
        """)

        layout = QVBoxLayout()
        layout.setContentsMargins(40, 30, 40, 30)
        layout.setSpacing(18)

        self.title = QLabel('Disease Classifier')
        self.title.setObjectName('title')
        layout.addWidget(self.title)

        self.description = QLabel(
            'Enter your symptoms below to get a prediction.'
        )
        self.description.setObjectName('description')
        layout.addWidget(self.description)

        self.symptoms = []

        content_layout = QHBoxLayout()
        content_layout.setSpacing(20)

        input_group = QGroupBox('Add a symptom')
        input_group.setFixedHeight(300)
        input_layout = QVBoxLayout(input_group)
        self.text_input = MyTextEdit()
        self.text_input.setPlaceholderText('Please enter a symptom, then press Enter')
        self.text_input.textChanged.connect(self.input_changed)
        self.text_input.returnPressed.connect(self.add_symptom)
        input_layout.addWidget(self.text_input)
        content_layout.addWidget(input_group, 1)

        symptoms_group = QGroupBox('Symptoms added')
        symptoms_group.setFixedHeight(300)
        symptoms_layout = QVBoxLayout(symptoms_group)
        self.added = QListWidget()
        self.added.setAccessibleName('Currently added symptoms')
        symptoms_layout.addWidget(self.added)
        content_layout.addWidget(symptoms_group, 1)
        layout.addLayout(content_layout, 1)

        self.predict_button = QPushButton('Predict')
        self.predict_button.clicked.connect(self.add_prediction)
        layout.addWidget(self.predict_button)

        self.result = QLabel('Please enter your symptoms')
        self.result.setObjectName('result')
        self.result.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.result)

        reasoning_group = QGroupBox('About the predicted disease')
        reasoning_layout = QVBoxLayout(reasoning_group)
        self.reasoning = QTextEdit()
        self.reasoning.setReadOnly(True)
        self.reasoning.setPlaceholderText(
            'A summary based on the dataset will appear here after prediction.'
        )
        self.reasoning.setFixedHeight(72)
        reasoning_layout.addWidget(self.reasoning)
        reasoning_group.setFixedHeight(130)
        layout.addWidget(reasoning_group)

        self.setLayout(layout)

    def add_symptom(self) -> None:
        message = self.text_input.toPlainText()
        if message in all_symptoms and message not in self.symptoms:
            self.symptoms.append(message)
            self.added.addItem(message)
            self.result.setText(f'Successfully added {message}')
            self.result.setStyleSheet('background-color: #e2f0e7; color: #456b55;')
            self.text_input.setText('')

    def input_changed(self) -> None:
        message = self.text_input.toPlainText()
        if not message:
            return
        if message not in all_symptoms:
            self.result.setText(f'{message} is not recognised as a symptom')
            self.result.setStyleSheet('background-color: #f6e5e3; color: #875b57;')
        elif message in self.symptoms:
            self.result.setText(f'{message} has already been added')
            self.result.setStyleSheet('background-color: #f6e5e3; color: #875b57;')
        else:
            self.result.setText(f'Press enter to add {message} as a symptom')
            self.result.setStyleSheet('background-color: #e8eee9; color: #52645c;')

    def add_prediction(self) -> None:
        if not self.symptoms:
            self.result.setText('Please enter your symptoms')
            self.result.setStyleSheet('background-color: #f5eddb; color: #786b4f;')
        else:
            prediction = predict_disease(self.symptoms)

            self.result.setText(f'Prediction: {prediction}')
            self.result.setStyleSheet('background-color: #e2eaf2; color: #50677d;')
            disease_rows = dataframe()
            disease_rows = disease_rows.loc[disease_rows['diseases'] == prediction]
            symptom_frequencies = (
                disease_rows.drop(columns='diseases')
                .mean()
                .sort_values(ascending=False)
            )
            common_symptoms = symptom_frequencies[symptom_frequencies > 0].head(3).index.tolist()
            if common_symptoms:
                common = ', '.join(common_symptoms)
                matching_symptoms = [
                    symptom for symptom in self.symptoms if symptom in common_symptoms
                ]
                if matching_symptoms:
                    matching = ', '.join(matching_symptoms)
                    summary = (
                        f'In this dataset, {prediction} is most often associated with '
                        f'{common}; your entered symptoms matching this profile include {matching}.'
                    )
                else:
                    summary = (
                        f'In this dataset, {prediction} is most often associated with '
                        f'{common}; none of your entered symptoms are among these most common ones.'
                    )
            else:
                summary = f'No symptom summary is available in the dataset for {prediction}.'
            self.reasoning.setPlainText(
                f"{summary} These are dataset patterns, not a medical diagnosis."
            )
            self.symptoms = []
            self.added.clear()


class MyTextEdit(QTextEdit):
    returnPressed = Signal()

    def keyPressEvent(self, event: QKeyEvent) -> None:
        if event.key() == Qt.Key.Key_Return:
            self.returnPressed.emit()
            return

        super().keyPressEvent(event)
