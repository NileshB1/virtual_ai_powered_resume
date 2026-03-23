import asyncio
import logging
import os
from typing import List, Tuple
from pathlib import Path

import gradio as gr
from openai import OpenAI
from pydantic import ValidationError

from crew import VirtualAiPoweredResume
from models.schemas import UserQuery, AIResponse
from guardrail.guardrails import get_question_guardrail
from repository.question_tracker import QuestionHistory
from utils.helper_utils import load_context_from_me
import constants
from prompts import (
    get_classifier_prompt,
    get_direct_prompt,
)

# ---------------------------
# Logging configuration
# ---------------------------
logging.basicConfig(
    level=os.getenv("VIRTUAL_CV_LOG_LEVEL", "INFO"),
    format="%(asctime)s %(levelname)s %(name)s - %(message)s",
)
logger = logging.getLogger(__name__)


class ResumeChatBot:
    def __init__(self):
        self.crew_instance = VirtualAiPoweredResume()
        self.client = OpenAI()
        self.name = "Nilesh Barge"

        APP_DIR = Path(__file__).resolve().parent
        base_dir = APP_DIR.parent.parent

        self.context = load_context_from_me(base_dir)

        # Guardrail instance and question tracker
        self.guardrail = get_question_guardrail()
        self.question_log = QuestionHistory()

        logger.info(
            "ResumeChatBot initialized: summary_len=%d cv_len=%d",
            len(self.context.get("summary", "")),
            len(self.context.get("cv_text", "")),
        )

    # small helper
    @staticmethod
    def _sanitize_output(text: str) -> str:
        if not isinstance(text, str):
            text = str(text)
        safe = []
        for line in text.split("\n"):
            if line.startswith("- "):
                safe.append("• " + line[2:])
            else:
                safe.append(line.strip())
        return "\n".join(safe)

    # guardrail check (runs guardrail.is_resume_related in thread)
    async def _guardrail_check(self, user_message: str) -> Tuple[str, str]:
        is_related, reason = await asyncio.to_thread(self.guardrail.is_resume_related, user_message)
        if "greeting" in reason.lower():
            return "greeting", reason
        if not is_related:
            return "reject", reason
        return "allow", reason

    # routing (runs OpenAI classifier in thread)
    async def _route_message(self, user_message: str) -> str:
        classifier_prompt = get_classifier_prompt(
            name=self.name,
            summary=self.context["summary"],
            cv=self.context["cv_text"],
            user_message=user_message,
        )

        logger.debug("Routing message via OpenAI: %s", user_message[:200])

        # run blocking OpenAI call in a thread
        response = await asyncio.to_thread(
            self.client.chat.completions.create,
            model="gpt-4o-mini",
            messages=[{"role": "system", "content": classifier_prompt}],
        )

        verdict = response.choices[0].message.content.strip().lower()
        logger.debug("Routing verdict: %s", verdict)
        return verdict

    # main chat async
    async def chat(self, user_message: str) -> str:
        # --------------------------
        # Pydantic input validation
        # --------------------------
        try:
            validated = UserQuery(message=user_message)
        except ValidationError as e:
            return f"Invalid query: {e}"

        user_message = validated.message

        logger.info("Incoming user message: %s", user_message)

        # guardrail
        guard_action, guard_reason = await self._guardrail_check(user_message)
        logger.debug("Guardrail action=%s reason=%s", guard_action, guard_reason)

        if guard_action == "greeting":
            return self.guardrail.get_greeting_message()
        if guard_action == "reject":
            return self.guardrail.get_rejection_message()

        # route the message
        route = await self._route_message(user_message)
        if route == "reject":
            return self.guardrail.get_rejection_message()

        # Log valid questions for trending
        try:
            await asyncio.to_thread(self.question_log.add, user_message)
        except Exception:
            logger.exception("Failed to log question")

        # short intro
        if user_message.lower().strip() in ("tell me about yourself", "introduce yourself"):
            return constants.SHORT_INTRO

        # direct mode (fast path) — run OpenAI call in thread
        if route == "direct":
            direct_prompt = get_direct_prompt(
                name=self.name,
                summary=self.context["summary"],
                cv=self.context["cv_text"],
                user_message=user_message,
            )
            response = await asyncio.to_thread(
                self.client.chat.completions.create,
                model="gpt-4o",
                messages=[{"role": "system", "content": direct_prompt}],
            )
            raw = response.choices[0].message.content
            output = self._sanitize_output(raw)

            # validate response with Pydantic model
            try:
                validated_out = AIResponse(response=output)
                return validated_out.response
            except ValidationError:
                return output

        # crew mode (detailed) — run crew kickoff in thread
        if route == "crew":
            try:
                result = await asyncio.to_thread(
                    self.crew_instance.crew().kickoff,
                    {"user": self.name, "question": user_message, "context": self.context},
                )
                output = self._sanitize_output(result)
                try:
                    validated_out = AIResponse(response=output)
                    return validated_out.response
                except ValidationError:
                    return output
            except Exception as e:
                logger.exception("Crew error: %s", e)
                try:
                    safe_resp = AIResponse(response=f"Crew Error: {e}", safe=False)
                    return safe_resp.response
                except ValidationError:
                    return f"Crew Error: {e}"

        return "Unexpected routing error."

    async def get_top_questions(self, limit: int = 5) -> str:
        top = await asyncio.to_thread(self.question_log.top, limit)
        if not top:
            return constants.NO_QUESTIONS_YET
        return "\n".join([f"• {q} — {c} times" for q, c in top])


