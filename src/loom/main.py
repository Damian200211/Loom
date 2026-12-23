from dotenv import load_dotenv

from loom.agent import run_coding_agent_loop


def main():
    load_dotenv()
    run_coding_agent_loop()


if __name__ == "__main__":
    main()

