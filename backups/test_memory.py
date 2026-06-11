from memory import load_memory, save_memory

memory = load_memory()

memory["favorite_color"] = "blue"

save_memory(memory)

print(load_memory())