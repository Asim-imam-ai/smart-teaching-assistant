# """OpenAI structured question generation; external calls occur outside DB transactions."""
# from functools import lru_cache
# from fastapi import HTTPException
# from app.core.config import get_settings
# from app.assessment.schemas import GeneratedAssessment
# from pydantic import BaseModel

# # OpenAI strict schema uses the supported JSON-schema subset. Internal
# # Pydantic models perform semantic/length/count validation after parsing.
# class _MCQOutput(BaseModel):
#     question: str
#     options: list[str]
#     correct_index: int
#     explanation: str
#     topic: str
#     source_chunk_ids: list[str]

# class _ShortOutput(BaseModel):
#     question: str
#     answer: str
#     key_concepts: list[str]
#     topic: str
#     source_chunk_ids: list[str]

# class _LongOutput(BaseModel):
#     question: str
#     answer: str
#     marking_points: list[str]
#     topic: str
#     source_chunk_ids: list[str]

# class _AssessmentOutput(BaseModel):
#     title: str
#     mcqs: list[_MCQOutput]
#     short_questions: list[_ShortOutput]
#     long_question: _LongOutput

# @lru_cache

# def get_llm_client():
#     from openai import AsyncOpenAI
#     settings = get_settings()
#     if not settings.openai_api_key: raise HTTPException(503, detail="OpenAI service not configured")
#     client = AsyncOpenAI(api_key=settings.openai_api_key, timeout=90.0, max_retries=2)
#     if getattr(settings, "langsmith_tracing", False):
#         from langsmith.wrappers import wrap_openai
#         return wrap_openai(client)
#     return client

# async def generate_structured_assessment(system: str, user: str) -> GeneratedAssessment:
#     from openai import OpenAIError
#     settings = get_settings()
#     try:
#         result = await get_llm_client().beta.chat.completions.parse(
#             model=settings.openai_chat_model,
#             messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
#             response_format=_AssessmentOutput,
#             temperature=0.2,
#             max_completion_tokens=9000,
#         )
#         message = result.choices[0].message
#         if message.refusal: raise ValueError("Model refused this content")
#         if message.parsed is None: raise ValueError("No structured assessment returned")
#         return GeneratedAssessment.model_validate(message.parsed.model_dump())
#     except (OpenAIError, ValueError) as exc:
#         raise HTTPException(503, detail="AI question generation unavailable or incomplete") from exc






# """OpenAI structured question generation.

# External model calls happen outside database transactions.
# Invalid structured outputs are retried before failing the job.
# """

# from functools import lru_cache
# import logging

# from fastapi import HTTPException
# from pydantic import BaseModel, ValidationError

# from app.core.config import get_settings
# from app.assessment.schemas import GeneratedAssessment


# logger = logging.getLogger(__name__)

# # The application requires at least five MCQs.
# MINIMUM_MCQ_COUNT = 5

# # Total attempts, including the original request.
# MAX_VALIDATION_ATTEMPTS = 2


# # ---------------------------------------------------------
# # OpenAI-compatible structured response models
# # ---------------------------------------------------------

# class _MCQOutput(BaseModel):
#     question: str
#     options: list[str]
#     correct_index: int
#     explanation: str
#     topic: str
#     source_chunk_ids: list[str]


# class _ShortOutput(BaseModel):
#     question: str
#     answer: str
#     key_concepts: list[str]
#     topic: str
#     source_chunk_ids: list[str]


# class _LongOutput(BaseModel):
#     question: str
#     answer: str
#     marking_points: list[str]
#     topic: str
#     source_chunk_ids: list[str]


# class _AssessmentOutput(BaseModel):
#     title: str
#     mcqs: list[_MCQOutput]
#     short_questions: list[_ShortOutput]
#     long_question: _LongOutput


# # ---------------------------------------------------------
# # OpenAI client
# # ---------------------------------------------------------

# @lru_cache(maxsize=1)
# def get_llm_client():
#     from openai import AsyncOpenAI

