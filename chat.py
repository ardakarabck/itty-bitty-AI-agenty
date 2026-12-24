import requests

URL = "http://localhost:11434/api/chat"
MODEL = "qwen3.5:9b"

messages = [{"role": "system", "content": "You are a terse assistant. Answer in one sentence."}]
while True:
    user = input("you> ")
    # TODO 1: append the user's message to `messages`
    messages.append({"role": "user", "content": user})
    # TODO 2: POST {"model", "messages", "stream": False, "think": False} to URL
    retval = requests.post(URL, json={"model" : MODEL, "messages" : messages, "stream" : False, "think": False});
    retval.raise_for_status()
    # TODO 3: get the reply text out of the JSON
    reply = retval.json()["message"]["content"] 
    # TODO 4: append the reply to `messages` with role "assistant"
    messages.append({"role": "assistant", "content": reply})
    print("bot>", reply)

    # Optional part speed and token spent :)
    data = retval.json()
    print(f"{data['eval_count'] / (data['eval_duration'] / 1e9):.1f} tokens/s")