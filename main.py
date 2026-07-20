import logging

from assistant.voice_assistant import VoiceAssistant


def main():

    # logging config
    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)-7s %(name)s | %(message)s",
    )

    logging.getLogger("wakeword").setLevel(logging.DEBUG)
    logging.getLogger("audio").setLevel(logging.DEBUG)

    assistant = VoiceAssistant()
    assistant.run()


if __name__ == "__main__":
    main()
