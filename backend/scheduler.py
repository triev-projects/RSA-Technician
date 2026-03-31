import logging
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from database import get_db

logger = logging.getLogger("triev_rsa.scheduler")

_scheduler = BackgroundScheduler(timezone="Asia/Kolkata")


# -----------------------------------------------
# Job: sync riders from Google Sheets / source
# (kept as a subprocess call to match original)
# -----------------------------------------------

def sync_riders():
    import subprocess
    try:
        logger.info("Running rider sync...")
        subprocess.Popen(["python", "services/sync_riders.py"])
    except Exception as e:
        logger.error(f"Rider sync failed: {e}")


# -----------------------------------------------
# Job: auto-close stale ASSIGNED tickets
# (no update in 6 hours → flag for review)
# -----------------------------------------------

def flag_stale_tickets():
    try:
        with get_db() as (conn, cursor):
            cursor.execute("""
                UPDATE rsa_ticket_master
                SET issue_note = CONCAT(issue_note, ' [AUTO: stale >6h]')
                WHERE ticket_status = 'ASSIGNED'
                  AND assigned_at < NOW() - INTERVAL '6 hours'
                  AND issue_note NOT LIKE '%[AUTO:%'
            """)
            count = cursor.rowcount
            if count:
                logger.warning(f"Flagged {count} stale ticket(s)")
    except Exception as e:
        logger.error(f"Stale ticket job failed: {e}")


# -----------------------------------------------
# Job: update active_tickets count on technicians
# -----------------------------------------------

def refresh_tech_active_counts():
    try:
        with get_db() as (conn, cursor):
            cursor.execute("""
                UPDATE technicians t
                SET active_tickets = (
                    SELECT COUNT(*)
                    FROM rsa_ticket_master m
                    WHERE m.tech_id = t.tech_id
                      AND m.ticket_status IN ('ASSIGNED')
                )
            """)
    except Exception as e:
        logger.error(f"Tech count refresh failed: {e}")


# -----------------------------------------------
# Exported start / stop functions
# called from main.py lifespan
# -----------------------------------------------

def start():
    _scheduler.add_job(
        sync_riders,
        IntervalTrigger(minutes=5),
        id="sync_riders",
        replace_existing=True
    )
    _scheduler.add_job(
        flag_stale_tickets,
        IntervalTrigger(minutes=30),
        id="flag_stale",
        replace_existing=True
    )
    _scheduler.add_job(
        refresh_tech_active_counts,
        IntervalTrigger(minutes=1),
        id="refresh_tech_counts",
        replace_existing=True
    )
    _scheduler.start()
    logger.info("Scheduler started: sync_riders(5m), flag_stale(30m), refresh_tech_counts(1m)")


def stop():
    _scheduler.shutdown(wait=False)
    logger.info("Scheduler stopped")