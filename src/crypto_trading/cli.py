import argparse
from .strategies import get_strategy
from .security import validate_market_input, redact_secrets

def main():
    parser = argparse.ArgumentParser(description="AIxTech Crypto Trading System v107 - Paper only")
    parser.add_argument("command", choices=["demo"], help="Command to run")
    args = parser.parse_args()

    if args.command == "demo":
        # Synthetic demo data
        demo_data = {
            "price": 65000.0,
            "ema_20": 64000.0,
            "ema_50": 62000.0,
            "ema_200": 55000.0,
            "rsi": 55.0,
            "stoch_rsi": 0.6,
            "cci": 50.0,
            "williams_r": -40.0,
            "roc": 1.2,
            "cmo": 10.0,
            "volume_ratio": 1.2,
            "volume_delta": 0.1,
            "atr_pct": 2.5,
            "adx": 25.0,
            "entropy": 1.6,
            "hurst": 0.6,
            "macd": 100.0,
            "macd_signal": 80.0,
            "bb_position": 0.55,
            "correlation_proxy": 0.6,
            "liquidity_proxy": 1.1,
            "supertrend_proxy": 1.0,
            "ichimoku_tenkan_proxy": 64500.0,
            "ichimoku_kijun_proxy": 63000.0,
            "residual_proxy": 0.4,
            "gini_proxy": 0.3,
            "regime": "bull",
            "btc_relative_strength": 1.05,
        }
        valid, msg = validate_market_input(demo_data)
        print(f"Validation: {valid} - {msg}")
        strat = get_strategy("majors")
        signal = strat.generate_signal(demo_data)
        print("Demo signal (redacted):", redact_secrets(str(signal)))
        print("Paper-only demo complete. No live trading.")

if __name__ == "__main__":
    main()
