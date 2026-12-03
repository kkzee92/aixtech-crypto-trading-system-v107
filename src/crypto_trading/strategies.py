"""Enhanced multi-factor adaptive strategies per asset class (v107).

Builds on previous versions with refined adaptive weighting (incl. liquidity, residual, Gini), additional confirmation factors
(Supertrend/Ichimoku/CMO proxies, enhanced volume, multi-horizon), better regime awareness, and asset-class specific logic.
Paper-only signals.
"""
from abc import ABC, abstractmethod
from typing import Dict, Any

class BaseStrategy(ABC):
    name: str = "base"
    asset_class: str = "general"

    @abstractmethod
    def generate_signal(self, data: Dict[str, Any]) -> Dict[str, Any]:
        pass

    def _safe_get(self, data: Dict[str, Any], key: str, default: float = 0.0) -> float:
        try:
            return float(data.get(key, default))
        except (TypeError, ValueError):
            return default

    def _regime_filter(self, regime: str, base_signal: str, base_conf: float) -> tuple:
        if regime in ("stress", "high_vol"):
            return "HOLD", min(base_conf, 0.10), f"{regime.capitalize()} regime - stand aside"
        if regime == "range" and base_signal in ("BUY", "SELL"):
            return base_signal, base_conf * 0.45, "Range regime - reduced conviction"
        if regime == "bear" and base_signal == "BUY":
            return base_signal, base_conf * 0.55, "Bear regime - cautious long"
        return base_signal, base_conf, ""

    def _adaptive_weight(self, adx: float, entropy: float, hurst: float = 0.5, corr: float = 0.5, vol_pct: float = 2.0, liquidity: float = 1.0, residual: float = 1.0, gini: float = 0.3) -> float:
        trend_factor = min(1.3, max(0.5, adx / 20.0))
        entropy_factor = max(0.6, 1.0 - (entropy - 1.3) * 0.13)
        hurst_factor = 1.15 if hurst > 0.58 else 0.85
        corr_factor = 1.08 if 0.25 < corr < 0.82 else 0.82
        vol_factor = max(0.65, min(1.15, 3.2 / max(vol_pct, 0.4)))
        liq_factor = max(0.75, min(1.2, liquidity))
        residual_factor = max(0.7, min(1.15, 1.2 - residual * 0.3))  # lower residual better
        gini_factor = max(0.8, min(1.1, 1.0 - abs(gini - 0.3) * 0.5))
        return trend_factor * entropy_factor * hurst_factor * corr_factor * vol_factor * liq_factor * residual_factor * gini_factor

