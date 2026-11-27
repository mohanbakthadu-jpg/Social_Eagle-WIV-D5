from dotenv import load_dotenv
import os

load_dotenv()

print(os.getenv("SERPER_API_KEY"))