
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda

from llm_service import llm_service


# Connect LangChain with our existing LLM service

prompt_template = ChatPromptTemplate.from_messages([
    ("human", "{prompt}")
])


llm_runnable = RunnableLambda(
    lambda message: llm_service.generate_response(
        message.to_string()
    )["response"]
)


# Create a reusable LangChain chain

research_chain = prompt_template | llm_runnable


def ask_llm(prompt):

    response = research_chain.invoke({
        "prompt": prompt
    })

    return response