#     settings = get_settings()

#     if not settings.openai_api_key:
#         raise HTTPException(
#             status_code=503,
#             detail="OpenAI service is not configured.",
#         )

#     client = AsyncOpenAI(
#         api_key=settings.openai_api_key,
#         timeout=90.0,
#         max_retries=2,
#     )

#     if settings.langsmith_tracing:
#         from langsmith.wrappers import wrap_openai

#         return wrap_openai(client)

#     return client


# # ---------------------------------------------------------
# # Validation feedback
# # ---------------------------------------------------------

# def format_validation_errors(error: ValidationError) -> str:
#     """Return concise validation feedback without dumping input data."""

#     issues = []

#     for item in error.errors():
#         location = ".".join(
#             str(part) for part in item.get("loc", ())
#         )

#         message = item.get("msg", "Invalid value")

#         issues.append(f"{location}: {message}")

#     return "; ".join(issues)


# # ---------------------------------------------------------
# # Structured assessment generation
# # ---------------------------------------------------------

# async def generate_structured_assessment(
#     system: str,
#     user: str,
# ) -> GeneratedAssessment:

#     from openai import OpenAIError

#     settings = get_settings()
#     client = get_llm_client()

#     validation_feedback = None
#     last_validation_error = None

#     for attempt in range(MAX_VALIDATION_ATTEMPTS):

#         # Enforce the minimum MCQ count even if the original
#         # assessment prompt does not explicitly mention it.
#         system_prompt = (
#             f"{system.strip()}\n\n"
#             "MANDATORY ASSESSMENT OUTPUT REQUIREMENTS:\n"
#             f"1. Generate at least {MINIMUM_MCQ_COUNT} MCQs.\n"
#             "2. Never return fewer than five MCQs.\n"
#             "3. Complete every required question and answer field.\n"
#             "4. Return the complete assessment, not a partial result.\n"
#             "5. Do not omit questions to shorten the response."
#         )

#         if validation_feedback:
#             system_prompt += (
#                 "\n\nPREVIOUS RESPONSE VALIDATION FAILED.\n"
#                 "Correct every validation issue listed below.\n"
#                 "Regenerate the complete assessment.\n"
#                 "Do not return only the missing fields.\n"
#                 f"Validation errors: {validation_feedback}"
#             )

#         messages = [
#             {
#                 "role": "system",
#                 "content": system_prompt,
#             },
#             {
#                 "role": "user",
#                 "content": user,
#             },
#         ]

#         try:
#             result = await client.beta.chat.completions.parse(
#                 model=settings.openai_chat_model,
#                 messages=messages,
#                 response_format=_AssessmentOutput,
#                 temperature=0.2,
#                 max_completion_tokens=9000,
#             )

#             if not result.choices:
#                 raise ValueError(
#                     "OpenAI returned no completion choices."
#                 )

#             message = result.choices[0].message

#             if message.refusal:
#                 raise ValueError(
#                     "The model refused to generate the assessment."
#                 )

#             if message.parsed is None:
#                 raise ValueError(
#                     "OpenAI returned no structured assessment."
#                 )

#             # Convert the OpenAI response into the application's
#             # stricter Pydantic assessment schema.
#             parsed_data = message.parsed.model_dump()

#             assessment = GeneratedAssessment.model_validate(
#                 parsed_data
#             )

#             # Additional explicit business validation.
#             if len(assessment.mcqs) < MINIMUM_MCQ_COUNT:
#                 raise ValueError(
#                     f"At least {MINIMUM_MCQ_COUNT} MCQs are required."
#                 )

#             logger.info(
#                 "Assessment generated successfully with %s MCQs.",
#                 len(assessment.mcqs),
#             )

#             return assessment

#         except ValidationError as exc:

#             last_validation_error = exc

#             validation_feedback = format_validation_errors(exc)

