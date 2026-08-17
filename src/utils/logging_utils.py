import logging
import sys

class TaggedFormatter(logging.Formatter):
    def format(self, record):
        tag = getattr(record, 'tag', 'SYSTEM')
        log_fmt = f"[{tag}] %(asctime)s - %(levelname)s - %(message)s"
        formatter = logging.Formatter(log_fmt, datefmt='%Y-%m-%d %H:%M:%S')
        return formatter.format(record)

def setup_logger(name="genar_pader", level=logging.INFO):
    logger = logging.getLogger(name)
    logger.setLevel(level)
    if not logger.handlers:
        ch = logging.StreamHandler(sys.stdout)
        ch.setLevel(level)
        ch.setFormatter(TaggedFormatter())
        logger.addHandler(ch)
    return logger

logger = setup_logger()

def log_data(msg: str, level=logging.INFO):
    logger.log(level, msg, extra={'tag': 'DATA'})

def log_validation(msg: str, level=logging.INFO):
    logger.log(level, msg, extra={'tag': 'VALIDATION'})

def log_analysis(msg: str, level=logging.INFO):
    logger.log(level, msg, extra={'tag': 'ANALYSIS'})

def log_evidence(msg: str, level=logging.INFO):
    logger.log(level, msg, extra={'tag': 'EVIDENCE'})

def log_ai(msg: str, level=logging.INFO):
    logger.log(level, msg, extra={'tag': 'AI'})

def log_review(msg: str, level=logging.INFO):
    logger.log(level, msg, extra={'tag': 'REVIEW'})

def log_report(msg: str, level=logging.INFO):
    logger.log(level, msg, extra={'tag': 'REPORT'})
