"""Zero-trust security helpers: encryption, audit, multi-stat anomaly detection (incl. skew/kurtosis/velocity/residual/autocorr/series entropy/rolling vol/Gini/JB), expanded redaction, validation, rate limiting (v107)."""
import hashlib
import hmac
import json
import re
from typing import Dict, Any, List
from cryptography.fernet import Fernet
import os
import statistics
import math
import random
from collections import defaultdict
import time
import numpy as np

def get_fernet() -> Fernet:
    key = os.environ.get("ENCRYPTION_KEY")
    if not key:
        key = Fernet.generate_key().decode()
    return Fernet(key.encode() if isinstance(key, str) else key)

def encrypt_data(data: str) -> str:
    return get_fernet().encrypt(data.encode()).decode()

def decrypt_data(token: str) -> str:
    return get_fernet().decrypt(token.encode()).decode()

class AuditLog:
    def __init__(self, hmac_key: str = None):
        self.chain: List[str] = []
        self.hmac_key = (hmac_key or os.environ.get("AUDIT_HMAC_KEY") or "demo-only-key").encode()

    def log(self, event: Dict[str, Any]) -> str:
        payload = json.dumps(event, sort_keys=True, separators=(',', ':'))
        prev = self.chain[-1] if self.chain else "genesis"
        to_hash = f"{prev}:{payload}".encode()
        digest = hmac.new(self.hmac_key, to_hash, hashlib.sha256).hexdigest()
        self.chain.append(digest)
        return digest

    def merkle_root(self) -> str:
        if not self.chain:
            return "empty"
        leaves = self.chain[:]
        while len(leaves) > 1:
            next_level = []
            for i in range(0, len(leaves), 2):
                left = leaves[i]
                right = leaves[i+1] if i+1 < len(leaves) else left
                combined = hashlib.sha256(f"{left}{right}".encode()).hexdigest()
                next_level.append(combined)
            leaves = next_level
        return leaves[0]

class RateLimiter:
    def __init__(self, max_calls: int = 50, window_sec: int = 60):
        self.max_calls = max_calls
        self.window_sec = window_sec
        self.calls: Dict[str, List[float]] = defaultdict(list)

    def allow(self, key: str) -> bool:
        now = time.time()
        self.calls[key] = [t for t in self.calls[key] if now - t < self.window_sec]
        if len(self.calls[key]) >= self.max_calls:
            return False
        self.calls[key].append(now)
        return True

def detect_anomaly(values: List[float], threshold: float = 2.5, min_samples: int = 5) -> bool:
    if len(values) < min_samples:
        return False
    arr = np.array(values)
    mean = np.mean(arr)
    std = np.std(arr)
    if std == 0:
        return False
    z = abs(values[-1] - mean) / std
    mad = np.median(np.abs(arr - np.median(arr)))
    mad_z = abs(values[-1] - np.median(arr)) / (1.4826 * mad + 1e-10)
    q1, q3 = np.percentile(arr, [25, 75])
    iqr = q3 - q1
    iqr_out = values[-1] < (q1 - 1.5 * iqr) or values[-1] > (q3 + 1.5 * iqr)
    skew = abs(float(np.mean((arr - mean)**3) / (std**3 + 1e-10)))
    kurt = abs(float(np.mean((arr - mean)**4) / (std**4 + 1e-10)) - 3)
    velocity = abs(values[-1] - values[-2]) / (abs(values[-2]) + 1e-10) if len(values) > 1 else 0
    residual = abs(values[-1] - np.mean(arr[:-1])) / (std + 1e-10) if len(arr) > 1 else 0
    autocorr = abs(np.corrcoef(arr[:-1], arr[1:])[0,1]) if len(arr) > 2 else 0
    hist, _ = np.histogram(arr, bins=min(5, len(arr)))
    hist = hist / np.sum(hist) + 1e-10
    series_ent = -np.sum(hist * np.log2(hist))
    if len(arr) >= 3:
        rolling_vol = np.std(arr[-3:])
    else:
        rolling_vol = std
    # Gini proxy for inequality/dispersion
    sorted_arr = np.sort(arr)
    n = len(sorted_arr)
    gini = (2 * np.sum(np.arange(1, n+1) * sorted_arr) / (n * np.sum(sorted_arr) + 1e-10)) - (n + 1) / n
    # Jarque-Bera proxy for normality deviation
    jb = n / 6 * (skew**2 + (kurt**2) / 4)
    return z > threshold or mad_z > threshold or iqr_out or skew > 1.5 or kurt > 3.0 or velocity > 0.15 or residual > 2.5 or autocorr > 0.9 or series_ent > 2.0 or rolling_vol > 2 * std or abs(gini) > 0.4 or jb > 6.0

