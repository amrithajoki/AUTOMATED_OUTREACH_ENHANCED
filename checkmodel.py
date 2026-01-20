from google import genai

client = genai.Client(api_key="AIzaSyC-ln0JiD65PXsjvf8W6NV0hwc_TJaA0wM")

response = client.models.generate_content(
    model="models/gemini-2.5-flash",
    contents="Respond with OK"
)

print(response.text)

from google import genai

# client = genai.Client(api_key="AIzaSyC-ln0JiD65PXsjvf8W6NV0hwc_TJaA0wM")

# count = 0
# for m in client.models.list():
#     count += 1
#     print(m.name)

# print(f"\nTOTAL MODELS AVAILABLE: {count}")

