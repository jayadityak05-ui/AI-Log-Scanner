import re
from groq import Groq, BadRequestError
import tomllib
import json

MODEL = "openai/gpt-oss-20b"

with open("confidential.toml", "rb") as f:   # tomllib needs "rb"
    config = tomllib.load(f)

client = Groq(api_key=config["LOGGER_API_KEY"])
x = open ("sample.log")
array = x.readlines()
tally = {}
names = {}
count = 0


for i in range (len(array)):
      if "Failed" in array[i]:
        count += 1
        ip = re.search("\d+\.\d+\.\d+\.\d+", array[i])
        profile = re.search("for (?:invalid user )?(\S+)", array[i])
        address = ip.group()
        user = profile.group(1)
        tally[address] = tally.get(address,0) + 1
        names[user] = names.get(user, 0) + 1


def get_lines_for_ip(address):
    found = [row.strip() for row in array if f"from {address} " in row]
    accepted = [row for row in found if "Accepted" in row]
    return {"accepted": accepted[-5:], "recent": found[-10:]}

def send_alert(address, reason):
    print("ALERT:", address, "-", reason)
    return "alert sent"

FUNCTIONS = {"get_lines_for_ip": get_lines_for_ip, "send_alert": send_alert}

def tool(name, description, params):
    return {"type": "function", "function": {
        "name": name, "description": description,
        "parameters": {"type": "object",
                       "properties": {p: {"type": "string"} for p in params},
                       "required": params}}}

TOOLS = [
    tool("get_lines_for_ip", "Get log lines for one IP", ["address"]),
    tool("send_alert", "Raise an alert for a dangerous IP", ["address", "reason"]),
]

summary = "\n".join(f"{a}: {n} failed lines" for a, n in tally.items() if n > 5)

messages = [
    {"role": "system", "content": "You are a security analyst. Check suspicious IPs with the tools, send alerts for dangerous ones, then give a short report."},
    {"role": "user", "content": summary},
]

for step in range(8):
    try:
        msg = client.chat.completions.create(
            model=MODEL, messages=messages, tools=TOOLS
        ).choices[0].message
    except BadRequestError as e:
        if "tool_use_failed" not in str(e):
            raise
        print("Bad tool call, retrying...")
        continue
    messages.append(msg)
    if not msg.tool_calls:
        print(msg.content)
        break
    for call in msg.tool_calls:
        args = json.loads(call.function.arguments)
        print("Agent is calling:", call.function.name, args)
        result = FUNCTIONS[call.function.name](**args)
        messages.append({"role": "tool", "tool_call_id": call.id,
                         "content": json.dumps(result)})
else:
    print("Stopped: step limit reached")

