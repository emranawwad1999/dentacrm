from apscheduler.schedulers.background import BackgroundScheduler

def start_scheduler():
    sched = BackgroundScheduler(timezone="UTC")
    def _tick():
        return
    sched.add_job(_tick, "interval", minutes=10, id="tick")
    sched.start()
    return sched

def send_test_now(appt_id: int) -> bool:
    return True