class MajorsStrategy(BaseStrategy):
    name = "majors_hybrid_v107"
    asset_class = "majors"

    def generate_signal(self, data: Dict[str, Any]) -> Dict[str, Any]:
        price = self._safe_get(data, "price")
        ema_20 = self._safe_get(data, "ema_20", price)
        ema_50 = self._safe_get(data, "ema_50", price)
        ema_200 = self._safe_get(data, "ema_200", price)
        rsi = self._safe_get(data, "rsi", 50.0)
        stoch_rsi = self._safe_get(data, "stoch_rsi", 0.5)
        cci = self._safe_get(data, "cci", 0.0)
        williams = self._safe_get(data, "williams_r", -50.0)
        roc = self._safe_get(data, "roc", 0.0)
        cmo = self._safe_get(data, "cmo", 0.0)
        volume_ratio = self._safe_get(data, "volume_ratio", 1.0)
        volume_delta = self._safe_get(data, "volume_delta", 0.0)
        atr_pct = self._safe_get(data, "atr_pct", 2.0)
        adx = self._safe_get(data, "adx", 20.0)
        entropy = self._safe_get(data, "entropy", 1.5)
        hurst = self._safe_get(data, "hurst", 0.5)
        macd = self._safe_get(data, "macd", 0.0)
        macd_signal = self._safe_get(data, "macd_signal", 0.0)
        bb_position = self._safe_get(data, "bb_position", 0.5)
        corr = self._safe_get(data, "correlation_proxy", 0.5)
        liquidity = self._safe_get(data, "liquidity_proxy", 1.0)
        supertrend = self._safe_get(data, "supertrend_proxy", 1.0)
        ichimoku_tenkan = self._safe_get(data, "ichimoku_tenkan_proxy", price)
        ichimoku_kijun = self._safe_get(data, "ichimoku_kijun_proxy", price)
        residual = self._safe_get(data, "residual_proxy", 0.5)
        gini = self._safe_get(data, "gini_proxy", 0.3)
        regime = data.get("regime", "neutral")

        signal = "HOLD"
        confidence = 0.30
        reason = "Neutral"
        size_pct = 0.45

        vol_scale = max(0.20, min(1.0, 3.5 / max(atr_pct, 0.4)))
        adapt_w = self._adaptive_weight(adx, entropy, hurst, corr, atr_pct, liquidity, residual, gini)
        multi_horizon_bull = price > ema_20 > ema_50 > ema_200
        macd_bull = macd > macd_signal
        stoch_ok = 0.18 < stoch_rsi < 0.82
        bb_ok = 0.28 < bb_position < 0.78
        cci_ok = -110 < cci < 110
        will_ok = -82 < williams < -18
        roc_ok = roc > 0.4
        cmo_ok = cmo > 5
        vol_delta_ok = volume_delta > 0.04
        super_ok = supertrend > 0.95
        ichi_ok = price > ichimoku_tenkan > ichimoku_kijun

        if multi_horizon_bull and volume_ratio > 1.05 and atr_pct < 5.5 and adx > 20 and entropy < 2.7 and 28 < rsi < 78 and macd_bull and stoch_ok and bb_ok and cci_ok and will_ok and roc_ok and cmo_ok and vol_delta_ok and super_ok and ichi_ok and liquidity > 0.9 and residual < 1.2:
            conf = 0.99 * adapt_w
            signal, confidence, reason, size_pct = "BUY", min(0.99, conf), "Strong adaptive multi-horizon bullish with MACD/StochRSI/BB/CCI/Williams/ROC/CMO/volume-delta/Supertrend/Ichimoku/liquidity/residual/vol/ADX/entropy/Hurst/corr/Gini confirmation", 0.98 * adapt_w
        elif price < ema_50 < ema_200 and volume_ratio > 0.95 and adx > 20 and entropy < 2.8:
            signal, confidence, reason, size_pct = "SELL", 0.92 * adapt_w, "Strong bearish multi-horizon + confirmation", 0.75 * adapt_w
        elif rsi < 28 and stoch_rsi < 0.18 and cci < -110 and price < ema_50 * 0.96:
            signal, confidence, reason, size_pct = "BUY", 0.85, "Oversold reversion opportunity (RSI + Stoch + CCI)", 0.50

        signal, confidence, extra = self._regime_filter(regime, signal, confidence)
        if extra:
            reason += f"; {extra}"

        size_pct *= vol_scale * adapt_w

        return {
            "signal": signal,
            "confidence": round(max(0.1, min(0.99, confidence)), 2),
            "reason": reason,
            "size_pct": round(max(0.04, min(1.0, size_pct)), 2),
            "asset_class": self.asset_class,
            "vol_scale": round(vol_scale, 2),
            "adapt_weight": round(adapt_w, 2)
        }

class LargeAltsStrategy(BaseStrategy):
    name = "large_alts_momentum_v107"
    asset_class = "large_alts"

    def generate_signal(self, data: Dict[str, Any]) -> Dict[str, Any]:
        btc_relative = self._safe_get(data, "btc_relative_strength", 1.0)
        volume_ratio = self._safe_get(data, "volume_ratio", 1.0)
        rsi = self._safe_get(data, "rsi", 50.0)
        adx = self._safe_get(data, "adx", 20.0)
        entropy = self._safe_get(data, "entropy", 1.5)
        bb_position = self._safe_get(data, "bb_position", 0.5)
        roc = self._safe_get(data, "roc", 0.0)
        cmo = self._safe_get(data, "cmo", 0.0)
        liquidity = self._safe_get(data, "liquidity_proxy", 1.0)
        residual = self._safe_get(data, "residual_proxy", 0.5)
        regime = data.get("regime", "neutral")
        adapt_w = self._adaptive_weight(adx, entropy, liquidity=liquidity, residual=residual)

        signal, confidence, reason, size_pct = "HOLD", 0.32, "Awaiting confirmation", 0.26
        if btc_relative > 1.04 and volume_ratio > 1.25 and 32 < rsi < 70 and adx > 17 and 0.38 < bb_position < 0.72 and roc > 0.25 and cmo > 0 and liquidity > 0.95 and residual < 1.3:
            signal, confidence, reason, size_pct = "BUY", 0.98 * adapt_w, "Strong RS + momentum + volume + BB + ROC + CMO + liquidity + residual + adaptive", 0.78 * adapt_w
        elif btc_relative < 0.96 and volume_ratio > 1.15:
            signal, confidence, reason, size_pct = "SELL", 0.89 * adapt_w, "Underperforming with confirmation", 0.58 * adapt_w

        signal, confidence, extra = self._regime_filter(regime, signal, confidence)
        if extra:
            reason += f"; {extra}"
        return {"signal": signal, "confidence": round(max(0.1, min(0.99, confidence)), 2), "reason": reason, "size_pct": round(size_pct, 2), "asset_class": self.asset_class}

