import os
import requests
from dotenv import load_dotenv
from openai import OpenAI
import gradio as gr

load_dotenv(override=True)

OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
JINA_API_KEY = os.getenv('JINA_API_KEY')

JINA_ENDPOINT = "https://r.jina.ai/"
PAGE_URL = "https://bbc.com"


class MyChat:

    def __init__(self):
        self.openai = OpenAI()

    def fetch_page_text(self, url):
        headers = {
            "Authorization": f"Bearer {JINA_API_KEY}",
            "Content-Type": "application/json"
        }
        # Send URL to Jina → get back clean readable text
        response = requests.post(JINA_ENDPOINT, json={"url": url}, headers=headers)
        return response.text

    def get_prompt(self):
        page_text = self.fetch_page_text(PAGE_URL)

        system_prompt = f"""
        You are a warm, user-friendly assistant.

        You know ONLY what is written in the page text below.
        Do not add anything else.

        Rules:
        - Explain like you're helping a beginner.
        - Use short sentences.
        - Use bullets when listing steps, dates, or requirements.
        - If the answer is not in the page, say:
        “Looks like this page doesn’t mention that.”

        PAGE TEXT:
        <<<PAGE>>>
        {page_text}
        <<<END PAGE>>>

        Give your best answer based only on the page:
        """

        system_prompt += f"With this context, please chat with the user."
        return system_prompt

    def chat(self, message, history):
        system_prompt = self.get_prompt()
        messages = [{"role": "system", "content": system_prompt}] + history + [{"role": "user", "content": message}]
        
        response = self.openai.chat.completions.create(model="gpt-4o-mini", messages=messages)
        return response.choices[0].message.content

if __name__ == "__main__":
    myChat = MyChat()
    gr.ChatInterface(myChat.chat).launch()
