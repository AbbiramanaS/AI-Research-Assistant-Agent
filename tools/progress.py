
from datetime import datetime


# ==========================================
# RESEARCH PROGRESS EVENT
# ==========================================

def emit_progress(
    callback=None,
    stage="",
    message="",
    progress=0,
    sources=0,
    evidence=0,
    queries=0
):

    event = {
        "stage": stage,
        "message": message,
        "progress": max(0, min(100, progress)),
        "sources": sources,
        "evidence": evidence,
        "queries": queries,
        "timestamp": datetime.now().isoformat(
            timespec="seconds"
        )
    }

    if callback is not None:

        callback(event)

    return event


# ==========================================
# STANDALONE TEST
# ==========================================

if __name__ == "__main__":

    import time

    def display_progress(event):

        print(
            f"[{event['progress']}%] "
            f"{event['stage']}: "
            f"{event['message']}"
        )

    stages = [
        ("Planning", "Creating research plan", 10),
        ("Searching", "Searching websites", 25),
        ("Research", "Collecting evidence", 50),
        ("Evaluation", "Evaluating evidence", 75),
        ("Report", "Generating report", 90),
        ("Completed", "Research finished", 100)
    ]

    for stage, message, progress in stages:

        emit_progress(
            callback=display_progress,
            stage=stage,
            message=message,
            progress=progress
        )

        time.sleep(0.5)
