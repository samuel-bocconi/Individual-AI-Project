"""Check printed numerical evidence, leaving meaning and population to independent review."""
import re
from decimal import Decimal, InvalidOperation, localcontext

TOKEN = r"[-+]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:[eE][-+]?\d+)?"
NUMBER = re.compile(rf"(?<![\w.])({TOKEN})\s*(%?)(?!\w)")
METRIC = re.compile(rf"^([^=:\n]+?)\s*[=:]\s*({TOKEN})\s*(%?)\s*$")
REFERENCE = re.compile(r"step-\d+\.(?:py|stdout|stderr)")


def quantities(text):
    text = re.sub(r"(?m)^(\s*)\d+[.)]\s+", r"\1", text)
    return [(v.replace(",", ""), u) for v, u in NUMBER.findall(REFERENCE.sub("", text))]


def supported(claimed, printed):
    value, unit = claimed
    actual, actual_unit = printed
    if unit != actual_unit:
        return False
    try:
        expected = Decimal(value)
        with localcontext() as ctx:
            ctx.prec = max(50, len(actual) + len(value))
            return Decimal(actual.replace(",", "")).quantize(expected) == expected
    except InvalidOperation:
        return False


def check_claims(action, run):
    registered = set()
    for claim in action["claims"]:
        values = quantities(claim["statement"])
        lines = (run / claim["output"]).read_text(errors="replace").splitlines()
        quote = claim.get("evidence_line", "").strip()
        printed_text = "\n".join(lines)
        if not values and not quote:
            continue
        if not quote or quote not in printed_text:
            raise ValueError("evidence_line must quote an exact excerpt from the cited stdout.")
        printed = quantities(quote)
        if not values:
            registered.update((Decimal(v), u) for v,u in printed)
            continue
        if not all(any(supported(value, actual) for actual in printed) for value in values):
            raise ValueError("Claim value or percent unit differs from its referenced evidence excerpt.")
        registered.update((Decimal(v), u) for v,u in values)
    for value, unit in quantities(action["report"]):
        if (Decimal(value), unit) not in registered:
            raise ValueError(f"Report quantity {value}{unit} needs a supported claim at the same precision.")
