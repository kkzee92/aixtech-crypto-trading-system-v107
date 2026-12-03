# Security

This is a paper-only research system. No live trading, no private keys, no withdrawal permissions.

- Zero-trust principles applied to inputs and outputs.
- Expanded secret redaction (API keys, private keys, addresses, JWTs, PEM, Stripe, wallet formats, additional token patterns, more crypto addresses, etc.).
- Input validation and sanitization with range checks including residual and Gini proxies.
- HMAC-chained audit logging with Merkle root simulation.
- Rate limiting simulation with burst controls.
- Multi-stat anomaly detection for market data series (z, MAD, IQR, skew, kurtosis, velocity, residual, autocorrelation, series entropy, rolling vol, Gini, Jarque-Bera proxies).
- Encryption helpers (Fernet).
- Differential privacy noise simulation.
- Secret scanning simulation helpers.

Always run with synthetic data. Report issues via GitHub. Do not commit real secrets.
