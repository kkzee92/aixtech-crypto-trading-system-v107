# AIxTech Crypto Trading System v107

> Enhanced paper-only automated cryptocurrency trading information system with advanced multi-factor adaptive strategies per asset class (including refined indicators like Bollinger, StochRSI, CCI, Williams %R, ROC, MACD, CMO, volume proxies, Supertrend/Ichimoku-style multi-horizon, liquidity-aware adaptive ensemble weighting with regime-entropy-Hurst-correlation-vol-liquidity-residual-Gini, improved regime clustering), advanced anomaly detection, and strengthened zero-trust cyber and data security architecture. Incorporates AI-agent harness principles for safe development.

**Disclaimer:** Research and educational purposes only. No live order execution, no withdrawal permissions, no financial advice. Cryptocurrency trading involves substantial risk of loss. This is a paper-only information and signal system. Always use synthetic data and paper mode.

## Overview
Builds on previous versions (v11–v106) and the AI coding-agent harness from [zeekiankok92/aixtech-agent-harness-demo](https://github.com/zeekiankok92/aixtech-agent-harness-demo). v107 enhancements include:

- Refined asset-class strategies with additional confirmation factors (enhanced Supertrend/Ichimoku cloud proxies, CMO, liquidity, multi-window, residual-aware) and improved adaptive weighting based on regime, volatility, entropy, Hurst, correlation, liquidity, residual, and Gini proxies
- Expanded controlled asset classes including AI tokens with strict filters and minimal sizing
- Improved multi-state regime awareness with better entropy, liquidity, and residual weighting and adaptive conviction/size
- Advanced risk gates: position limits, drawdown controls, asset-class multipliers, low-confidence reductions, anomaly vetoes, correlation, entropy, velocity, liquidity, residual, and rate-limit checks
- Strengthened zero-trust security: expanded input validation, multi-stat anomaly detection (Z-score + MAD + IQR + entropy + correlation + isolation-style + consecutive + rate + residual + kurtosis + skewness + volume spike + autocorrelation + velocity + series entropy + rolling volatility + Gini proxy + Jarque-Bera proxy), enhanced secret redaction (more patterns for keys, addresses, JWTs, additional providers, wallet formats, tokens), HMAC-chained audits with Merkle simulation, encryption helpers, secret scanning, rate limiting simulation, differential privacy noise helper
- Synthetic data mode by default for CI and safe agent development
- CI gates (tests, basic security checks)

## Quick Start
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
PYTHONPATH=src python -m crypto_trading demo
```

## Architecture
See docs/ for details.

## Strategies
See [docs/trading-strategies.md](docs/trading-strategies.md).

## Security
See [SECURITY.md](SECURITY.md) and [docs/security-architecture.md](docs/security-architecture.md).

## Licence
MIT
