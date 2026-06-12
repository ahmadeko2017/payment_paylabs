# -*- coding: utf-8 -*-
"""
Paylabs API Signature Utility (External Service Mode Only)

Delegates all RSA-SHA256 signature generation and verification
to the external Signature Helper Microservice.
"""

import hashlib
import base64
import json
import logging
import requests

_logger = logging.getLogger(__name__)

def generate_signature(body_dict, endpoint, path, timestamp, private_key_pem, signature_service_url):
    """
    Generates an RSA-SHA256 Digital Signature for Paylabs API requests via the external microservice.

    :param body_dict: dict  — request body as Python dict
    :param endpoint:  str   — API endpoint prefix e.g. '/payment/v2.3'
    :param path:      str   — API path e.g. '/qris/create'
    :param timestamp: str   — ISO8601 timestamp e.g. '2024-01-01T12:00:00.000+07:00'
    :param private_key_pem: str — RSA private key in PEM format
    :param signature_service_url: str — External signature service URL
    :return: str — Base64-encoded signature
    """
    if not signature_service_url:
        raise ValueError("Signature Service URL is required but not configured.")

    # Step 1: Minify JSON body (compact separators)
    body_str = json.dumps(body_dict, separators=(',', ':'), ensure_ascii=False)
    _logger.info("Paylabs minified body: %s", body_str)

    # Step 2: SHA256 hex digest of minified body
    sha_json = hashlib.sha256(body_str.encode('utf-8')).hexdigest()
    _logger.info("Paylabs body SHA256: %s", sha_json)

    # Step 3: Construct string to sign
    string_to_sign = f"POST:{endpoint}{path}:{sha_json}:{timestamp}"
    _logger.info("Paylabs stringToSign: %s", string_to_sign)

    try:
        url = f"{signature_service_url.rstrip('/')}/sign"
        resp = requests.post(url, json={
            'string_to_sign': string_to_sign,
            'private_key': private_key_pem
        }, timeout=10)
        resp.raise_for_status()
        res_data = resp.json()
        return res_data.get('signature')
    except Exception as e:
        _logger.exception("Failed to generate signature via external service: %s", e)
        raise RuntimeError(f"Signature service failure: {e}")


def verify_signature(body_str, path, timestamp, signature_b64, public_key_pem, signature_service_url):
    """
    Verifies the Signature from webhooks sent by Paylabs via the external microservice.

    :param body_str:       str — raw request body as string
    :param path:           str — full endpoint path used in webhook
    :param timestamp:      str — X-TIMESTAMP from webhook header
    :param signature_b64:  str — Base64 signature from X-SIGNATURE header
    :param public_key_pem: str — Paylabs RSA public key in PEM format
    :param signature_service_url: str — External signature service URL
    :return: bool — True if signature is valid
    """
    if not signature_service_url:
        _logger.error("Signature Service URL is not configured. Webhook verification skipped.")
        return False

    try:
        # 1. Timestamp Tolerance Check (Replay Attack Prevention)
        # Timestamp format: 2024-01-01T12:00:00.000+07:00
        from datetime import datetime, timezone
        from dateutil.parser import isoparse
        
        incoming_time = isoparse(timestamp)
        now = datetime.now(timezone.utc)
        
        # Allow max 5 minutes (300 seconds) tolerance for clock drift / delay
        diff_seconds = abs((now - incoming_time).total_seconds())
        if diff_seconds > 300:
            _logger.warning("Paylabs webhook rejected: Timestamp out of tolerance (%s seconds diff)", diff_seconds)
            return False

        # 2. RSA-SHA256 Signature Verification via Microservice
        sha_json = hashlib.sha256(body_str.encode('utf-8')).hexdigest()
        string_to_sign = f"POST:{path}:{sha_json}:{timestamp}"

        url = f"{signature_service_url.rstrip('/')}/verify"
        resp = requests.post(url, json={
            'string_to_sign': string_to_sign,
            'signature': signature_b64,
            'public_key': public_key_pem
        }, timeout=10)
        resp.raise_for_status()
        res_data = resp.json()
        return res_data.get('valid', False)
    except Exception as e:
        _logger.exception("Failed to verify signature via external service: %s", e)
        return False
