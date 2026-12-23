"""LangGraph pipeline: Editor -> Script -> Translation."""

import os
from typing import TypedDict


# Define the state of our graph
class PipelineState(TypedDict):
    raw_input: str
    edited_text: str
    script_text: str
    final_output: str


from langchain_groq import ChatGroq
from dotenv import load_dotenv

load_dotenv()

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.7,
    api_key=os.getenv("GROQ_API_KEY")
)


# Stage 1: Editor Node
def editor_node(state: PipelineState) -> dict:
    prompt = f"""
    You are a professional editor.
    Clean up grammar, remove typos, and improve readability.

    Raw input: {state['raw_input']}

    Return only the edited text.
    """

    response = llm.invoke(prompt)
    return {"edited_text": response.content.strip()}


# Stage 2: Script Node
def script_node(state: PipelineState) -> dict:
    prompt = f"""
    You are a professional charismatic YouTube content creator.

    Transform the edited text into a highly engaging,
    punchy and conversational YouTube script.

    Make it sound like a real person speaking passionately.
    Return only the script text.

    Edited text: {state['edited_text']}
    """

    response = llm.invoke(prompt)
    return {"script_text": response.content.strip()}


# Stage 3: Translation Node
def translation_node(state: PipelineState) -> dict:
    prompt = f"""
    You are an expert content localizer for the Indian market.

    Convert the following script into natural, flowing Hinglish.
    Alternate comfortably between Hindi and English phrases.

    Keep the energy high!
    Return only the final Hinglish text.

    Script: {state['script_text']}
    """

    response = llm.invoke(prompt)
    return {"final_output": response.content.strip()}


# Import required LangGraph components
from langgraph.graph import StateGraph, START, END

# Create the graph
graph = StateGraph(PipelineState)

# Add nodes to the graph
graph.add_node("Editor Node", editor_node)
graph.add_node("Script Node", script_node)
graph.add_node("Translation Node", translation_node)

# Connect nodes using edges
graph.add_edge(START, "Editor Node")
graph.add_edge("Editor Node", "Script Node")
graph.add_edge("Script Node", "Translation Node")
graph.add_edge("Translation Node", END)

# Compile the graph
app = graph.compile()


if __name__ == "__main__":
    # Command-line example: python workflow.py
    result = app.invoke({
        "raw_input": "AI agents are the future of tech. They can think, plan, and act on their own. LangGraph helps you build these agents with proper control and memory."
    })

    print("Your final Hinglish output is:")
    print(result["final_output"])
