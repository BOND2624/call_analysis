import requests
import json

# Sample transcript for testing
sample_transcript = """
Agent: Hello, thank you for calling TechSupport. How can I help you today?
Customer: Hi, I'm really frustrated. My internet has been down for 3 hours and I have an important meeting!
Agent: I completely understand your frustration. Let me help you get this resolved quickly. Can you tell me if any lights are showing on your modem?
Customer: There's a red light blinking on the front.
Agent: That indicates a connection issue. Let's try unplugging your modem for 30 seconds and plugging it back in.
Customer: Okay, doing that now... The light is now solid green!
Agent: Excellent! How's your internet connection now?
Customer: It's working perfectly! Thank you so much, you saved my meeting!
Agent: I'm so glad we could get that resolved quickly for you. Is there anything else I can help with today?
Customer: No, that's everything. You've been incredibly helpful!
"""

def test_api():
    url = "http://localhost:5000/api/analyze"
    
    payload = {
        "transcript": sample_transcript.strip()
    }
    
    try:
        response = requests.post(url, json=payload)
        
        if response.status_code == 200:
            result = response.json()
            print("API Test Successful!")
            print(f"Summary: {result['summary']}")
            print(f"Sentiment: {result['sentiment']}")
        else:
            print(f"API Error: {response.status_code}")
            print(response.text)
            
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to the server. Make sure the Flask app is running.")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_api()