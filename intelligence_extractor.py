"""
Intelligence extraction from conversation text.
Extracts UPI IDs, phone numbers, URLs, emails, bank accounts, and crypto addresses.
"""
import re
from typing import Dict, List
from models import ExtractedData


class IntelligenceExtractor:
    """Extract actionable intelligence from text."""
    
    # Regex patterns for extraction
    UPI_PATTERN = r'\b[\w\.-]+@(?:paytm|ybl|okaxis|oksbi|okhdfcbank|okicici|axl|ibl|phonepe|googlepay|gpay)\b'
    PHONE_PATTERN = r'\+?91[-\s]?\d{10}|\b\d{10}\b'
    BANK_ACCOUNT_PATTERN = r'\b\d{9,18}\b'
    EMAIL_PATTERN = r'\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b'
    URL_PATTERN = r'https?://[^\s]+|www\.[^\s]+|bit\.ly/[^\s]+|tinyurl\.com/[^\s]+'
    CRYPTO_PATTERN = r'\b(?:bc1|[13])[a-zA-Z0-9]{25,39}\b'
    
    def extract(self, text: str, existing_data: ExtractedData = None) -> ExtractedData:
        """
        Extract intelligence from text.
        
        Args:
            text: Text to extract from
            existing_data: Existing extracted data to merge with
            
        Returns:
            ExtractedData with all extracted intelligence
        """
        if existing_data is None:
            existing_data = ExtractedData()
        
        # Extract each type
        upi_ids = self._extract_pattern(text, self.UPI_PATTERN)
        phones = self._extract_pattern(text, self.PHONE_PATTERN)
        emails = self._extract_pattern(text, self.EMAIL_PATTERN)
        urls = self._extract_pattern(text, self.URL_PATTERN)
        bank_accounts = self._extract_pattern(text, self.BANK_ACCOUNT_PATTERN)
        crypto = self._extract_pattern(text, self.CRYPTO_PATTERN)
        
        # Filter phone numbers (remove bank accounts that look like phones)
        phones = self._filter_phone_numbers(phones)
        
        # Filter bank accounts (remove phones)
        bank_accounts = [acc for acc in bank_accounts if len(acc) > 10]
        
        # Merge with existing data (avoid duplicates)
        existing_data.upiIds = list(set(existing_data.upiIds + upi_ids))
        existing_data.phoneNumbers = list(set(existing_data.phoneNumbers + phones))
        existing_data.emails = list(set(existing_data.emails + emails))
        existing_data.suspiciousLinks = list(set(existing_data.suspiciousLinks + urls))
        existing_data.bankAccounts = list(set(existing_data.bankAccounts + bank_accounts))
        existing_data.cryptoAddresses = list(set(existing_data.cryptoAddresses + crypto))
        
        return existing_data
    
    def _extract_pattern(self, text: str, pattern: str) -> List[str]:
        """Extract all matches for a regex pattern."""
        matches = re.findall(pattern, text, re.IGNORECASE)
        return [match.strip() for match in matches if match.strip()]
    
    def _filter_phone_numbers(self, phones: List[str]) -> List[str]:
        """Filter and normalize phone numbers."""
        filtered = []
        for phone in phones:
            # Remove spaces and dashes
            clean = re.sub(r'[-\s]', '', phone)
            
            # Remove +91 prefix if present
            if clean.startswith('+91'):
                clean = clean[3:]
            elif clean.startswith('91') and len(clean) == 12:
                clean = clean[2:]
            
            # Must be exactly 10 digits
            if len(clean) == 10 and clean.isdigit():
                # Must start with 6-9 (valid Indian mobile)
                if clean[0] in '6789':
                    filtered.append(clean)
        
        return filtered
    
    def assess_quality(self, data: ExtractedData) -> str:
        """
        Assess the quality of extracted intelligence.
        
        Returns:
            'high', 'medium', or 'low'
        """
        score = 0
        
        if len(data.upiIds) > 0:
            score += 30
        if len(data.phoneNumbers) > 0:
            score += 25
        if len(data.suspiciousLinks) > 0:
            score += 20
        if len(data.bankAccounts) > 0:
            score += 15
        if len(data.emails) > 0:
            score += 10
        
        if score >= 50:
            return "high"
        elif score >= 25:
            return "medium"
        else:
            return "low"
