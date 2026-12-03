# Security Architecture (v107)

Zero-trust design for paper-only system:

- Input validation and sanitization on all market data with expanded range checks, liquidity, residual, and Gini proxies.
- Expanded secret redaction in outputs and logs (keys, mnemonics, addresses, JWTs, PEM, additional providers, more wallet formats, token patterns, additional crypto address types).
- HMAC-chained audit logs with Merkle root simulation for integrity.
- Rate limiting simulation with burst controls.
- Multi-stat anomaly detection on series (z-score, MAD, IQR, skew, kurtosis, multi-window, correlation proxies, velocity, residual analysis, autocorrelation, series entropy, rolling volatility, Gini coefficient proxy, Jarque-Bera normality proxy).
- Encryption helpers (Fernet, env-keyed).
- No private keys, no withdrawal scopes, no live order endpoints.
- Synthetic data default.
- Differential privacy noise simulation.
- Secret scanning simulation.

Builds on previous versions and AI-agent harness safety practices. Research scope only.
