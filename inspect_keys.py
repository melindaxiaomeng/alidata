import json

def inspect_json():
    with open('data.json', 'r') as f:
        data = json.load(f)
    
    # Handle list wrapper
    if isinstance(data, list):
        data = data[0]["name"]
    
    print("Top keys:", data.keys())
    
    if "data" in data:
        print("data keys:", data["data"].keys())
        if "value" in data["data"]:
            print("data.value keys:", data["data"]["value"].keys())

if __name__ == "__main__":
    inspect_json()
