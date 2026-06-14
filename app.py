import streamlit as st
import os
from PIL import Image
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Load environment variables
load_dotenv()

# Initialize the Gemini Client
# It automatically picks up the GEMINI_API_KEY from the environment
client = genai.Client()

def get_gemini_response(image_file, prompt, system_instruction):
    """
    Sends the invoice image and custom prompt to the Gemini model.
    """
    # Convert Streamlit uploaded file bytes into PIL Image for the SDK
    image = Image.open(image_file)
    
    # Use the latest recommended multimodal model
    model_id = "gemini-3.5-flash" 
    
    # Configure the request with a system instruction to ground the AI's behavior
    config = types.GenerateContentConfig(
        system_instruction=system_instruction,
    )
    
    # Generate content by passing both the prompt and the image in the contents list
    response = client.models.generate_content(
        model=model_id,
        contents=[prompt, image],
        config=config
    )
    return response.text

# --- Streamlit UI Setup ---
st.set_page_config(page_title="MultiLanguage Invoice Extractor", page_icon="💼", layout="centered")

st.header("Multi-Language Invoice Extractor 💼✨")
st.write(
    "Upload any invoice image (English, Spanish, Hindi, German, Japanese, etc.), "
    "and ask specific questions to extract targeted data point instantly!"
)

# Input prompt from user
user_prompt = st.text_input(
    "What information do you want to extract?", 
    placeholder="e.g., What is the total amount, tax breakdown, and due date?"
)

# File uploader for the invoice image
uploaded_file = st.file_uploader("Choose an invoice image...", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    # Display the uploaded image to the user
    image = Image.open(uploaded_file)
    st.image(image, caption="Uploaded Invoice Image", use_container_width=True)

# Submit button
submit = st.button("Extract Invoice Data")

# Professional persona setup for the model
system_persona = """
You are an expert financial analyst and OCR data extraction engine specializing in global invoices. 
Your task is to analyze the provided invoice image and accurately answer the user's query based strictly on the visual data.
- You can read and translate multiple languages fluently.
- If the user asks for structural data, try to format it cleanly using tables or bullet points.
- If a requested field is missing, state 'Not provided in the invoice'.
- Maintain absolute accuracy with numbers, currency symbols, dates, and line items.
"""

# Execution logic
if submit:
    if uploaded_file is not None:
        if user_prompt.strip() != "":
            with st.spinner("Analyzing invoice structure and extracting data..."):
                try:
                    # Call the wrapper function
                    extracted_response = get_gemini_response(
                        image_file=uploaded_file, 
                        prompt=user_prompt, 
                        system_instruction=system_persona
                    )
                    st.subheader("Extracted Details:")
                    st.write(extracted_response)
                except Exception as e:
                    st.error(f"An error occurred: {e}")
        else:
            st.warning("Please provide a prompt specifying what you want to extract.")
    else:
        st.warning("Please upload an invoice image first.")