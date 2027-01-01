"""Narrow English disclosure-request policy, independent of the SMS classifier."""

import re
import unicodedata

REQUEST = re.compile(
    r"\b(?:send|share|give|provide|text|email|submit|enter|reply|forward|confirm|verify)"
    r"(?:\s+(?:me|us|with|to|your|the|my|full|all|please|our|via|sms|back|now|a|copy|of)){0,7}"
    r"\s+(?:(?:(?:credit|debit|bank)\s*)?card\s*(?:information|info|details?|numbers?|no|pin|cvv|security code)"
    r"|(?:bank|banking|online banking)\s+(?:login|password|credentials|details|account details)"
    r"|(?:one[ -]time\s+(?:password|passcode|code)|otp|cvv|cvc|pin|password))\b"
)
WARNING = re.compile(
    r"\b(?:never|not|don't|dont|won't|avoid|refuse|shouldn't|cannot|can't|scammers?|fraudsters?|beware)\b"
)


def asks_for_secrets(text: str) -> bool:
    value = unicodedata.normalize("NFKC", text).casefold().replace("\u2019", "'")
    for clause in re.split(r"[.!?;\n]|\bbut\b", value):
        clause = re.sub(r"[:,]+", " ", clause)
        for match in REQUEST.finditer(clause):
            before = clause[: match.start()]
            if WARNING.search(before) or re.search(
                r"\b(?:i|we|will|can you help me|did you|how do i)\s+$", before
            ):
                continue
            return True
    return False
