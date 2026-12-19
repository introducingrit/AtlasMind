
from groq import Groq
from config.config import GROQ_API_KEY

client = Groq(api_key=GROQ_API_KEY)

try:
    models = client.models.list()

    print("AtlasMind successfully connected to Groq!")
    print("\nAvailable AI models:\n")

    for model in models.data:
        print(model.id)

except Exception as e:
    print("Connection failed:", e)
