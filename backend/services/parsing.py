import re

def parse_intent(transcription: str):
    """
    Parses intent from Transcription.
    Possible intents: 'add', 'mark_done', 'delete', 'unknown'
    Returns: (intent, parameters, log)
    """
    text = transcription.lower().strip()
    
    # 1. Add command
    # Regex for "add [task title]"
    add_match = re.search(r'^(?:add|create|new)\s+(.+)', text)
    if add_match:
        task_title = add_match.group(1).capitalize()
        return "add", {"title": task_title}, f"Found 'add' intent with title: {task_title}"
    
    # 2. Mark Done command
    # Regex for "mark task [id] done" or "complete task [id]"
    mark_match = re.search(r'(?:mark|complete)\s+(?:task\s+)?(\d+)\s*(?:done|complete)?', text)
    if mark_match:
        task_id = int(mark_match.group(1))
        return "mark_done", {"id": task_id}, f"Found 'mark_done' intent for Task ID: {task_id}"

    # 3. Delete command
    # Regex for "delete [task id]"
    delete_match = re.search(r'(?:delete|remove)\s+(?:task\s+)?(\d+)', text)
    if delete_match:
        task_id = int(delete_match.group(1))
        return "delete", {"id": task_id}, f"Found 'delete' intent for Task ID: {task_id}"

    return "unknown", {}, f"Could not parse intent from: {transcription}"
