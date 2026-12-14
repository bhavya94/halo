"""The email job's writer: one checked email for every order the draw can make, in one style, asked of a writer model
behind an OpenAI-compatible endpoint and appended to a JSONL resumed by order."""

import asyncio
import json
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from openai import AsyncOpenAI

from halo.data.mark_reading.email_task import (
    EMAIL_REQUESTS,
    EmailStyle,
    all_orders,
    check_email,
    email_request,
    order_of,
)
from halo.data.mark_reading.items import read_rows
from halo.data.mark_reading.rules import Order
from halo.inference.openai_client import REQUEST_TIMEOUT_SECONDS, generate_openai_response


async def _write(
    order: Order,
    *,
    style: EmailStyle,
    client: AsyncOpenAI,
    model: str,
    temperature: float,
    max_tokens: int,
    tries: int,
    extra_body: Mapping[str, Any] | None,
    request_timeout: float,
) -> tuple[str | None, int, str]:
    """The first of up to ``tries`` emails that passes :func:`check_email`, each try under its own sampling seed; the
    tries used; and the last refusal's reason. A failed request counts as a try."""
    request = email_request(order, style)
    reason = ""
    for attempt in range(tries):
        try:
            response = await generate_openai_response(
                model,
                request,
                client=client,
                temperature=temperature,
                max_tokens=max_tokens,
                seed=attempt,
                extra_body=extra_body,
                request_timeout=request_timeout,
            )
        except Exception as error:
            reason = f"request failed: {error}"
            continue
        email = (response.answer or "").strip()
        reason = check_email(email, order) or ""
        if not reason:
            return email, attempt + 1, ""
    return None, tries, reason


async def write_order_emails(
    output_path: Path,
    *,
    style: EmailStyle,
    client: AsyncOpenAI,
    model: str,
    temperature: float,
    max_tokens: int,
    tries: int,
    max_workers: int,
    extra_body: Mapping[str, Any] | None = None,
    request_timeout: float = REQUEST_TIMEOUT_SECONDS,
) -> str:
    """Ask ``model`` an email in ``style`` for each order :func:`all_orders` lists that ``output_path`` lacks, appending
    each one that passes the check as it arrives. Returns a summary naming a few refused orders, which a rerun asks again.
    Raises when the file holds emails of another writer or of another request."""
    stored = read_rows(output_path) if output_path.exists() else []
    if {(record["model"], record.get("request")) for record in stored} - {(model, EMAIL_REQUESTS[style])}:
        raise ValueError(f"{output_path} holds emails of another writer or another request; write to a new file")
    done = {order_of(record) for record in stored}
    due = [order for order in all_orders() if order not in done]
    semaphore = asyncio.Semaphore(max_workers)
    sampling = {"temperature": temperature, "max_tokens": max_tokens, "extra_body": extra_body}

    async def write(order: Order):
        async with semaphore:
            return order, await _write(
                order,
                style=style,
                client=client,
                model=model,
                temperature=temperature,
                max_tokens=max_tokens,
                tries=tries,
                extra_body=extra_body,
                request_timeout=request_timeout,
            )

    written, refused = 0, []
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("a", encoding="utf-8") as out:
        for result in asyncio.as_completed([write(order) for order in due]):
            order, (email, used, reason) = await result
            if email is None:
                refused.append((order, reason))
                continue
            record = {
                "sender": order.sender,
                "size": order.size,
                "color": order.color,
                "weight_kg": order.weight_kg,
                "email": email,
                "model": model,
                "request": EMAIL_REQUESTS[style],
                "sampling": sampling,
                "tries": used,
            }
            out.write(json.dumps(record) + "\n")
            out.flush()
            written += 1
    lines = [
        f"{len(done) + written} of {len(all_orders())} orders hold a checked email in {output_path}: {written} "
        f"written now, {len(refused)} refused after {tries} tries."
    ]
    lines += [f"  refused {order}: {reason}" for order, reason in refused[:5]]
    if refused:
        lines.append("Rerun the same command to ask the refused orders again.")
    return "\n".join(lines)
