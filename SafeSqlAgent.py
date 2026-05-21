from agent.sql_agent import answer_question


def main() -> None:
    print("Safe SQL Analyst Agent")
    print("Ask questions about the sales database.")
    print("Type 'exit' to quit.")
    print()

    while True:
        user_question = input("Question: ").strip()

        if user_question.lower() in ["exit", "quit", "q"]:
            print("Goodbye.")
            break

        if not user_question:
            print("Please enter a question.")
            continue

        result = answer_question(user_question)

        print()
        print("Generated SQL:")
        print(result["sql"])
        print()

        print("Answer:")
        print(result["answer"])
        print()


if __name__ == "__main__":
    main()