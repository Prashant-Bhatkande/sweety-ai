def create_plan(user_text):

    text = user_text.lower()

    plan = []


    if "open" in text:

        plan.append(
            "Open requested app"
        )


    if "search" in text:

        query = text.split(
            "search",
            1
        )[-1].strip()

        if query:

            plan.append(
                f"Search {query}"
            )


    if "send" in text:

        plan.append(
            "Prepare message"
        )


    if not plan:

        return None


    return plan