import argparse
import logging
import threading

from assistant.voice_assistant import VoiceAssistant
from ui.state import AssistantState, StateLogHandler
from ui.terminal import TerminalUI

LOG_FORMAT = "%(levelname)-7s %(name)s | %(message)s"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Pixie AI voice assistant")
    parser.add_argument("--debug", action="store_true", help="Verbose dev logging (default hides INFO chatter)")
    parser.add_argument("--headless", action="store_true", help="No terminal UI, plain log output")
    return parser.parse_args()


def configure_logging(debug: bool, headless: bool, state: AssistantState) -> None:
    # Prod (default): only warnings/errors. Headless keeps INFO so terminal users see activity.
    level = logging.DEBUG if debug else (logging.INFO if headless else logging.WARNING)
    logging.basicConfig(level=level, format=LOG_FORMAT)

    if debug:
        logging.getLogger("wakeword").setLevel(logging.DEBUG)
        logging.getLogger("audio").setLevel(logging.DEBUG)

    if not headless:
        # Route logs into the UI panel instead of stderr
        for handler in logging.getLogger().handlers[:]:
            logging.getLogger().removeHandler(handler)
        handler = StateLogHandler(state)
        handler.setLevel(logging.DEBUG if debug else logging.WARNING)
        handler.setFormatter(logging.Formatter(LOG_FORMAT))
        logging.getLogger().addHandler(handler)


def main() -> None:
    args = parse_args()
    state = AssistantState()
    configure_logging(args.debug, args.headless, state)

    logger = logging.getLogger(__name__)
    assistant = VoiceAssistant(state=state)

    if args.headless:
        try:
            assistant.run()
        except KeyboardInterrupt:
            logger.info("Shutting down...")
        finally:
            assistant.close()
        return

    # Wake-word loop runs in a worker thread; the Rich UI renders in the main thread
    worker = threading.Thread(target=assistant.run, daemon=True)
    worker.start()

    ui = TerminalUI(state)
    try:
        ui.run()
    except KeyboardInterrupt:
        logger.info("Shutting down...")
    finally:
        state.running = False
        assistant.close()
        worker.join(timeout=5)


if __name__ == "__main__":
    main()
