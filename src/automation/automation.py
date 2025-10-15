from datetime import datetime
import smtplib
from email.mime.text import MIMEText
from apscheduler.schedulers.background import BackgroundScheduler

class AutomationAssistant:
    def __init__(self):
        self.scheduler = BackgroundScheduler()
        self.scheduler.start()

    def schedule_task(self, task_name, task_time, task_function):
        self.scheduler.add_job(task_function, 'date', run_date=task_time, id=task_name)
        print(f"Task '{task_name}' scheduled for {task_time}.")

    def send_email(self, subject, body, to_email):
        from_email = "your_email@example.com"
        password = "your_password"

        msg = MIMEText(body)
        msg['Subject'] = subject
        msg['From'] = from_email
        msg['To'] = to_email

        try:
            with smtplib.SMTP('smtp.example.com', 587) as server:
                server.starttls()
                server.login(from_email, password)
                server.send_message(msg)
            print(f"Email sent to {to_email}.")
        except Exception as e:
            print(f"Failed to send email: {e}")

    def set_reminder(self, reminder_message, reminder_time):
        def reminder():
            print(f"Reminder: {reminder_message}")

        self.schedule_task("reminder", reminder_time, reminder)

    def stop_scheduler(self):
        self.scheduler.shutdown()
        print("Scheduler stopped.")

# Example usage
if __name__ == "__main__":
    assistant = AutomationAssistant()
    assistant.set_reminder("Meeting at 3 PM", datetime(2023, 10, 30, 15, 0))
    assistant.send_email("Test Subject", "This is a test email.", "recipient@example.com")