#             logger.warning(
#                 "Assessment validation failed on attempt %s/%s: %s",
#                 attempt + 1,
#                 MAX_VALIDATION_ATTEMPTS,
#                 validation_feedback,
#             )

#             # Retry once with the validation feedback.
#             if attempt + 1 < MAX_VALIDATION_ATTEMPTS:
#                 continue

#             break

#         except OpenAIError as exc:

#             logger.exception(
#                 "OpenAI request failed during assessment generation."
#             )

#             raise HTTPException(
#                 status_code=503,
#                 detail="OpenAI question generation is currently unavailable.",
#             ) from exc

#         except ValueError as exc:

#             logger.exception(
#                 "OpenAI returned an incomplete assessment."
#             )

#             raise HTTPException(
#                 status_code=503,
#                 detail="AI returned an incomplete assessment.",
#             ) from exc

#     logger.error(
#         "Assessment generation failed after %s attempts. "
#         "Final validation error: %s",
#         MAX_VALIDATION_ATTEMPTS,
#         last_validation_error,
#     )

#     raise HTTPException(
#         status_code=503,
#         detail=(
#             "AI could not generate a valid assessment after retrying. "
#             "Please retry assessment generation."
#         ),
#     ) from last_validation_error





"""OpenAI structured assessment generation.

All model output is validated before it reaches the assessment workflow.
Incomplete responses receive a bounded correction attempt.
"""

import json
import logging
import re
from functools import lru_cache
from typing import Any, Literal

from fastapi import HTTPException
from pydantic import BaseModel, ValidationError, create_model

from app.core.config import get_settings
from app.assessment.schemas import GeneratedAssessment, MCQ, ShortQuestion
from app.assessment.validator import _normalize_chunk_id, validate_assessment


logger = logging.getLogger(__name__)

MIN_MCQ_COUNT = 5
MAX_MCQ_COUNT = 20
SHORT_QUESTION_COUNT = 3

DEFAULT_GENERATION_ATTEMPTS = 3
MAX_COMPLETION_TOKENS = 16000


# ---------------------------------------------------------
# OpenAI structured output models
# ---------------------------------------------------------

class _MCQOutput(BaseModel):
    question: str
    options: list[str]
    correct_index: int
    explanation: str
    topic: str
    source_chunk_ids: list[str]


class _ShortOutput(BaseModel):
    question: str
    answer: str
    key_concepts: list[str]
    topic: str
    source_chunk_ids: list[str]


class _LongOutput(BaseModel):
    question: str
    answer: str
    marking_points: list[str]
    topic: str
    source_chunk_ids: list[str]


class _AssessmentOutput(BaseModel):
    title: str
    mcqs: list[_MCQOutput]
    short_questions: list[_ShortOutput]
    long_question: _LongOutput


class _MissingQuestionsOutput(BaseModel):
    mcqs: list[_MCQOutput]
    short_questions: list[_ShortOutput]


def _build_output_models(
    allowed_chunk_ids: set[str] | None,
) -> tuple[type[BaseModel], type[BaseModel]]:
    """Build OpenAI strict structured output models, constraining chunk IDs to an enum when grounded."""

    if not allowed_chunk_ids:
        return _AssessmentOutput, _MissingQuestionsOutput

    chunk_id_type = Literal[tuple(sorted(allowed_chunk_ids))]  # type: ignore[valid-type]
    mcq_model = create_model(
        "_GroundedMCQOutput",
        question=(str, ...),
        options=(list[str], ...),
        correct_index=(int, ...),
        explanation=(str, ...),
        topic=(str, ...),
        source_chunk_ids=(list[chunk_id_type], ...),
    )
    short_model = create_model(
        "_GroundedShortOutput",
        question=(str, ...),
        answer=(str, ...),
        key_concepts=(list[str], ...),
        topic=(str, ...),
        source_chunk_ids=(list[chunk_id_type], ...),
    )
    long_model = create_model(
        "_GroundedLongOutput",
        question=(str, ...),
        answer=(str, ...),
        marking_points=(list[str], ...),
        topic=(str, ...),
        source_chunk_ids=(list[chunk_id_type], ...),
    )
    assessment_model = create_model(
        "_GroundedAssessmentOutput",
        title=(str, ...),
        mcqs=(list[mcq_model], ...),
        short_questions=(list[short_model], ...),
        long_question=(long_model, ...),
    )
    missing_model = create_model(
        "_GroundedMissingQuestionsOutput",
        mcqs=(list[mcq_model], ...),
        short_questions=(list[short_model], ...),
    )
    return assessment_model, missing_model


