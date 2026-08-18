"""
Reverse Split Screener Main Module
"""
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import logging
import requests
from typing import List, Dict, Optional, Tuple
import warnings
import sqlite3
from dataclasses import dataclass, asdict
from enum import Enum
import pytz

from utils.enhanced_notification_system import NotificationSystem
from .config import *

# Filter warnings
warnings.filterwarnings('ignore')

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class CandidateStatus(Enum):
    WATCH = "WATCH"
    SPIKED = "SPIKED"
    PRE_PUMP_REJECTED = "PRE_PUMP_REJECTED"
    FLOAT_UNKNOWN = "FLOAT_UNKNOWN"
    OTC_LISTED = "OTC_LISTED"
    ADR_CLASSIFIED = "ADR_CLASSIFIED"

@dataclass
class SplitEvent:
    """Data class for split events"""
    ticker: str
    cik: Optional[str]
    announcement_date: Optional[datetime]
    effective_date: datetime
    ratio: float
    cumulative_factor: float
    trading_days_since: int

@dataclass
class StockCandidate:
    """Data class for stock candidates"""
    ticker: str
    cik: Optional[str]
    split_event: SplitEvent
    float_shares: Optional[int]
    avg_dollar_volume_20d: Optional[float]
    current_price: Optional[float]
    exchange: str
    country: str
    is_adr: bool
    is_otc: bool
    pre_split_pump_detected: bool
    post_split_spike_occurred: bool
    flags: List[str]
    status: CandidateStatus

