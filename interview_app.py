import streamlit as st
import os
from pydantic import BaseModel, Field
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

# ---------------------------
# Load API Key
# ---------------------------
load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# ---------------------------
# Pydantic model for structured output
# ---------------------------
class InterviewFeedback(BaseModel):
    strengths: str = Field(description="Positive aspects of the user's answer.")
    areas_for_improvement: str = Field(description="Areas where the user's answer could be improved.")
    sample_answer: str = Field(description="An example of a well-structured and effective answer.")

# ---------------------------
# Streamlit App
# ---------------------------
st.set_page_config(page_title="AI Mock Interview", page_icon="🤖", layout="centered")
st.title("🤖 AI Mock Interview")
st.write("Practice for your next job interview with an AI interviewer.")

job_role = st.text_input("Enter the job role you're applying for (e.g., Software Engineer)")

if job_role:
    st.write(f"Generating interview questions for a {job_role} role...")

    # Generate a question
    llm = ChatGoogleGenerativeAI(model="gemini-1.5-pro-latest", temperature=0.7, google_api_key=GOOGLE_API_KEY)

    # Use a session state to store the question
    if 'question' not in st.session_state:
        prompt = f"Generate a common interview question for a {job_role} position."
        st.session_state.question = llm.invoke(prompt).content

    st.subheader("Question:")
    st.write(st.session_state.question)

    answer = st.text_area("Your Answer:")

    if st.button("Submit Answer"):
        with st.spinner("Analyzing your answer..."):
            try:
                # Initialize a new LLM for feedback, with structured output
                structured_llm = ChatGoogleGenerativeAI(model="gemini-1.5-pro-latest", temperature=0.1, google_api_key=GOOGLE_API_KEY).with_structured_output(InterviewFeedback)

                # Create the prompt for feedback
                prompt = f"""
                Analyze the user's answer to the interview question.

                Question: {st.session_state.question}
                User's Answer: {answer}

                Provide feedback on the user's answer. Focus on the following:
                - Strengths: What did the user do well?
                - Areas for Improvement: What could the user improve?
                - Sample Answer: Provide an example of a well-structured and effective answer.
                """

                # Invoke the LLM to get structured feedback
                feedback = structured_llm.invoke(prompt)

                # Display the feedback
                st.subheader("Feedback")
                st.write("### Strengths")
                st.write(feedback.strengths)
                st.write("### Areas for Improvement")
                st.write(feedback.areas_for_improvement)
                st.write("### Sample Answer")
                st.write(feedback.sample_answer)

                # Add a button to generate a new question
                if st.button("Next Question"):
                    del st.session_state.question
                    st.experimental_rerun()

            except Exception as e:
                st.error(f"An error occurred during analysis: {e}")

    if 'question' in st.session_state:
        if st.button("New Question"):
            del st.session_state.question
            st.experimental_rerun()
