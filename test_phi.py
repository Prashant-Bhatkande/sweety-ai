from ollama import chat
import time

t=time.time()

r=chat(
    model="phi4-mini",
    messages=[
        {
            "role":"system",
            "content":"Answer in one sentence only."
        },
        {
            "role":"user",
            "content":"What is capitalism?"
        }
    ],
    options={
        "num_predict":20
    }
)

print(r.message.content)
print(time.time()-t)