"""Optional, single-turn consultation. The only outbound text is the approved question."""

import getpass
import hashlib
import http.client
import warnings
import json
import sys
import urllib.error
import urllib.parse
import urllib.request


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def validate(team, endpoint, model, budget):
    parsed = urllib.parse.urlsplit(endpoint)
    if (parsed.scheme != "https" or not parsed.hostname or parsed.username is not None
            or parsed.password is not None or parsed.query or parsed.fragment
            or not parsed.path.endswith("/chat/completions")):
        raise ValueError("supply an HTTPS chat completions URL without credentials, query or fragment")
    if not model or not model.strip() or len(model) > 100:
        raise ValueError("supply the exact model identifier")
    if len(team["helpers"]) > budget:
        raise ValueError("the plan exceeds the explicit call budget")
    seen = set()
    for row in team["helpers"]:
        if row["role"] not in ("proof", "map", "falsification") or row["paths"] or row["depends"]:
            raise ValueError("consultation accepts independent, read-only questions only")
        key = " ".join(row["question"].split()).casefold()
        if key in seen:
            raise ValueError("duplicate question")
        seen.add(key)


def provenance(endpoint, reviewed_digest, actual_digest):
    if not reviewed_digest or reviewed_digest != actual_digest:
        raise ValueError("supply --reviewed-digest from plan mode and review any changed question")
    return dict(host=urllib.parse.urlsplit(endpoint).hostname,
                endpoint_sha256=hashlib.sha256(endpoint.encode("utf8")).hexdigest())


def read_key(endpoint):
    if not sys.stdin.isatty():
        raise ValueError("use an interactive terminal for the API key")
    host = urllib.parse.urlsplit(endpoint).netloc
    with warnings.catch_warnings():
        warnings.simplefilter("error", getpass.GetPassWarning)
        try:
            key = getpass.getpass(f"API key for {host}: ")
        except (getpass.GetPassWarning, EOFError) as exc:
            raise ValueError("a hidden key prompt is unavailable") from exc
    if not key or not key.isascii() or not key.isprintable() or any(c.isspace() for c in key):
        raise ValueError("invalid API key")
    return key


def ask(row, endpoint, model, key, tokens):
    # A transport result cannot discharge a proof or unblock a dependent brief.
    payload = dict(model=model, max_tokens=tokens,
                   messages=[dict(role="user", content=row["question"])])
    request = urllib.request.Request(endpoint, data=json.dumps(payload).encode("utf8"), headers={
        "Authorization": "Bearer " + key, "Content-Type": "application/json"})
    try:
        with urllib.request.build_opener(NoRedirect).open(request, timeout=240) as response:
            data = json.loads(response.read(2_000_000))
        choice = data["choices"][0]
        answer = choice["message"]["content"]
        if not isinstance(answer, str) or not answer.strip():
            raise ValueError
        reported = data.get("model")
        reason = choice.get("finish_reason")
        def label(value):
            if not isinstance(value, str):
                return None
            return "".join(c for c in value.replace(key, "[redacted]")[:128] if c.isprintable())

        return dict(ok=reported == model and reason == "stop",
                    reported_model=label(reported), finish_reason=label(reason),
                    model_match=reported == model, finished=reason == "stop",
                    unverified_answer=answer.replace(key, "[redacted]"))
    except urllib.error.HTTPError as exc:
        return dict(ok=False, reason=f"HTTP {exc.code}")
    except (OSError, http.client.HTTPException, KeyError, AttributeError, IndexError, TypeError, ValueError, RecursionError) as exc:
        return dict(ok=False, reason=type(exc).__name__)