# ---------------------------------------------------------
# OpenAI client
# ---------------------------------------------------------

@lru_cache
def get_llm_client():
    """Create a cached asynchronous OpenAI client."""

    from openai import AsyncOpenAI

    settings = get_settings()

    if not settings.openai_api_key:
        raise HTTPException(
            status_code=503,
            detail="OpenAI service is not configured.",
        )

    client = AsyncOpenAI(
        api_key=settings.openai_api_key,
        timeout=90.0,
        max_retries=2,
    )

    if getattr(settings, "langsmith_tracing", False):
        from langsmith.wrappers import wrap_openai

        client = wrap_openai(client)

    return client


# ---------------------------------------------------------
# Validation helpers
# ---------------------------------------------------------

def format_validation_error(exc: ValidationError) -> str:
    """Create concise validation feedback without exposing input values."""

    messages = []

    for error in exc.errors():
        location = ".".join(
            str(part) for part in error.get("loc", ())
        )

        message = error.get("msg", "Invalid value")

        messages.append(
            f"{location}: {message}"
        )

    return "; ".join(messages)


def validate_expected_mcq_count(
    data: dict[str, Any],
    expected_count: int,
) -> None:
    """Ensure the model returned exactly the requested number of MCQs."""

    mcqs = data.get("mcqs")

    if not isinstance(mcqs, list):
        raise ValueError(
            "The assessment response does not contain a valid MCQ list."
        )

    actual_count = len(mcqs)

    if actual_count != expected_count:
        raise ValueError(
            f"Expected exactly {expected_count} MCQs, "
            f"but the model returned {actual_count}. "
            f"Regenerate the assessment with exactly "
            f"{expected_count} MCQs."
        )


def validate_expected_short_count(
    data: dict[str, Any],
    expected_count: int = SHORT_QUESTION_COUNT,
) -> None:
    """Ensure the model returned the exact requested number of short questions."""

    shorts = data.get("short_questions")

    if not isinstance(shorts, list):
        raise ValueError(
            "The assessment response does not contain a valid short_questions list."
        )

    actual_count = len(shorts)

    if actual_count != expected_count:
        raise ValueError(
            f"Expected exactly {expected_count} short-answer questions, "
            f"but the model returned {actual_count}. "
            f"Regenerate the assessment with exactly {expected_count} short-answer questions."
        )


def _retry_language_note(language: str) -> str:
    if language.lower().startswith("ur"):
        return (
            "Write ALL questions, MCQ options, explanations, short answers, key concepts, "
            "long answer, marking points, topics, and title entirely in natural Urdu script (اردو)."
        )
    if language.lower().startswith("en"):
        return "Write ALL questions, options, explanations, and answers in natural English."
    return f"Write ALL questions, options, explanations, and answers in language '{language}'."


def _normalize_question_key(text: str) -> str:
    return re.sub(r"\W+", " ", text).casefold().strip()


