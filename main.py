from agents.literature_agent import literature_agent

print("Welcome to MediResearch AI!")

question = input("\nEnter your research question: ")

try:

    response = literature_agent.run(question)

    print("\nMediResearch AI Research Response:\n")
    print(response)

except Exception as error:

    print("\nSomething went wrong:", error)


