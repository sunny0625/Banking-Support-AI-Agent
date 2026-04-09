import re

class PIIMasker:
    # PAN card: AAAAA0000A format
    PAN_RE = re.compile(r'\b[A-Z]{5}[0-9]{4}[A-Z]\b')
    # Aadhaar: 12 digits (with or without spaces)
    AADHAAR_RE = re.compile(r'\b[2-9]{1}[0-9]{3}\s?[0-9]{4}\s?[0-9]{4}\b')
    # Account numbers: 9-18 digits
    ACCOUNT_RE = re.compile(r'\b[0-9]{9,18}\b')
    # Indian mobile: 10 digits starting with 6-9
    MOBILE_RE = re.compile(r'\b[6-9][0-9]{9}\b')
    # Email
    EMAIL_RE = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b')
    # IFSC code
    IFSC_RE = re.compile(r'\b[A-Z]{4}0[A-Z0-9]{6}\b')
    # CVV: 3-4 digits after "cvv" keyword
    CVV_RE = re.compile(r'(?i)cvv[:\s]*[0-9]{3,4}')

    def mask_text(self, text: str) -> str:
        """Mask all PII in a string before sending to LLM."""
        text = self.PAN_RE.sub(lambda m: m.group()[:2] + '***' + m.group()[-1], text)
        text = self.AADHAAR_RE.sub('XXXX-XXXX-XXXX', text)
        text = self.ACCOUNT_RE.sub(lambda m: 'X' * (len(m.group()) - 4) + m.group()[-4:], text)
        text = self.MOBILE_RE.sub(lambda m: m.group()[:2] + '****' + m.group()[-4:], text)
        text = self.EMAIL_RE.sub(lambda m: m.group()[0] + '***@***.com', text)
        text = self.IFSC_RE.sub(lambda m: m.group()[:4] + '0XXXX', text)
        text = self.CVV_RE.sub('CVV: ***', text)
        return text

    def extract_account_hint(self, text: str) -> str | None:
        """Extract last 4 digits of account number for lookup."""
        match = self.ACCOUNT_RE.search(text)
        return match.group()[-4:] if match else None

    def extract_mobile_hint(self, text: str) -> str | None:
        """Extract last 4 digits of mobile for OTP routing."""
        match = self.MOBILE_RE.search(text)
        return match.group()[-4:] if match else None

pii_masker = PIIMasker()