def _filter_valid_items(
    raw_items: list[dict[str, Any]],
    model_cls: type[MCQ] | type[ShortQuestion],
    allowed_chunk_ids: set[str] | None,
    seen_questions: set[str],
) -> list[dict[str, Any]]:
    """Keep only schema-valid, non-duplicate items (with valid citations if grounded)."""

    valid: list[dict[str, Any]] = []
    for raw in raw_items:
        if not isinstance(raw, dict):
            continue
        item = dict(raw)
        if allowed_chunk_ids is not None:
            raw_ids = item.get("source_chunk_ids") or []
            cleaned_ids = list(dict.fromkeys(
                cid for cid in (_normalize_chunk_id(str(x)) for x in raw_ids) if cid
            ))
            if not cleaned_ids or not set(cleaned_ids).issubset(allowed_chunk_ids):
                continue
            item["source_chunk_ids"] = cleaned_ids
        try:
            validated = model_cls.model_validate(item)
        except ValidationError:
            continue
        key = _normalize_question_key(validated.question)
        if not key or key in seen_questions:
            continue
        seen_questions.add(key)
        valid.append(validated.model_dump())
    return valid


async def _complete_missing_questions(
    client: Any,
    *,
    system: str,
    user: str,
    missing_mcqs: int,
    missing_shorts: int,
    existing_questions: list[str],
    allowed_chunk_ids: set[str] | None,
    language: str,
    response_format: type[BaseModel] = _MissingQuestionsOutput,
) -> dict[str, list[dict[str, Any]]]:
    """Generate only the missing MCQs / short-answer questions instead of regenerating all items."""

    citation_note = (
        f" Every generated question MUST include a non-empty source_chunk_ids list using ONLY "
        f"exact UUIDs from allowed_chunk_ids: {sorted(allowed_chunk_ids)}."
        if allowed_chunk_ids is not None
        else ""
    )
    completion_prompt = {
        "instruction": (
            f"Generate ONLY {missing_mcqs} additional MCQ(s) and {missing_shorts} additional "
            "short-answer question(s) to complete an assessment. "
            "Do NOT repeat any existing question. "
            f"{_retry_language_note(language)}{citation_note}"
        ),
        "missing_mcqs": missing_mcqs,
        "missing_short_questions": missing_shorts,
        "existing_questions_to_avoid": existing_questions,
    }
    from openai import OpenAIError

    try:
        response = await client.beta.chat.completions.parse(
            model=get_settings().openai_chat_model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
                {
                    "role": "user",
                    "content": json.dumps(completion_prompt, ensure_ascii=False),
                },
            ],
            response_format=response_format,
            temperature=0.2,
            max_completion_tokens=4000,
        )
    except OpenAIError as exc:
        logger.exception("OpenAI missing-questions completion request failed.")
        raise HTTPException(
            status_code=503,
            detail="OpenAI assessment generation request failed.",
        ) from exc
    if not response.choices or response.choices[0].message.parsed is None:
        return {"mcqs": [], "short_questions": []}
    parsed = response.choices[0].message.parsed
    dumped = parsed.model_dump() if hasattr(parsed, "model_dump") else dict(parsed)
    return {
        "mcqs": list(dumped.get("mcqs") or []),
        "short_questions": list(dumped.get("short_questions") or []),
    }


