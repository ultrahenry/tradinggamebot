import PyPDF2
import os

def extract_text_from_pdf(pdf_path):
    with open(pdf_path, 'rb') as file:
        reader = PyPDF2.PdfReader(file)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text

instructions_dir = 'instructions'
for filename in os.listdir(instructions_dir):
    if filename.endswith('.pdf'):
        pdf_path = os.path.join(instructions_dir, filename)
        print(f"--- {filename} ---")
        text = extract_text_from_pdf(pdf_path)
        print(text[:2000])  # Print first 2000 chars to avoid too much output
        print("\n" + "="*50 + "\n")