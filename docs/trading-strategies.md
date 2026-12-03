# Trading Strategies (v107)

Asset-class specific multi-factor adaptive strategies:

- **Majors (BTC/ETH)**: Multi-horizon EMA alignment, RSI, StochRSI, CCI, Williams %R, ROC, CMO, volume, ADX, entropy, Hurst, MACD bias, Bollinger position, Supertrend/Ichimoku (tenkan/kijun) proxies, liquidity, residual, adaptive weighting, regime filters, volume confirmation.
- **Large Alts**: Relative strength to BTC, momentum, volume confirmation, Bollinger, ROC, CMO, liquidity/residual-aware adaptive factors.
- **DeFi**: Protocol metrics (TVL, fees) + technical confirmation + on-chain proxies + liquidity + residual.
- **Stablecoins**: Peg deviation + yield opportunity with enhanced depeg detection.
- **High Volatility**: Controlled stand-aside by default with strict filters.
- **Perpetuals**: Funding rate and basis aware with multi-window confirmation, volume, liquidity, and residual.
- **Layer2**: Relative strength + on-chain activity proxies with caution, liquidity, and residual filters.
- **Memecoins**: Strict filters, minimal sizing, high confirmation required (social/volume/liquidity/residual proxies).
- **AI Tokens**: Controlled with social/on-chain proxies, strict filters, minimal sizing, liquidity/residual awareness.

All strategies include regime filters, volatility scaling, adaptive weighting (incl. residual/Gini), liquidity awareness, and anomaly-aware sizing. Paper-only signals only.