async def _reconcile_assessment_counts(
    client: Any,
    data: dict[str, Any],
    *,
    system: str,
    user: str,
    expected_mcq_count: int,
    allowed_chunk_ids: set[str] | None,
    language: str,
    missing_response_format: type[BaseModel] = _MissingQuestionsOutput,
) -> dict[str, Any]:
    """Deterministically trim excess questions and regenerate only missing ones."""

    seen_questions: set[str] = set()
    long_q = data.get("long_question")
    if isinstance(long_q, dict) and isinstance(long_q.get("question"), str):
        long_key = _normalize_question_key(long_q["question"])
        if long_key:
            seen_questions.add(long_key)

    valid_mcqs = _filter_valid_items(
        list(data.get("mcqs") or []),
        MCQ,
        allowed_chunk_ids,
        seen_questions,
    )
    valid_shorts = _filter_valid_items(
        list(data.get("short_questions") or []),
        ShortQuestion,
        allowed_chunk_ids,
        seen_questions,
    )

    if len(valid_mcqs) > expected_mcq_count:
        logger.info(
            "Trimming excess MCQs from %s to %s.",
            len(valid_mcqs),
            expected_mcq_count,
        )
        valid_mcqs = valid_mcqs[:expected_mcq_count]

    if len(valid_shorts) > SHORT_QUESTION_COUNT:
        logger.info(
            "Trimming excess short questions from %s to %s.",
            len(valid_shorts),
            SHORT_QUESTION_COUNT,
        )
        valid_shorts = valid_shorts[:SHORT_QUESTION_COUNT]

    missing_mcqs = max(0, expected_mcq_count - len(valid_mcqs))
    missing_shorts = max(0, SHORT_QUESTION_COUNT - len(valid_shorts))

    if (missing_mcqs > 0 or missing_shorts > 0) and (valid_mcqs or valid_shorts):
        logger.info(
            "Completing missing questions: missing_mcqs=%s, missing_short_questions=%s.",
            missing_mcqs,
            missing_shorts,
        )
        existing_texts = [q["question"] for q in valid_mcqs] + [q["question"] for q in valid_shorts]
        if isinstance(long_q, dict) and isinstance(long_q.get("question"), str):
            existing_texts.append(long_q["question"])
        extra = await _complete_missing_questions(
            client,
            system=system,
            user=user,
            missing_mcqs=missing_mcqs,
            missing_shorts=missing_shorts,
            existing_questions=existing_texts,
            allowed_chunk_ids=allowed_chunk_ids,
            language=language,
            response_format=missing_response_format,
        )
        if missing_mcqs > 0:
            valid_mcqs.extend(
                _filter_valid_items(extra["mcqs"], MCQ, allowed_chunk_ids, seen_questions)
            )
            valid_mcqs = valid_mcqs[:expected_mcq_count]
        if missing_shorts > 0:
            valid_shorts.extend(
                _filter_valid_items(
                    extra["short_questions"], ShortQuestion, allowed_chunk_ids, seen_questions
                )
            )
            valid_shorts = valid_shorts[:SHORT_QUESTION_COUNT]

    data["mcqs"] = valid_mcqs
    data["short_questions"] = valid_shorts
    return data


# ---------------------------------------------------------
# Structured assessment generation
# ---------------------------------------------------------

