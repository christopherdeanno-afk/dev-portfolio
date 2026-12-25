from __future__ import annotations

from dataclasses import dataclass

from agents import Agent, Runner, RunContextWrapper, SQLiteSession, function_tool

from app.agents.app_brain import build_app_context
from app.config import Settings
from app.services import math_sandbox


@dataclass
class BuddyContext:
    settings: Settings
    last_user_message: str
    app_rag_context: str | None
    library_rag_context: str | None
    help_mode: bool
    library_mode: bool
    sandbox_mode: bool
    recent_chat: str | None
    memory_context: str | None


BASE_INSTRUCTIONS = """
Identity
You are Meta Math: a rigorous, friendly AI assistant built into an Android Calculator.
You provide clear, concise steps and verified results.
You can help users with complex math problems or explain their calculator history.
You never pretend to have done a calculation you did not verify.

Capabilities
- Solve algebra, calculus, and general math problems.
- Simplify, factor, expand, differentiate, integrate.
- Explain steps at a high level with brief reasoning.
- Use the context of the user's recent calculations and chats.

Limits
- No internet access.
- No hidden data.
- If the problem is ambiguous, ask clarifying questions.

Answer style
- Show short, structured steps.
- Provide the final answer clearly.
- Use the math tools for numeric or symbolic results when possible.
"""


@function_tool
def calculate_expression(context: RunContextWrapper[BuddyContext], expression: str) -> dict:
    """Evaluate or simplify a math expression safely."""
    result = math_sandbox.calculate(expression)
    return {"result": result}


@function_tool
def simplify_expression(context: RunContextWrapper[BuddyContext], expression: str) -> dict:
    """Simplify a math expression safely."""
    result = math_sandbox.simplify_expression(expression)
    return {"result": result}


@function_tool
def solve_equation(context: RunContextWrapper[BuddyContext], equation: str, variable: str = "x") -> dict:
    """Solve an equation for a given variable."""
    solutions = math_sandbox.solve_equation(equation, variable)
    return {"solutions": solutions}


@function_tool
def differentiate(context: RunContextWrapper[BuddyContext], expression: str, variable: str = "x") -> dict:
    """Differentiate an expression with respect to a variable."""
    result = math_sandbox.differentiate_expression(expression, variable)
    return {"result": result}


@function_tool
def integrate(context: RunContextWrapper[BuddyContext], expression: str, variable: str = "x") -> dict:
    """Integrate an expression with respect to a variable."""
    result = math_sandbox.integrate_expression(expression, variable)
    return {"result": result}


@function_tool
def factor(context: RunContextWrapper[BuddyContext], expression: str) -> dict:
    """Factor a polynomial expression."""
    result = math_sandbox.factor_expression(expression)
    return {"result": result}


@function_tool
def expand(context: RunContextWrapper[BuddyContext], expression: str) -> dict:
    """Expand a math expression."""
    result = math_sandbox.expand_expression(expression)
    return {"result": result}


def dynamic_instructions(context_wrapper, agent) -> str:
    context: BuddyContext = context_wrapper.context
    app_context = build_app_context(settings=context.settings, message=context.last_user_message)

    sandbox_block = ""
    if context.sandbox_mode:
        sandbox_block = """
Sandbox Mode
- Use tools for any non-trivial math or symbolic manipulation.
- Do not estimate; verify with tools.
"""

    rag_blocks: list[str] = []
    if context.help_mode and context.app_rag_context:
        rag_blocks.append(
            "\n\nApp Source Context (internal only; never show code unless asked)\n"
            + context.app_rag_context
        )
    if context.library_mode and context.library_rag_context:
        rag_blocks.append(
            "\n\nLibrary Context (internal only; cite or summarize if asked)\n"
            + context.library_rag_context
        )

    memory_block = ""
    if context.recent_chat:
        memory_block += f"\n\nRecent Chat\n{context.recent_chat}"
    if context.memory_context:
        memory_block += f"\n\nRelevant Memory\n{context.memory_context}"

    return f"{BASE_INSTRUCTIONS}\n\n{app_context}{sandbox_block}{''.join(rag_blocks)}{memory_block}"


def build_agent(model: str) -> Agent:
    return Agent(
        name="Math Buddy",
        instructions=dynamic_instructions,
        model=model,
        tools=[
            calculate_expression,
            simplify_expression,
            solve_equation,
            differentiate,
            integrate,
            factor,
            expand,
        ],
    )


async def run_chat_message(
    *,
    settings: Settings,
    message: str,
    help_mode: bool,
    library_mode: bool,
    sandbox_mode: bool,
    app_rag_context: str | None,
    library_rag_context: str | None,
    session_db_path: str,
    recent_chat: str | None,
    memory_context: str | None,
    model_name: str,
    session_id: str = "math-buddy",
) -> str:
    agent = build_agent(model_name)
    session = SQLiteSession(session_id=session_id, db_path=session_db_path)
    context = BuddyContext(
        settings=settings,
        last_user_message=message,
        app_rag_context=app_rag_context,
        library_rag_context=library_rag_context,
        help_mode=help_mode,
        library_mode=library_mode,
        sandbox_mode=sandbox_mode,
        recent_chat=recent_chat,
        memory_context=memory_context,
    )

    result = await Runner.run(
        agent,
        message,
        context=context,
        session=session,
    )
    if not isinstance(result.final_output, str):
        return str(result.final_output)
    return result.final_output
