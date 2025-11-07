from ollama import Client
try:
    client = Client(host='http://localhost:11434')
    models = client.list()
    print("Raw response:", models)
    print("Models list:", models.get('models', []))
    for model in models.get('models', []):
        print("Model details:", model)
except Exception as e:
    print(f"Error: {e}")