async def generate_structured_assessment(
    system: str,
    user: str,
    *,
    expected_mcq_count: int = MIN_MCQ_COUNT,
    max_attempts: int = DEFAULT_GENERATION_ATTEMPTS,
    allowed_chunk_ids: set[str] | None = None,
    language: str = "en",
) -> GeneratedAssessment:
    """Generate and validate a structured assessment.

    Retries only incomplete or invalid model output.
    OpenAI API failures are reported separately.
    """

    from openai import OpenAIError

    if not MIN_MCQ_COUNT <= expected_mcq_count <= MAX_MCQ_COUNT:
        raise HTTPException(
            status_code=422,
            detail=(
                f"MCQ count must be between "
                f"{MIN_MCQ_COUNT} and {MAX_MCQ_COUNT}."
            ),
        )

    if max_attempts < 1:
        raise ValueError("max_attempts must be at least 1.")

    client = get_llm_client()
    assessment_model, missing_model = _build_output_models(allowed_chunk_ids)

    last_error: Exception | None = None

    for attempt in range(1, max_attempts + 1):

        messages = [
            {
                "role": "system",
                "content": system,
            },
            {
                "role": "user",
                "content": user,
            },
        ]

        # Give the model feedback when its previous output was invalid.
        if last_error is not None:
            citation_note = (
                " Every single MCQ, short question, and long question MUST have a non-empty "
                "source_chunk_ids list containing ONLY exact UUID strings from allowed_chunk_ids: "
                f"{sorted(allowed_chunk_ids)}."
                if allowed_chunk_ids is not None
                else ""
            )
            messages.extend(
                [
                    {
                        "role": "assistant",
                        "content": (
                            "The previous assessment response "
                            "did not satisfy the required validation rules."
                        ),
                    },
                    {
                        "role": "user",
                        "content": (
                            "Generate the complete assessment again. "
                            f"You MUST return exactly {expected_mcq_count} "
                            f"MCQs, exactly {SHORT_QUESTION_COUNT} short-answer questions, "
                            "and exactly 1 long-answer question. "
                            "Do not omit any questions. "
                            f"{_retry_language_note(language)}"
                            f"{citation_note} "
                            f"Previous validation error: {str(last_error)}"
                        ),
                    },
                ]
            )

        logger.info(
            "Starting assessment generation attempt %s/%s. "
            "Expected MCQs: %s",
            attempt,
            max_attempts,
            expected_mcq_count,
        )

        # -------------------------------------------------
        # Call OpenAI
        # -------------------------------------------------

        try:
            response = await client.beta.chat.completions.parse(
                model=get_settings().openai_chat_model,
                messages=messages,
                response_format=assessment_model,
                temperature=0.2,
                max_completion_tokens=MAX_COMPLETION_TOKENS,
            )

        except OpenAIError as exc:
            logger.exception(
                "OpenAI assessment generation request failed."
            )

            raise HTTPException(
                status_code=503,
                detail="OpenAI assessment generation request failed.",
            ) from exc

        # -------------------------------------------------
        # Validate returned response
        # -------------------------------------------------

        try:
            if not response.choices:
                raise ValueError(
                    "OpenAI returned no assessment choices."
                )

            choice = response.choices[0]
            message = choice.message

            if message.refusal:
                raise ValueError(
                    "The AI model refused to generate the assessment."
                )

            if choice.finish_reason == "length":
                raise ValueError(
                    "The AI response was truncated because it reached "
                    "the completion token limit."
                )

            if choice.finish_reason == "content_filter":
                raise ValueError(
                    "The AI response was blocked by the content filter."
                )

            if message.parsed is None:
                raise ValueError(
                    "OpenAI returned no structured assessment."
                )

            parsed = message.parsed

            if hasattr(parsed, "model_dump"):
                data = parsed.model_dump()
            elif isinstance(parsed, dict):
                data = parsed
            else:
                raise ValueError(
                    "OpenAI returned an unsupported structured response."
                )

            # Deterministically trim excess questions and regenerate any missing ones.
            data = await _reconcile_assessment_counts(
                client,
                data,
                system=system,
                user=user,
                expected_mcq_count=expected_mcq_count,
                allowed_chunk_ids=allowed_chunk_ids,
                language=language,
                missing_response_format=missing_model,
            )

            # Check the exact requested counts first.
            validate_expected_mcq_count(
                data,
                expected_mcq_count,
            )
            validate_expected_short_count(
                data,
                SHORT_QUESTION_COUNT,
            )

            # Validate all assessment fields, duplicates, and grounded citations.
            assessment = GeneratedAssessment.model_validate(data)
            validate_assessment(
                assessment,
                expected_mcq_count,
                allowed_chunk_ids,
            )

            logger.info(
                "Assessment generated successfully. "
                "MCQs=%s, short_questions=%s, attempt=%s",
                len(assessment.mcqs),
                len(assessment.short_questions),
                attempt,
            )

            return assessment

        except ValidationError as exc:
            last_error = exc

            feedback = format_validation_error(exc)

            logger.warning(
                "Assessment validation failed on attempt %s/%s: %s",
                attempt,
                max_attempts,
                feedback,
            )

        except ValueError as exc:
            last_error = exc

            logger.warning(
                "Assessment output incomplete on attempt %s/%s: %s",
                attempt,
                max_attempts,
                str(exc),
            )

    # -----------------------------------------------------
    # All attempts failed
    # -----------------------------------------------------

    logger.error(
        "Assessment generation failed after %s attempts. "
        "Last error: %s",
        max_attempts,
        str(last_error),
    )

    raise HTTPException(
        status_code=503,
        detail=(
            "AI question generation returned an invalid or "
            "incomplete assessment after multiple attempts."
        ),
    ) from last_error