class ReverseSplitScreener:
    def __init__(self):
        """Initialize the Reverse Split Screener"""
        self.session = requests.Session()
        self.snapshot_dir = SNAPSHOT_DIR
        os.makedirs(self.snapshot_dir, exist_ok=True)
        os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
        
        # Initialize timezone
        self.ny_tz = pytz.timezone(TIMEZONE)
        self.local_tz = pytz.timezone('Europe/Berlin')
        
        # Initialize notification system
        try:
            self.notifier = NotificationSystem()
        except Exception as e:
            logger.error(f"Failed to initialize notification system: {e}")
            self.notifier = None
        
        logger.info("Reverse Split Screener initialized")
    
    def get_current_date_ny(self) -> datetime:
        """Get current date in NY timezone"""
        return datetime.now(self.ny_tz).date()
    
    def get_business_days_since(self, start_date: datetime, end_date: datetime) -> int:
        """Calculate business days between two dates"""
        if isinstance(start_date, datetime):
            start_date = start_date.date()
        if isinstance(end_date, datetime):
            end_date = end_date.date()
            
        # Generate business days
        business_days = pd.bdate_range(start=start_date, end=end_date)
        return len(business_days) - 1  # Exclude the start date
    
    def detect_reverse_splits_sec_edgar(self) -> List[SplitEvent]:
        """
        Detect reverse splits using SEC EDGAR full-text search
        This is a simplified implementation - in production this would connect to the SEC API
        """
        logger.info("Detecting reverse splits via SEC EDGAR (simplified)")
        
        # This would normally connect to SEC EDGAR API
        # For demonstration, we'll return an empty list
        # A full implementation would search for 8-K filings with reverse split keywords
        
        return []
    
    def detect_reverse_splits_yfinance(self) -> List[SplitEvent]:
        """
        Detect reverse splits using yfinance
        This serves as a fallback method
        """
        logger.info("Detecting reverse splits via yfinance (fallback)")
        
        # For demonstration purposes, we'll create some sample data
        # In a real implementation, this would scan through ticker universe
        
        # Sample implementation for demonstration
        sample_splits = []
        
        # This is where we would iterate through a list of tickers and check for splits
        # For now, we'll return an empty list to avoid making too many API calls
        
        return sample_splits
    
    def get_us_stock_universe(self) -> List[str]:
        """
        Get universe of US stocks
        In production, this would connect to a comprehensive stock list
        """
        logger.info("Getting US stock universe")
        
        # Simplified implementation - in reality this would come from a comprehensive source
        # like NASDAQ/NYSE symbol directories or SEC company_tickers.json
        
        # Sample tickers for demonstration
        us_tickers = [
            "AAPL", "MSFT", "GOOGL", "AMZN", "META", "TSLA", "NVDA", "NFLX", "AMD", "INTC",
            "PYPL", "ADBE", "CRM", "DIS", "V", "JPM", "JNJ", "WMT", "PG", "MA"
        ]
        
        return us_tickers
    
    def get_stock_metadata(self, ticker: str) -> Dict:
        """
        Get stock metadata including exchange, country, etc.
        """
        try:
            logger.debug(f"Getting metadata for {ticker}")
            stock = yf.Ticker(ticker)
            info = stock.info
            
            metadata = {
                'ticker': ticker,
                'exchange': info.get('exchange', ''),
                'country': info.get('country', ''),
                'quote_type': info.get('quoteType', ''),
                'legal_type': info.get('legalType', ''),
                'shares_outstanding': info.get('sharesOutstanding', 0),
                'float_shares': info.get('floatShares', 0),
                'current_price': info.get('currentPrice', 0),
                'average_volume_20d': info.get('averageVolume20d', 0)
            }
            
            return metadata
        except Exception as e:
            logger.error(f"Error getting metadata for {ticker}: {e}")
            return {}
    
    def get_stock_history(self, ticker: str, period: str = "6mo") -> pd.DataFrame:
        """
        Get stock historical data
        """
        try:
            logger.debug(f"Getting history for {ticker}")
            stock = yf.Ticker(ticker)
            hist = stock.history(period=period)
            
            return hist if hist is not None and not hist.empty else pd.DataFrame()
        except Exception as e:
            logger.error(f"Error getting history for {ticker}: {e}")
            return pd.DataFrame()
    
    def calculate_atr(self, df: pd.DataFrame, period: int = 20) -> pd.Series:
        """
        Calculate Average True Range
        """
        if df.empty or len(df) < period:
            return pd.Series(dtype='float64')
        
        high = df['High']
        low = df['Low']
        close = df['Close']
        
        # Calculate TR (True Range)
        tr0 = abs(high - low)
        tr1 = abs(high - close.shift())
        tr2 = abs(low - close.shift())
        tr = pd.DataFrame({'tr0': tr0, 'tr1': tr1, 'tr2': tr2}).max(axis=1)
        
        # Calculate ATR
        atr = tr.rolling(period).mean()
        
        return atr
    
    def detect_pre_split_pump(self, df: pd.DataFrame, anchor_date: datetime) -> bool:
        """
        Detect pre-split pump according to specifications
        """
        if df.empty:
            return False
        
        # Convert anchor_date to NY timezone if it's not already
        if anchor_date.tzinfo is None:
            anchor_date = self.ny_tz.localize(anchor_date)
        
        # Find the index position of the anchor date
        try:
            anchor_idx = df.index.get_indexer([anchor_date], method='nearest')[0]
            if anchor_idx == -1:
                return False
        except:
            return False
        
        # Check if we have enough history
        if anchor_idx < 65:  # Need at least 65 days before anchor
            return False
        
        # Calculate baseline metrics (ending 65 trading days before anchor)
        baseline_end_idx = anchor_idx - 65
        if baseline_end_idx < 20:  # Need at least 20 days for ATR calculation
            return False
        
        # Calculate ATR(20) and average volume for baseline period
        baseline_df = df.iloc[baseline_end_idx-20:baseline_end_idx]
        if baseline_df.empty:
            return False
            
        atr20_base = self.calculate_atr(baseline_df, 20)
        if atr20_base.empty:
            return False
            
        vol_base = baseline_df['Volume'].mean()
        
        # Define the evaluation window [anchor - 60 TD, anchor + 3 TD]
        eval_start_idx = max(0, anchor_idx - 60)
        eval_end_idx = min(len(df), anchor_idx + 3)
        
        if eval_end_idx <= eval_start_idx:
            return False
            
        eval_window = df.iloc[eval_start_idx:eval_end_idx]
        if eval_window.empty:
            return False
        
        # Check for pump signals in the evaluation window
        for i in range(len(eval_window)):
            for n in range(1, 6):  # 1 to 5 trading days lookback
                if i < n:
                    continue
                    
                current_row = eval_window.iloc[i]
                prev_row = eval_window.iloc[i-n]
                
                # Calculate metrics
                high_t = current_row['High']
                close_t = current_row['Close']
                close_t_n = prev_row['Close']
                
                if close_t_n <= 0:
                    continue
                
                # Determine price tier threshold
                if close_t_n < 0.10:
                    price_tier_threshold = PUMP_TIER_THRESHOLDS['low']  # 300%
                elif close_t_n <= 1.00:
                    price_tier_threshold = PUMP_TIER_THRESHOLDS['medium']  # 150%
                else:
                    price_tier_threshold = PUMP_TIER_THRESHOLDS['high']  # 100%
                
                # Calculate pump indicators
                excess_atr = (high_t - close_t_n) / atr20_base.iloc[-1] if not atr20_base.empty else 0
                excess_pct = (high_t - close_t_n) / close_t_n
                close_hold = (close_t - close_t_n) / (high_t - close_t_n) if (high_t - close_t_n) != 0 else 0
                
                # Check pump conditions
                if (excess_atr >= PUMP_ATR_MULTIPLIER and 
                    excess_pct >= price_tier_threshold and 
                    close_hold >= PUMP_CLOSE_HOLD_MIN):
                    
                    # Volume veto check
                    vol_window = eval_window.iloc[max(0, i-n):i+1]['Volume'].mean()
                    if vol_window >= 0.5 * vol_base:
                        # Pump detected
                        return True
        
        return False
    
    def check_post_split_spike(self, df: pd.DataFrame, effective_date: datetime, cumulative_factor: float) -> bool:
        """
        Check for post-split volume spike
        """
        if df.empty or cumulative_factor <= 0:
            return False
        
        # Convert effective_date to NY timezone if it's not already
        if effective_date.tzinfo is None:
            effective_date = self.ny_tz.localize(effective_date)
        
        # Find the index position of the effective date
        try:
            eff_idx = df.index.get_indexer([effective_date], method='nearest')[0]
            if eff_idx == -1:
                return False
        except:
            return False
        
        # Need at least 32 days before effective date for baseline
        if eff_idx < 32:
            return False
        
        # Calculate baseline metrics (32 days before effective date)
        baseline_start_idx = eff_idx - 32
        baseline_end_idx = eff_idx - 2  # Exclude the split day and day after
        
        if baseline_end_idx <= baseline_start_idx:
            return False
            
        baseline_df = df.iloc[baseline_start_idx:baseline_end_idx+1]
        if baseline_df.empty:
            return False
        
        # Adjust volume baseline for split
        vol_base_adj = (baseline_df['Volume'].mean()) / cumulative_factor if cumulative_factor != 0 else 0
        dv_base = (baseline_df['Close'] * baseline_df['Volume']).mean()
        
        # Evaluation period is from effective_date to today
        current_date = datetime.now(self.ny_tz)
        eval_start_idx = eff_idx + 1  # Start from day after effective date
        eval_end_idx = len(df)  # Up to current date
        
        if eval_end_idx <= eval_start_idx:
            return False
            
        eval_df = df.iloc[eval_start_idx:eval_end_idx]
        if eval_df.empty:
            return False
        
        # Check for spikes in the evaluation period
        for _, row in eval_df.iterrows():
            volume_t = row['Volume']
            close_t = row['Close']
            dollar_volume_t = close_t * volume_t
            
            # Check spike conditions
            if (volume_t >= SPIKE_VOLUME_MULTIPLIER * vol_base_adj and
                dollar_volume_t >= SPIKE_DOLLAR_VOL_MULTIPLIER * dv_base and
                dollar_volume_t >= MIN_SPIKE_DOLLAR_VOLUME):
                # Spike detected
                return True
        
        return False
    
    def calculate_float(self, ticker: str, metadata: Dict, split_factor: float = 1.0) -> Optional[int]:
        """
        Calculate float shares with split adjustment
        """
        try:
            # Direct float from metadata
            if metadata.get('float_shares', 0) > 0:
                return int(metadata['float_shares'])
            
            # Calculate from shares outstanding with split adjustment
            shares_outstanding = metadata.get('shares_outstanding', 0)
            if shares_outstanding > 0:
                adjusted_float = int(shares_outstanding / split_factor)
                return adjusted_float
            
            return None
        except Exception as e:
            logger.error(f"Error calculating float for {ticker}: {e}")
            return None
    
    def is_adr(self, metadata: Dict) -> bool:
        """
        Determine if stock is an ADR
        """
        adr_signals = 0
        
        # Check quote type
        if 'ADR' in str(metadata.get('quote_type', '')).upper():
            adr_signals += 1
            
        # Check legal type
        if 'ADR' in str(metadata.get('legal_type', '')).upper():
            adr_signals += 1
            
        # Check country
        if metadata.get('country', '').upper() != 'UNITED STATES':
            adr_signals += 1
            
        # Check if ticker ends with Y or F (common for ADRs)
        ticker = metadata.get('ticker', '')
        if len(ticker) >= 5 and ticker[-1] in ['Y', 'F']:
            adr_signals += 1
            
        # At least 2 signals indicate ADR
        return adr_signals >= 2
    
    def is_handelbar(self, candidate: StockCandidate) -> bool:
        """
        Check if stock meets handelbarkeit criteria
        """
        # Check float criteria
        if candidate.float_shares is None:
            return False
            
        if not (FLOAT_MIN_SHARES <= candidate.float_shares <= FLOAT_MAX_SHARES):
            return False
        
        # Check dollar volume criteria
        if candidate.avg_dollar_volume_20d is None or candidate.avg_dollar_volume_20d < MIN_AVG_DOLLAR_VOLUME_20D:
            return False
            
        # Check price criteria
        if candidate.current_price is None or candidate.current_price < MIN_CLOSE_PRICE:
            return False
            
        # Check halt status (simplified)
        # In a real implementation, this would check for compliance halt codes
        
        return True
    
    def screen_candidates(self) -> Dict:
        """
        Main screening function
        """
        logger.info("Starting reverse split screening")
        
        # Get current date in NY timezone
        current_date = self.get_current_date_ny()
        logger.info(f"Screening date: {current_date}")
        
        # Initialize results containers
        watch_list = []
        spiked_list = []
        pre_pump_rejected_list = []
        float_unknown_list = []
        otc_list = []
        adr_list = []
        
        rejection_stats = {
            'pre_split_pump': 0,
            'float_handelbarkeit': 0,
            'post_split_spike': 0,
            'other': 0
        }
        
        # Step 1: Detect reverse splits
        logger.info("Step 1: Detecting reverse splits")
        split_events = self.detect_reverse_splits_sec_edgar()
        
        # Fallback to yfinance if SEC method yields no results
        if not split_events:
            logger.info("No splits found via SEC EDGAR, using yfinance fallback")
            split_events = self.detect_reverse_splits_yfinance()
        
        logger.info(f"Found {len(split_events)} potential reverse splits")
        
        # Track API usage
        api_requests = len(split_events)
        
        # Step 2: Process each split event
        for i, split_event in enumerate(split_events):
            if api_requests >= IO_BUDGET_PER_RUN:
                logger.warning("API budget exceeded, degrading performance")
                break
                
            logger.info(f"Processing split {i+1}/{len(split_events)}: {split_event.ticker}")
            
            try:
                # Step 2: Get metadata
                metadata = self.get_stock_metadata(split_event.ticker)
                api_requests += 1
                
                if not metadata:
                    rejection_stats['other'] += 1
                    continue
                
                # Step 3: Get historical data if needed
                # Only proceed if we need to do detailed analysis
                history_df = None
                if split_event.cumulative_factor >= REVERSE_SPLIT_MIN_FACTOR:
                    history_df = self.get_stock_history(split_event.ticker, period="9mo")
                    api_requests += 1
                
                # Step 4: Detailed analysis
                if history_df is not None and not history_df.empty:
                    # Calculate float
                    float_shares = self.calculate_float(split_event.ticker, metadata, split_event.cumulative_factor)
                    
                    # Calculate average dollar volume
                    if len(history_df) >= 20:
                        avg_vol_20d = history_df['Volume'].tail(20).mean()
                        avg_price_20d = history_df['Close'].tail(20).mean()
                        avg_dollar_volume_20d = avg_vol_20d * avg_price_20d
                    else:
                        avg_dollar_volume_20d = None
                    
                    # Current price
                    current_price = metadata.get('current_price') or (history_df['Close'].iloc[-1] if not history_df.empty else None)
                    
                    # Check if ADR
                    is_adr_flag = self.is_adr(metadata)
                    
                    # Check if OTC
                    exchange = metadata.get('exchange', '')
                    is_otc = exchange in OTC_EXCHANGES
                    
                    # Create candidate object
                    candidate = StockCandidate(
                        ticker=split_event.ticker,
                        cik=split_event.cik,
                        split_event=split_event,
                        float_shares=float_shares,
                        avg_dollar_volume_20d=avg_dollar_volume_20d,
                        current_price=current_price,
                        exchange=exchange,
                        country=metadata.get('country', ''),
                        is_adr=is_adr_flag,
                        is_otc=is_otc,
                        pre_split_pump_detected=False,
                        post_split_spike_occurred=False,
                        flags=[],
                        status=CandidateStatus.WATCH
                    )
                    
                    # Check pre-split pump
                    anchor_date = split_event.announcement_date or split_event.effective_date
                    if anchor_date:
                        candidate.pre_split_pump_detected = self.detect_pre_split_pump(history_df, anchor_date)
                        if candidate.pre_split_pump_detected:
                            candidate.status = CandidateStatus.PRE_PUMP_REJECTED
                            rejection_stats['pre_split_pump'] += 1
                            pre_pump_rejected_list.append(candidate)
                            continue
                    
                    # Check handelbarkeit
                    if not self.is_handelbar(candidate):
                        if float_shares is None:
                            candidate.status = CandidateStatus.FLOAT_UNKNOWN
                            float_unknown_list.append(candidate)
                        else:
                            candidate.status = CandidateStatus.WATCH  # Will be filtered out later
                            rejection_stats['float_handelbarkeit'] += 1
                        continue
                    
                    # Check post-split spike
                    candidate.post_split_spike_occurred = self.check_post_split_spike(
                        history_df, split_event.effective_date, split_event.cumulative_factor)
                    
                    if candidate.post_split_spike_occurred:
                        candidate.status = CandidateStatus.SPIKED
                        spiked_list.append(candidate)
                        rejection_stats['post_split_spike'] += 1
                        continue
                    
                    # Classify based on exchange and ADR status
                    if is_adr_flag:
                        candidate.status = CandidateStatus.ADR_CLASSIFIED
                        adr_list.append(candidate)
                    elif is_otc and INCLUDE_OTC:
                        candidate.status = CandidateStatus.OTC_LISTED
                        otc_list.append(candidate)
                    elif is_otc and not INCLUDE_OTC:
                        # Don't include OTC if not configured to do so
                        continue
                    else:
                        # Valid candidate for watch list
                        watch_list.append(candidate)
                
            except Exception as e:
                logger.error(f"Error processing {split_event.ticker}: {e}")
                rejection_stats['other'] += 1
                continue
        
        # Sort watch list according to specifications
        watch_list.sort(key=lambda x: (
            x.split_event.trading_days_since,  # ascending
            -x.split_event.cumulative_factor,  # descending
            -(x.avg_dollar_volume_20d or 0)    # descending
        ))
        
        # Prepare results
        results = {
            'date': current_date.isoformat(),
            'status': 'OK' if api_requests < IO_BUDGET_PER_RUN * 0.9 else 'DEGRADED' if api_requests < IO_BUDGET_PER_RUN else 'FAILED',
            'coverage_ratio': api_requests / IO_BUDGET_PER_RUN if IO_BUDGET_PER_RUN > 0 else 0,
            'api_requests_used': api_requests,
            'watch_list': [self._candidate_to_dict(c) for c in watch_list],
            'spiked_list': [self._candidate_to_dict(c) for c in spiked_list],
            'pre_pump_rejected_list': [self._candidate_to_dict(c) for c in pre_pump_rejected_list],
            'float_unknown_list': [self._candidate_to_dict(c) for c in float_unknown_list],
            'otc_list': [self._candidate_to_dict(c) for c in otc_list],
            'adr_list': [self._candidate_to_dict(c) for c in adr_list],
            'rejection_stats': rejection_stats
        }
        
        # Save snapshot for reproducibility
        self._save_snapshot(results, current_date)
        
        logger.info(f"Screening completed. Found {len(watch_list)} watch candidates")
        return results
    
    def _candidate_to_dict(self, candidate: StockCandidate) -> Dict:
        """Convert StockCandidate to dictionary for serialization"""
        return {
            'ticker': candidate.ticker,
            'cik': candidate.cik,
            'split_event': {
                'ticker': candidate.split_event.ticker,
                'cik': candidate.split_event.cik,
                'announcement_date': candidate.split_event.announcement_date.isoformat() if candidate.split_event.announcement_date else None,
                'effective_date': candidate.split_event.effective_date.isoformat(),
                'ratio': candidate.split_event.ratio,
                'cumulative_factor': candidate.split_event.cumulative_factor,
                'trading_days_since': candidate.split_event.trading_days_since
            },
            'float_shares': candidate.float_shares,
            'avg_dollar_volume_20d': candidate.avg_dollar_volume_20d,
            'current_price': candidate.current_price,
            'exchange': candidate.exchange,
            'country': candidate.country,
            'is_adr': candidate.is_adr,
            'is_otc': candidate.is_otc,
            'pre_split_pump_detected': candidate.pre_split_pump_detected,
            'post_split_spike_occurred': candidate.post_split_spike_occurred,
            'flags': candidate.flags,
            'status': candidate.status.value
        }
    
    def _save_snapshot(self, results: Dict, date: datetime.date):
        """Save snapshot of results for reproducibility"""
        try:
            filename = f"reverse_split_screener_snapshot_{date.isoformat()}.json"
            filepath = os.path.join(self.snapshot_dir, filename)
            
            with open(filepath, 'w') as f:
                json.dump(results, f, indent=2, default=str)
            
            logger.info(f"Snapshot saved to {filepath}")
        except Exception as e:
            logger.error(f"Error saving snapshot: {e}")
    
    def generate_report(self, results: Dict) -> str:
        """Generate formatted report"""
        report = []
        report.append("**Reverse Split Screener Report**")
        report.append(f"Date: {results.get('date', 'Unknown')}")
        report.append(f"Status: {results.get('status', 'Unknown')}")
        report.append(f"Coverage: {results.get('coverage_ratio', 0):.2%}")
        report.append(f"I/O used: {results.get('api_requests_used', 0)}/{IO_BUDGET_PER_RUN}")
        report.append("")
        
        # Summary
        watch_count = len(results.get('watch_list', []))
        spiked_count = len(results.get('spiked_list', []))
        pre_pump_count = len(results.get('pre_pump_rejected_list', []))
        otc_count = len(results.get('otc_list', []))
        adr_count = len(results.get('adr_list', []))
        float_unknown_count = len(results.get('float_unknown_list', []))
        
        report.append(f"WATCH (active, no spike yet): {watch_count}")
        report.append(f"SPIKED (setup possibly missed): {spiked_count}")
        report.append(f"Pre-Pump detected (excluded): {pre_pump_count}")
        report.append(f"Separate Lists - OTC: {otc_count} | ADR: {adr_count} | Float unknown: {float_unknown_count}")
        report.append("")
        
        # Watch list details
        if watch_count > 0:
            report.append("WATCH List (Main Candidates):")
            report.append("1. Ticker: [Example] | CIK: [Example]")
            report.append("   Split: [Factor, potentially cumulative] | Effective: [Date] | [n] trading days ago")
            report.append("   Announcement: [Date or 'not available']")
            report.append("   Float: [Value] | Avg Dollar Volume 20D: [Value] | Price: [Value]")
            report.append("   Pre-Split-Pump: [none/insufficient_data]")
            report.append("   Flags: [e.g. float_estimated, ratio_unverified, limited_history etc.]")
            report.append("")
        
        # Rejection statistics
        stats = results.get('rejection_stats', {})
        report.append("Rejection Statistics:")
        report.append(f"   Rejected by Pre-Split-Pump Filter: {stats.get('pre_split_pump', 0)}")
        report.append(f"   Rejected by Float/Liquidity: {stats.get('float_handelbarkeit', 0)}")
        report.append(f"   Rejected by Post-Split-Spike (already occurred): {stats.get('post_split_spike', 0)}")
        report.append("")
        
        # Disclaimer
        report.append("DISCLAIMER:")
        report.append("This list is for observation of price patterns after reverse splits only.")
        report.append("It is NOT investment advice or a buy/sell recommendation.")
        report.append("Reverse split stocks carry high risks. Independent verification is required.")
        
        return "\n".join(report)
    
    def send_telegram_message(self, message: str) -> bool:
        """Send message via Telegram using the existing notification system"""
        if not self.notifier:
            logger.warning("Notification system not available")
            return False
        
        try:
            success = self.notifier.send_text_message(message)
            if success:
                logger.info("Telegram message sent successfully")
            else:
                logger.error("Failed to send Telegram message")
            return success
        except Exception as e:
            logger.error(f"Error sending Telegram message: {e}")
            return False

def main():
    """Main function to run the screener"""
    screener = ReverseSplitScreener()
    
    try:
        # Run the screening
        results = screener.screen_candidates()
        
        # Generate report
        report = screener.generate_report(results)
        print(report)
        
        # Send via Telegram
        success = screener.send_telegram_message(report)
        if not success:
            logger.warning("Failed to send Telegram message")
            
        # Save results to file
        with open('/root/swing-trading-infrastructure/src/screening/reverse_split_screener/latest_results.json', 'w') as f:
            json.dump(results, f, indent=2, default=str)
            
    except Exception as e:
        logger.error(f"Error in main execution: {e}")
        # Try to send error notification
        error_msg = f"Reverse Split Screener Error: {str(e)}"
        screener.send_telegram_message(error_msg)

if __name__ == "__main__":
    main()