# ---------------------------
# Gradio UI wiring
# ---------------------------
bot = ResumeChatBot()


# Gradio async generator handler for chat
async def user_chat(message: str, history: List[Tuple[str, str]]):
    history.append((message, constants.THINKING_PLACEHOLDER))
    # first update (generator style)
    yield history, ""
    # compute
    reply = await bot.chat(message)
    history[-1] = (message, reply)
    # second update
    yield history, ""


# fetch top (async)
async def fetch_top(history: List[Tuple[str, str]]):
    trending = await bot.get_top_questions()
    history.append(("📊 Trending Questions", trending))
    return history


# ask predefined (async)
async def ask_predefined(question: str, history: List[Tuple[str, str]]):
    history.append((question, constants.THINKING_PLACEHOLDER))
    # compute
    reply = await bot.chat(question)
    history[-1] = (question, reply)
    return history


with gr.Blocks(title=constants.APP_TITLE) as demo:
    gr.Markdown(f"# **{constants.APP_TITLE}**")
    gr.Markdown(constants.APP_DESCRIPTION)

    chatbot = gr.Chatbot()

    with gr.Row():
        btn_trending = gr.Button(constants.BUTTON_TRENDING, size="sm")
        btn_skills = gr.Button(constants.BUTTON_SKILLS, size="sm")
        btn_intro = gr.Button(constants.BUTTON_INTRO, size="sm")
        btn_certs = gr.Button(constants.BUTTON_CERTS, size="sm")

    txt = gr.Textbox(label=constants.TEXTBOX_LABEL)

    # ==============================
    # Button async wrappers
    # ==============================
    async def ask_predefined_skills(history):
        return await ask_predefined(
            constants.PREDEFINED_QUERIES["Skills & Expertise"], history
        )

    async def ask_predefined_intro(history):
        return await ask_predefined(
            constants.PREDEFINED_QUERIES["Self Introduction"], history
        )

    async def ask_predefined_certs(history):
        return await ask_predefined(
            constants.PREDEFINED_QUERIES["Certifications Achieved"], history
        )


    # ==============================
    # Gradio wiring
    # ==============================
    txt.submit(user_chat, [txt, chatbot], [chatbot, txt])

    btn_trending.click(fetch_top, inputs=[chatbot], outputs=[chatbot])
    btn_skills.click(ask_predefined_skills, inputs=[chatbot], outputs=[chatbot])
    btn_intro.click(ask_predefined_intro, inputs=[chatbot], outputs=[chatbot])
    btn_certs.click(ask_predefined_certs, inputs=[chatbot], outputs=[chatbot])


if __name__ == "__main__":
    demo.launch()
