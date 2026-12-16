"""Check that the Token Exchange request example in IETF-OCM.md verifies."""

import base64
import hashlib
from pathlib import Path
import re
import unittest

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.serialization import load_pem_public_key


ROOT = Path(__file__).resolve().parents[1]

# test-key-ed25519, RFC 9421 Appendix B.1.4.
TEST_KEY = b"""-----BEGIN PUBLIC KEY-----
MCowBQYDK2VwAyEAJrQLj5P/89iXES9+vFgrIy29clF9CC/oPPsw3c5D0bs=
-----END PUBLIC KEY-----
"""

TARGET_URI = "https://cloud.example.org/ocm/token"


def example():
    draft = (ROOT / "IETF-OCM.md").read_text()
    blocks = re.findall(
        r'<sourcecode type="http" anchor="token-exchange-request-example">'
        r'\n(.*?)\n</sourcecode>', draft, re.S)
    if len(blocks) != 1:
        raise ValueError("expected one token-exchange-request-example block")
    header, text = blocks[0].split("\n\n", 1)
    assert header == "NOTE: '\\' line wrapping per RFC 8792"
    # RFC 8792 single-backslash unfolding.
    text = re.sub(r"\\\n *", "", text)
    head, body = text.split("\n\n", 1)
    request_line, *fields = head.split("\n")
    headers = dict(field.split(": ", 1) for field in fields)
    return request_line, headers, body.encode()


class TokenExchangeExample(unittest.TestCase):
    def setUp(self):
        self.request_line, self.headers, self.body = example()

    def test_content_fields_match_body(self):
        self.assertEqual(int(self.headers["Content-Length"]), len(self.body))
        digest = base64.b64encode(hashlib.sha256(self.body).digest()).decode()
        computed = f"sha-256=:{digest}:"
        draft = self.headers["Content-Digest"]
        if computed != draft:
            print(f"\nContent-Digest mismatch:\n"
                  f"  draft:    {draft}\n"
                  f"  computed: {computed}\n"
                  f"  body:     {self.body!r}")
        self.assertEqual(draft, computed)

    def test_refresh_token_form(self):
        from urllib.parse import parse_qsl

        self.assertEqual(self.request_line.split()[0], "POST")
        self.assertEqual(self.headers["Content-Type"],
                         "application/x-www-form-urlencoded")
        fields = parse_qsl(self.body.decode("ascii"), keep_blank_values=True,
                           strict_parsing=True)
        self.assertCountEqual(fields, [
            ("grant_type", "refresh_token"),
            ("client_id", "receiver.example.org"),
            ("refresh_token", "my_shared_secret"),
        ])

    def test_signature_verifies_with_rfc9421_test_key(self):
        method, path, _ = self.request_line.split(" ")
        self.assertEqual(f"https://{self.headers['Host']}{path}", TARGET_URI)
        label, params = self.headers["Signature-Input"].split("=", 1)
        sig_label, sig = re.fullmatch(
            r"(\w+)=:([A-Za-z0-9+/=]+):", self.headers["Signature"]).groups()
        self.assertEqual(label, sig_label)
        base = "\n".join([
            f'"@method": {method}',
            f'"@target-uri": {TARGET_URI}',
            f'"content-digest": {self.headers["Content-Digest"]}',
            f'"content-length": {self.headers["Content-Length"]}',
            f'"@signature-params": {params}',
        ])
        key = load_pem_public_key(TEST_KEY)
        try:
            key.verify(base64.b64decode(sig), base.encode())
        except InvalidSignature:
            print(f"\nSignature verification failed.\n"
                  f"Signature base (sign this with the test-key-ed25519\n"
                  f"private key and update the draft's Signature field):\n"
                  f"-----\n{base}\n-----\n"
                  f"Draft Signature-Input: {label}={params}\n"
                  f"Draft signature ({sig_label}, base64): {sig}")
            self.fail("example signature does not verify")


if __name__ == "__main__":
    unittest.main()