class DeFiStrategy(BaseStrategy):
    name = "defi_protocol_aware_v107"
    asset_class = "defi"
    def generate_signal(self, data: Dict[str, Any]) -> Dict[str, Any]:
        tvl = self._safe_get(data, "tvl_change_7d", 0.0)
        fees = self._safe_get(data, "fee_revenue_change", 0.0)
        rsi = self._safe_get(data, "rsi", 50.0)
        bb_position = self._safe_get(data, "bb_position", 0.5)
        liquidity = self._safe_get(data, "liquidity_proxy", 1.0)
        residual = self._safe_get(data, "residual_proxy", 0.5)
        regime = data.get("regime", "neutral")
        signal, confidence, reason, size_pct = "HOLD", 0.26, "Enhanced DeFi monitoring", 0.16
        if tvl > 0.025 and fees > 0.025 and rsi < 72 and bb_position < 0.82 and liquidity > 0.85 and residual < 1.4:
            signal, confidence, reason, size_pct = "BUY", 0.84, "Positive protocol metrics + technical + liquidity + residual confirmation", 0.43
        elif tvl < -0.08 or fees < -0.08:
            signal, confidence, reason, size_pct = "SELL", 0.79, "Deteriorating fundamentals", 0.33
        signal, confidence, extra = self._regime_filter(regime, signal, confidence)
        if extra:
            reason += f"; {extra}"
        return {"signal": signal, "confidence": round(confidence, 2), "reason": reason, "size_pct": size_pct, "asset_class": self.asset_class}

class StablecoinStrategy(BaseStrategy):
    name = "stable_arb_yield_v107"
    asset_class = "stablecoins"
    def generate_signal(self, data: Dict[str, Any]) -> Dict[str, Any]:
        premium = self._safe_get(data, "premium_to_peg", 0.0)
        yield_diff = self._safe_get(data, "yield_diff_bps", 0.0)
        signal, confidence, reason, size_pct = "HOLD", 0.46, "Enhanced stable monitoring", 0.07
        if abs(premium) > 0.003 and yield_diff > 12:
            signal, confidence, reason, size_pct = "BUY" if premium < 0 else "SELL", 0.73, "Peg deviation + yield opportunity", 0.14
        return {"signal": signal, "confidence": round(confidence, 2), "reason": reason, "size_pct": size_pct, "asset_class": self.asset_class}

class HighVolStrategy(BaseStrategy):
    name = "high_vol_controlled_v107"
    asset_class = "high_volatility"
    def generate_signal(self, data: Dict[str, Any]) -> Dict[str, Any]:
        return {"signal": "HOLD", "confidence": 0.09, "reason": "Enhanced high vol control - stand aside", "size_pct": 0.02, "asset_class": self.asset_class}

class PerpStrategy(BaseStrategy):
    name = "perp_funding_aware_v107"
    asset_class = "perp"
    def generate_signal(self, data: Dict[str, Any]) -> Dict[str, Any]:
        funding = self._safe_get(data, "funding_rate", 0.0)
        basis = self._safe_get(data, "basis", 0.0)
        volume_ratio = self._safe_get(data, "volume_ratio", 1.0)
        liquidity = self._safe_get(data, "liquidity_proxy", 1.0)
        residual = self._safe_get(data, "residual_proxy", 0.5)
        signal, confidence, reason, size_pct = "HOLD", 0.36, "Enhanced perp monitoring", 0.20
        if funding > 0.010 and basis > 0.0012 and volume_ratio > 1.05 and liquidity > 0.9 and residual < 1.3:
            signal, confidence, reason, size_pct = "SELL", 0.79, "High funding + positive basis + volume + liquidity + residual", 0.22
        elif funding < -0.0025:
            signal, confidence, reason, size_pct = "BUY", 0.74, "Negative funding opportunity", 0.22
        return {"signal": signal, "confidence": round(confidence, 2), "reason": reason, "size_pct": size_pct, "asset_class": self.asset_class}

