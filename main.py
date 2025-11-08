from gmail_agent.email_agent import chat_loop
from gmail_agent.logging_utils import setup_logging
import logging

if __name__ == "__main__":
    setup_logging(logging.INFO)
    chat_loop()