def redact_secrets(text: str) -> str:
    patterns = [
        (r'(api[_-]?key|secret|private[_-]?key|seed|mnemonic|password|token|bearer|sk-|xai-|anthropic)\s*[:=]\s*\S+', r'\1=***REDACTED***'),
        (r'\b[0-9a-fA-F]{64}\b', '***PRIVATE_KEY_REDACTED***'),
        (r'\b([a-z]+\s+){11,23}[a-z]+\b', '***MNEMONIC_REDACTED***'),
        (r'AKIA[0-9A-Z]{16}', '***AWS_KEY_REDACTED***'),
        (r'ghp_[0-9a-zA-Z]{36}', '***GITHUB_PAT_REDACTED***'),
        (r'sk-[0-9a-zA-Z]{48}', '***OPENAI_KEY_REDACTED***'),
        (r'eyJ[A-Za-z0-9-_]+\.[A-Za-z0-9-_]+\.[A-Za-z0-9-_]+', '***JWT_REDACTED***'),
        (r'(0x[a-fA-F0-9]{40})', '***ETH_ADDRESS_REDACTED***'),
        (r'(bc1[a-zA-Z0-9]{25,39})', '***BTC_ADDRESS_REDACTED***'),
        (r'([1-9A-HJ-NP-Za-km-z]{32,44})', '***SOL_ADDRESS_REDACTED***'),
        (r'(-----BEGIN [A-Z ]+PRIVATE KEY-----)', '***PEM_KEY_REDACTED***'),
        (r'(xai-[0-9a-zA-Z]{20,})', '***XAI_KEY_REDACTED***'),
        (r'(sk-ant-[0-9a-zA-Z-]{40,})', '***ANTHROPIC_KEY_REDACTED***'),
        (r'(pk_[0-9a-zA-Z]{32,})', '***STRIPE_KEY_REDACTED***'),
        (r'(gho_[0-9a-zA-Z]{36})', '***GITHUB_TOKEN_REDACTED***'),
        (r'(addr1[a-z0-9]{50,})', '***CARDANO_ADDRESS_REDACTED***'),
        (r'(xox[baprs]-[0-9a-zA-Z-]{10,})', '***SLACK_TOKEN_REDACTED***'),
        (r'(AIza[0-9A-Za-z\-_]{35})', '***GOOGLE_API_KEY_REDACTED***'),
        (r'(cosmos1[a-z0-9]{38})', '***COSMOS_ADDRESS_REDACTED***'),
        (r'(bitcoincash:[a-zA-Z0-9]{42})', '***BCH_ADDRESS_REDACTED***'),
    ]
    for pat, repl in patterns:
        text = re.sub(pat, repl, text, flags=re.I)
    return text

def validate_market_input(data: Dict[str, Any]) -> tuple[bool, str]:
    required = ["price"]
    for key in required:
        if key not in data:
            return False, f"Missing {key}"
    try:
        price = float(data["price"])
        if price <= 0 or price > 1e9:
            return False, "Price out of range"
        for opt in ["volume_ratio", "atr_pct", "rsi", "adx", "stoch_rsi", "bb_position", "roc", "volume_delta", "liquidity_proxy", "supertrend_proxy", "residual_proxy", "gini_proxy", "cmo"]:
            if opt in data:
                val = float(data[opt])
                if val < -200 or val > 1e6:
                    return False, f"{opt} out of range"
    except (TypeError, ValueError):
        return False, "Invalid numeric type"
    return True, "ok"

def add_dp_noise(value: float, epsilon: float = 1.0) -> float:
    scale = 1.0 / epsilon
    return value + np.random.laplace(0, scale)

def scan_for_secrets(text: str) -> List[str]:
    """Simple secret scanning simulation."""
    findings = []
    if re.search(r'sk-[0-9a-zA-Z]{40,}', text):
        findings.append("Potential OpenAI key")
    if re.search(r'0x[a-fA-F0-9]{40}', text):
        findings.append("Potential ETH address")
    if re.search(r'cosmos1[a-z0-9]{38}', text):
        findings.append("Potential Cosmos address")
    return findings
