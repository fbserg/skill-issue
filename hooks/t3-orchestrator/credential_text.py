"""Recognize credential-shaped text in the T3 ledger."""

import json
import re

BOUNDARY = r"(?<![\w./\\-])"
PREFIXED = (
    r"(?:sk-(?:proj-|ant-)?[A-Za-z0-9_-]{8,}|ak-[A-Za-z0-9_-]{8,}|"
    r"gh[pousr]_[A-Za-z0-9]{12,}|github_pat_[A-Za-z0-9_]{12,}|"
    r"(?:AKIA|ASIA)[A-Z0-9]{16})(?![\w/\\-]|\.\w)"
)
SECRET_NAME = r"(?i:(?:[\w.-]*[_.-])?(?:secret|token|password|key)|apikey)|\w+(?:Secret|Token|Password|Key)"
METADATA_NAME = r"(?i:(?:[\w.-]*[_.-])?(?:signature|path)|cwd)|\w+(?:Signature|Path)"
METADATA = re.compile(METADATA_NAME, re.ASCII)
CREDENTIAL = re.compile(rf"{SECRET_NAME}|(?i:authorization)", re.ASCII)
PATH_START = re.compile(r"^(?:~?/|\.{1,2}/|[A-Za-z]:[/\\]|\\\\)")
JSON_STRING = r'"[^"\\\r\n]*(?:\\[^\r\n][^"\\\r\n]*)*"'
VALUE = rf"{JSON_STRING}|'[^'\r\n]*'|[^\s\"'`,;}}\[\]]+"
AUTH_PARAMETER = rf"[\w-]+[ \t]*=[ \t]*(?:{VALUE})"
PEM_TYPE = r"(?:[A-Z0-9]+ )*PRIVATE KEY"
MATCHES = re.compile(
    rf"(?:(?P<field>{JSON_STRING})[ \t]*[:=][ \t]*)?(?P<string>{JSON_STRING})|"
    rf"(?P<header>{BOUNDARY}(?i:authorization)[ \t]*[:=][ \t]*"
    r"(?:(?i:bearer|basic|token|negotiate|apikey|digest|aws4-hmac-sha256)[ \t]+)?)"
    rf"(?P<authorization>{AUTH_PARAMETER}(?:[ \t]*,[ \t]*{AUTH_PARAMETER})*|{VALUE})|"
    rf"(?P<label>{BOUNDARY}(?:(?P<name>{SECRET_NAME}|{METADATA_NAME})[ \t]*[:=][ \t]*|(?i:bearer)[ \t]+))"
    rf"(?P<value>{VALUE})|"
    rf"-----BEGIN (?P<pem_type>{PEM_TYPE})-----(?s:.*?)-----END (?P=pem_type)-----|"
    rf"{BOUNDARY}{PREFIXED}",
    re.ASCII,
)


def redact(text: str) -> str:
    def mask(value: str) -> str:
        if not value or PATH_START.match(value):
            return value
        return "[REDACTED]"

    def replace(match: re.Match) -> str:
        if token := match["string"]:
            # Check the field name before scanning its value for credentials in prose.
            field = decode_string(match["field"]) if match["field"] else ""
            if METADATA.fullmatch(field):
                return match[0]
            value = decode_string(token)
            masked = mask(value) if CREDENTIAL.fullmatch(field) else redact(value)
            return match[0][:-len(token)] + json.dumps(masked) if masked != value else match[0]
        if label := match["label"] or match["header"]:
            if match["name"] and METADATA.fullmatch(match["name"]):
                return match[0]
            value = match["value"] or match["authorization"]
            if value[0] in "\"'":
                return label + value[0] + mask(value[1:-1]) + value[-1]
            return label + mask(value)
        return mask(match[0])

    return MATCHES.sub(replace, text)


def decode_string(token: str) -> str:
    if "\\" in token:
        try:
            return json.loads(token)
        except json.JSONDecodeError:
            pass
    return token[1:-1]
