import sys
import json
from PySide6 import QtCore, QtWidgets
from main import detect_spam

class Widget(QtWidgets.QWidget):
    def __init__(self):
        """Initialize the UI components and set up the layout and connections"""
        super().__init__()

        self.setWindowTitle("NB Spam Detector")

        #create a space for email file upload and center it horizontally
        self.upload_button = QtWidgets.QPushButton("Upload Email File", self)
        self.upload_button.setGeometry(50, 10, 150, 30)

        # connect the upload button to a function that will open a file dialog and allow the user to select an email file, and then read the contents of the file and show it in the text area
        self.upload_button.clicked.connect(self.upload_email_file)
        
        # create a large text area space for email text input and center it horizontally
        self.text = QtWidgets.QTextEdit(self)
        self.text.setPlaceholderText("Enter email text here...")
        self.text.setGeometry(50, 50, 500, 400)

        # create a button to trigger the detection
        self.button = QtWidgets.QPushButton("Detect Spam", self)
        self.button.setGeometry(50, 460, 100, 30)

        # create a label with the result under the text area and center it horizontally
        self.result = QtWidgets.QLabel("Result will be shown here", self)
        self.result.setGeometry(50, 490, 500, 30)

        # create a label with a checkbox to ask the user if the prediction is correct or not, and center it horizontally
        self.feedback_label = QtWidgets.QLabel("Is the prediction correct?", self)
        self.feedback_label.setGeometry(370, 450, 200, 30)
        self.feedback_checkbox = QtWidgets.QCheckBox("Yes", self)
        self.feedback_checkbox.setGeometry(520, 450, 100, 30)

        # add a Submit Feedback button next to the checkbox, and connect it to a function that will save the feedback to a local file called feedback.json for future analysis and model improvement
        self.submit_feedback_button = QtWidgets.QPushButton("Submit Feedback", self)
        self.submit_feedback_button.setGeometry(370, 480, 150, 30)
        self.submit_feedback_button.clicked.connect(self.save_feedback)

        # connect the button click to the main.py function that will do the detection and show the result in the label
        self.button.clicked.connect(self.get_spam_prediction)


    @QtCore.Slot()
    def get_spam_prediction(self):
        """Get the email text from the text area, call the detect_spam function from main.py, 
        and show the result in the label with appropriate styling based on whether it's ham or spam"""
        self.result.setText("Detecting...")
        email_text = self.text.toPlainText()
        result = detect_spam(email_text)

        if "HAM" in result:
            self.result.setStyleSheet("color: green; font-size: 20px;")
            # replace HAM with NOT SPAM in the result string
            result = result.replace("HAM", "NOT SPAM")
        elif "SPAM" in result:
            self.result.setStyleSheet("color: red; font-size: 20px;")

        self.result.setText(result)

    @QtCore.Slot()
    def upload_email_file(self):
        """Open a file dialog to allow the user to select an email file, and then read the contents of the file and show it in the text area"""
        file_dialog = QtWidgets.QFileDialog(self)

        # open the file dialog to the Downloads folder by default
        file_dialog.setDirectory(QtCore.QDir.homePath() + "/Downloads")
        file_path, _ = file_dialog.getOpenFileName(self, "Open Email File", "", "Email Files (*.eml);;All Files (*)")
        if file_path:
            with open(file_path, 'r') as file:
                email_text = file.read()
                
                # parse the email text to extract the body of the email, and ignore the headers, content type, content disposition, etc.
                email_body = email_text.split('\n\n', 1)[1] if '\n\n' in email_text else email_text
                self.text.setPlainText(email_body)

    @QtCore.Slot()
    def save_feedback(self):
        """Save the feedback to a local JSON file for future analysis and model improvement"""
        email_text = self.text.toPlainText()
        prediction_result = self.result.text()
        isPredictionCorrect = self.feedback_checkbox.isChecked()

        # Load existing feedback data
        try:
            with open("feedback.json", "r") as f:
                data = json.load(f)
        except FileNotFoundError:
            data = []

        # Append new feedback entry
        data.append({
            "email_text": email_text,
            "prediction_result": prediction_result,
            "isPredictionCorrect": isPredictionCorrect
        })

        # Save back to JSON file
        with open("feedback.json", "w") as f:
            json.dump(data, f, indent=4)

        self.reset_values()

    @QtCore.Slot()
    def reset_values(self):
        """Reset the checkbox, result label, and text area"""
        self.feedback_checkbox.setChecked(False)
        self.result.setText("Result will be shown here")
        self.result.setStyleSheet("color: white; font-size: 12px;")
        self.text.setPlainText("")

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    widget = Widget()
    widget.resize(600, 600)
    widget.show()
    sys.exit(app.exec())