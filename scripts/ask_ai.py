# Sends each question in prompts/ to the OpenAI API and saves the answer.
# Then, from the cs340 folder:  python3 scripts/ask_ai.py MODEL_NAME
import glob, json, os, sys, time, urllib.request

model = sys.argv[1]
key = os.environ["OPENAI_API_KEY"]
os.makedirs("answers_api", exist_ok=True)

for path in sorted(glob.glob("prompts/*.txt")):
    question = open(path).read()

    body = {"model": model, "messages": [{"role": "user", "content": question}]}
    request = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + key,
                 "Content-Type": "application/json"})
    reply = json.load(urllib.request.urlopen(request))

    file = open(path.replace("prompts/", "answers_api/"), "w")
    file.write("Model: " + reply["model"] + " (OpenAI API)\n")
    file.write("Date: " + time.strftime("%B %d, %Y") + "\n\n")
    file.write(reply["choices"][0]["message"]["content"] + "\n")
    file.close()
    print("Saved", path)
