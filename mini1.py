import sys
import datetime
from PyQt5.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, 
                             QWidget, QLabel, QTimeEdit, QPushButton, QListWidget,
                             QListWidgetItem, QCheckBox, QMessageBox, QFrame, QSpinBox)
from PyQt5.QtCore import QTimer, Qt, QTime
from PyQt5.QtGui import QFont, QIcon, QPalette, QColor
import pygame

# Initialize pygame mixer for sound
pygame.mixer.init()

class AlarmClock(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Smart Alarm Clock")
        self.setGeometry(100, 100, 500, 600)
        
        # Set application style
        self.setStyleSheet("""
            QMainWindow {
                background-color: #2c3e50;
            }
            QLabel {
                color: #ecf0f1;
                padding: 5px;
            }
            QTimeEdit {
                background-color: #34495e;
                color: #ecf0f1;
                border: 2px solid #7f8c8d;
                border-radius: 5px;
                padding: 5px;
                font-size: 14px;
            }
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 8px 15px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:pressed {
                background-color: #1c6ea4;
            }
            QPushButton#deleteButton {
                background-color: #e74c3c;
            }
            QPushButton#deleteButton:hover {
                background-color: #c0392b;
            }
            QListWidget {
                background-color: #34495e;
                color: #ecf0f1;
                border: 2px solid #7f8c8d;
                border-radius: 5px;
                padding: 5px;
            }
            QCheckBox {
                color: #ecf0f1;
                padding: 5px;
            }
            QCheckBox::indicator {
                width: 15px;
                height: 15px;
            }
            QCheckBox::indicator:unchecked {
                border: 1px solid #bdc3c7;
                background: #34495e;
            }
            QCheckBox::indicator:checked {
                background: #3498db;
                border: 1px solid #2980b9;
            }
            QSpinBox {
                background-color: #34495e;
                color: #ecf0f1;
                border: 2px solid #7f8c8d;
                border-radius: 5px;
                padding: 5px;
            }
        """)
        
        self.alarms = []
        self.snooze_time = 5  # Default snooze time in minutes
        
        self.init_ui()
        
        # Set up timer to update clock every second
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_time)
        self.timer.start(1000)
        
        # Alarm sound (using a simple beep sound)
        self.alarm_song ="E:/Songs/Bidu_Bidu_-_Pallakki___Rajesh_Krishnan,_Chaitra_HG___Gurukiran__Prem_Kumar,_Ramanithu__Jhankar_Music(256k).mp3"
        
        pygame.mixer.music.load(self.alarm_song)
        
    def generate_music_sound(self):
        # Generate a simple music sound
        import numpy as np
        sample_rate = 44100
        duration = 1.0  # seconds
        frequency = 880  # Hz
        
        # Generate samples
        samples = (np.sin(2 * np.pi * np.arange(sample_rate * duration) * frequency / sample_rate)).astype(np.float32)
        
        # Convert to bytes
        return (samples * 32767).astype(np.int16).tobytes()
        
    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Current time display
        self.time_label = QLabel()
        self.time_label.setAlignment(Qt.AlignCenter)
        self.time_label.setFont(QFont("Arial", 48, QFont.Bold))
        layout.addWidget(self.time_label)
        
        # Date display
        self.date_label = QLabel()
        self.date_label.setAlignment(Qt.AlignCenter)
        self.date_label.setFont(QFont("Arial", 18))
        layout.addWidget(self.date_label)
        
        # Separator
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setFrameShadow(QFrame.Sunken)
        separator.setStyleSheet("background-color: #7f8c8d;")
        layout.addWidget(separator)
        
        # Alarm time selection
        alarm_layout = QHBoxLayout()
        alarm_layout.addWidget(QLabel("Set Alarm:"))
        
        self.alarm_time = QTimeEdit()
        self.alarm_time.setTime(QTime.currentTime().addSecs(300))  # Default to current time + 5 min
        self.alarm_time.setDisplayFormat("hh:mm AP")
        alarm_layout.addWidget(self.alarm_time)
        
        # Snooze time selection
        alarm_layout.addWidget(QLabel("Snooze (min):"))
        self.snooze_spin = QSpinBox()
        self.snooze_spin.setRange(1, 30)
        self.snooze_spin.setValue(5)
        self.snooze_spin.valueChanged.connect(self.update_snooze_time)
        alarm_layout.addWidget(self.snooze_spin)
        
        layout.addLayout(alarm_layout)
        
        # Buttons layout
        button_layout = QHBoxLayout()
        
        self.set_alarm_button = QPushButton("Set Alarm")
        self.set_alarm_button.clicked.connect(self.add_alarm)
        button_layout.addWidget(self.set_alarm_button)
        
        self.snooze_button = QPushButton("Snooze")
        self.snooze_button.clicked.connect(self.snooze_alarm)
        self.snooze_button.setEnabled(False)
        button_layout.addWidget(self.snooze_button)
        
        self.stop_button = QPushButton("Stop Alarm")
        self.stop_button.clicked.connect(self.stop_alarm)
        self.stop_button.setEnabled(False)
        button_layout.addWidget(self.stop_button)
        
        layout.addLayout(button_layout)
        
        # Alarms list
        layout.addWidget(QLabel("Active Alarms:"))
        self.alarms_list = QListWidget()
        layout.addWidget(self.alarms_list)
        
        # Delete button
        self.delete_button = QPushButton("Delete Selected Alarm")
        self.delete_button.setObjectName("deleteButton")
        self.delete_button.clicked.connect(self.delete_alarm)
        layout.addWidget(self.delete_button)
        
        # Update time immediately
        self.update_time()
        
    def update_snooze_time(self):
        self.snooze_time = self.snooze_spin.value()
        
    def update_time(self):
        current_time = datetime.datetime.now()
        time_str = current_time.strftime("%I:%M:%S %p")
        date_str = current_time.strftime("%A, %B %d, %Y")
        
        self.time_label.setText(time_str)
        self.date_label.setText(date_str)
        
        # Check if any alarm should trigger
        self.check_alarms(current_time)
        
    def add_alarm(self):
        alarm_time = self.alarm_time.time()
        alarm_str = alarm_time.toString("hh:mm AP")
        
        # Create alarm item with checkbox
        item = QListWidgetItem()
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(5, 5, 5, 5)
        
        checkbox = QCheckBox(alarm_str)
        checkbox.setChecked(True)
        layout.addWidget(checkbox)
        
        widget.setLayout(layout)
        item.setSizeHint(widget.sizeHint())
        
        self.alarms_list.addItem(item)
        self.alarms_list.setItemWidget(item, widget)
        
        # Store alarm info
        self.alarms.append({
            "time": alarm_time,
            "item": item,
            "active": True,
            "checkbox": checkbox
        })
        
    def delete_alarm(self):
        current_row = self.alarms_list.currentRow()
        if current_row >= 0:
            item = self.alarms_list.takeItem(current_row)
            # Remove from alarms list
            for alarm in self.alarms[:]:
                if alarm["item"] == item:
                    self.alarms.remove(alarm)
                    break
        
    def check_alarms(self, current_time):
        current_qtime = QTime(current_time.hour, current_time.minute, current_time.second)
        
        for alarm in self.alarms:
            if (alarm["active"] and alarm["checkbox"].isChecked() and 
                alarm["time"].hour() == current_qtime.hour() and 
                alarm["time"].minute() == current_qtime.minute() and
                current_time.second == 0):  # Only trigger at the start of the minute
                self.trigger_alarm()
                
    def trigger_alarm(self):
        # Play alarm sound in a loop
        pygame.mixer.music.play(loops=-1)
        
        # Enable snooze and stop buttons
        self.snooze_button.setEnabled(True)
        self.stop_button.setEnabled(True)
        
        # Show alert message
        QMessageBox.information(self, "Alarm", "Wake up! It's time!", QMessageBox.Ok)
        
    def snooze_alarm(self):
        # Stop current alarm
        self.stop_alarm()
        
        snooze_time = QTime.currentTime().addSecs(self.snooze_time * 60)
        
        # Set alarm time to snooze time
        self.alarm_time.setTime(snooze_time)
        
        # Add a new alarm for the snooze time
        self.add_alarm()
        
    def stop_alarm(self):
        # Stop alarm sound
        pygame.mixer.music.stop()
        
        # Disable buttons
        self.snooze_button.setEnabled(False)
        self.stop_button.setEnabled(False)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # Set application style
    app.setStyle("Fusion")
    
    # Create and show the alarm clock
    alarm_clock = AlarmClock()
    alarm_clock.show()
    
    sys.exit(app.exec_())
