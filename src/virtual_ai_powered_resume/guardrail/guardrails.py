import re
from typing import Tuple
from openai import OpenAI
import os
from fastapi import HTTPException
import constants


class QuestionGuardrail:
    """
    A guardrail system to filter out questions that are not related to Nilesh Barge's resume.
    """

    def __init__(self, api_key: str):
        self._client = OpenAI(api_key=api_key)
        self._model = "gpt-4o-mini"

    # --------------------------------------------------------
    # MAIN CHECK
    # --------------------------------------------------------
    def is_resume_related(self, question: str) -> Tuple[bool, str]:
        question_lower = question.lower().strip()

        # 1. Allow greetings
        for pattern in constants.GREETING_PATTERNS:
            if re.search(pattern, question_lower, re.IGNORECASE):
                return True, f"Greeting matched: {pattern}"

        # 2. Block explicit unrelated questions
        for pattern in constants.NON_RESUME_PATTERNS:
            if re.search(pattern, question_lower, re.IGNORECASE):
                print(f"#### found non resume pattern")
                return False, f"Non-resume pattern matched: {pattern}"

        # 3. Keyword based check
        keyword_count = sum(1 for k in constants.RESUME_KEYWORDS if k in question_lower)
        print(f"#### keyword count {keyword_count}, question_lower is: {question_lower}")

        if keyword_count > 0:
            return True, f"Contains {keyword_count} resume keywords"

        # 4. Otherwise use LLM to classify
        return self._llm_classify_question(question)

    # --------------------------------------------------------
    # LLM Classification fallback
    # --------------------------------------------------------
    def _llm_classify_question(self, question: str) -> Tuple[bool, str]:

        try:
            response = self._client.chat.completions.create(
                model=self._model,
                messages=[
                    {"role": "system", "content": constants.RESUME_CLASSIFIER_SYSTEM_PROMPT},
                    {"role": "user", "content": f"Question: {question}"},
                ],
                temperature=0.1,
                max_tokens=5
            )

            result = response.choices[0].message.content.strip().upper()

            return (result == "YES"), f"LLM classified: {result}"

        except Exception as e:
            # Fail open (allow)
            return True, f"LLM failure → fallback allow: {str(e)}"

    # --------------------------------------------------------
    # Greeting message
    # --------------------------------------------------------
    def get_greeting_message(self) -> str:
        return constants.GREETINGS_MESSAGE

    # --------------------------------------------------------
    # Rejection message
    # --------------------------------------------------------
    def get_rejection_message(self) -> str:
        return (
            "I’m here to assist only with **Nilesh Barge’s professional background, skills, "
            "experience, projects, or achievements**.\n\n"
            "Please ask a career-related question!"
        )


def get_question_guardrail() -> QuestionGuardrail:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise HTTPException(status_code=500, detail="OPENAI_API_KEY is not set")
    return QuestionGuardrail(api_key=api_key)
