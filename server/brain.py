def think(user):


  text = user.lower()

  if "your name" in text:
    return "My name is Sweety."

  if "who are you" in text:
    return "I am your personal AI assistant."

  if "hello" in text:
    return "Hello boss."

  if "good morning" in text:
    return "Good morning boss."

  if "how are you" in text:
    return "I am ready."

  return None