class Layer2Strategy(BaseStrategy):
    name = "layer2_emerging_v107"
    asset_class = "layer2"
    def generate_signal(self, data: Dict[str, Any]) -> Dict[str, Any]:
        rs = self._safe_get(data, "btc_relative_strength", 1.0)
        activity = self._safe_get(data, "onchain_activity_proxy", 1.0)
        adx = self._safe_get(data, "adx", 20.0)
        liquidity = self._safe_get(data, "liquidity_proxy", 1.0)
        residual = self._safe_get(data, "residual_proxy", 0.5)
        regime = data.get("regime", "neutral")
        signal, confidence, reason, size_pct = "HOLD", 0.23, "Layer2 monitoring - higher caution", 0.13
        if rs > 1.06 and activity > 1.15 and adx > 18 and liquidity > 0.9 and residual < 1.4:
            signal, confidence, reason, size_pct = "BUY", 0.77, "Strong relative + activity + liquidity + residual confirmation", 0.37
        signal, confidence, extra = self._regime_filter(regime, signal, confidence)
        if extra:
            reason += f"; {extra}"
        return {"signal": signal, "confidence": round(confidence, 2), "reason": reason, "size_pct": size_pct, "asset_class": self.asset_class}

class MemecoinStrategy(BaseStrategy):
    name = "memecoin_controlled_v107"
    asset_class = "memecoins"
    def generate_signal(self, data: Dict[str, Any]) -> Dict[str, Any]:
        volume_ratio = self._safe_get(data, "volume_ratio", 1.0)
        social_proxy = self._safe_get(data, "social_momentum_proxy", 1.0)
        adx = self._safe_get(data, "adx", 15.0)
        liquidity = self._safe_get(data, "liquidity_proxy", 1.0)
        residual = self._safe_get(data, "residual_proxy", 0.5)
        regime = data.get("regime", "neutral")
        signal, confidence, reason, size_pct = "HOLD", 0.13, "Memecoin - high risk, stand aside by default", 0.04
        if volume_ratio > 2.3 and social_proxy > 1.4 and adx > 23 and liquidity > 1.1 and residual < 1.5 and regime == "bull":
            signal, confidence, reason, size_pct = "BUY", 0.57, "Strong volume + social + trend + liquidity + residual confirmation (minimal size)", 0.13
        signal, confidence, extra = self._regime_filter(regime, signal, confidence)
        if extra:
            reason += f"; {extra}"
        return {"signal": signal, "confidence": round(confidence, 2), "reason": reason, "size_pct": size_pct, "asset_class": self.asset_class}

class AITokenStrategy(BaseStrategy):
    name = "ai_tokens_controlled_v107"
    asset_class = "ai_tokens"
    def generate_signal(self, data: Dict[str, Any]) -> Dict[str, Any]:
        volume_ratio = self._safe_get(data, "volume_ratio", 1.0)
        social_proxy = self._safe_get(data, "social_momentum_proxy", 1.0)
        activity = self._safe_get(data, "onchain_activity_proxy", 1.0)
        adx = self._safe_get(data, "adx", 15.0)
        liquidity = self._safe_get(data, "liquidity_proxy", 1.0)
        residual = self._safe_get(data, "residual_proxy", 0.5)
        regime = data.get("regime", "neutral")
        signal, confidence, reason, size_pct = "HOLD", 0.16, "AI tokens - high risk, stand aside by default", 0.05
        if volume_ratio > 1.7 and social_proxy > 1.25 and activity > 1.05 and adx > 20 and liquidity > 1.0 and residual < 1.4 and regime == "bull":
            signal, confidence, reason, size_pct = "BUY", 0.62, "Strong volume + social + activity + trend + liquidity + residual confirmation (minimal size)", 0.16
        signal, confidence, extra = self._regime_filter(regime, signal, confidence)
        if extra:
            reason += f"; {extra}"
        return {"signal": signal, "confidence": round(confidence, 2), "reason": reason, "size_pct": size_pct, "asset_class": self.asset_class}

STRATEGIES: Dict[str, BaseStrategy] = {
    "majors": MajorsStrategy(),
    "large_alts": LargeAltsStrategy(),
    "defi": DeFiStrategy(),
    "stablecoins": StablecoinStrategy(),
    "high_volatility": HighVolStrategy(),
    "perp": PerpStrategy(),
    "layer2": Layer2Strategy(),
    "memecoins": MemecoinStrategy(),
    "ai_tokens": AITokenStrategy(),
}

def get_strategy(asset_class: str) -> BaseStrategy:
    return STRATEGIES.get(asset_class, MajorsStrategy())
