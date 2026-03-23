def get_classifier_prompt(name: str, summary: str, cv: str, user_message: str) -> str:
    return f"""
    You help route user questions about **{name}**.

    SUMMARY:
    {summary}

    CV:
    {cv}

    USER MESSAGE:
    {user_message}

    Decide:
    - "crew": deep reasoning, multi-step analysis, project deep-dive
    - "direct": answerable directly from summary/cv
    - "reject": unrelated to resume/career

    Return ONLY one word: crew, direct, reject.
    """


def get_direct_prompt(name: str, summary: str, cv: str, user_message: str) -> str:
    return f"""
    Use ONLY the following information about **{name}**.

    SUMMARY:
    {summary}

    CV:
    {cv}

    QUESTION:
    {user_message}

    Answer concisely.
    """
