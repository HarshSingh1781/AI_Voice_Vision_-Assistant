def get_current_time():
    from datetime import datetime
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def log_event(event_message):
    with open("event_log.txt", "a") as log_file:
        log_file.write(f"{get_current_time()} - {event_message}\n")

def validate_input(input_data, expected_type):
    if not isinstance(input_data, expected_type):
        raise ValueError(f"Expected input of type {expected_type}, got {type(input_data)}")
    return True

def format_response(response):
    return response.strip().capitalize()