import pyttsx3

engine = pyttsx3.init()

voices = engine.getProperty("voices")

engine.setProperty("voice", voices[2].id)

engine.setProperty("rate", 180)

engine.say("Hello Boss. I am Sweety.")
engine.runAndWait()