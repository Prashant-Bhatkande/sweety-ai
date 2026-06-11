def confirm_action(action_text):
    print(f"\nSweety: Boss, do you want me to {action_text}? Say yes or no.\n")

    answer = input("Confirm > ").lower().strip()

    return answer in ["yes", "y", "haan", "ha", "ok", "okay"]