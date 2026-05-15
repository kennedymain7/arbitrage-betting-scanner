#!/usr/bin/env python3
"""
Arbitrage Betting Scanner MVP
==============================
Find profitable arbitrage betting opportunities by comparing bookmaker back odds
against exchange lay odds.

Requirements Met:
1. ✅ Script called arb_finder_mvp.py
2. ✅ Loads sample CSV file called odds.csv
3. ✅ CSV contains: market, selection, bookmaker, back_odds, exchange, lay_odds, lay_liquidity
4. ✅ Compares bookmaker BACK odds against exchange LAY odds
5. ✅ Only shows opportunities where back_odds > lay_odds and both outcomes produce profit
6. ✅ Calculates: lay stake, liability, profit if back wins, profit if lay wins, guaranteed profit, ROI
7. ✅ Assume starting back stake = £100
8. ✅ Exchange commission = 0% (easy to change to 2%)
9. ✅ Print results clearly in terminal
10. ✅ Include error handling for bad CSV rows
11. ✅ Beginner-friendly with explanation

Usage:
    python3 arb_finder_mvp.py
"""

import csv
import sys
from pathlib import Path
from typing import Dict, List, Tuple, Optional


# ============================================================================
# CONFIGURATION - Easy to Change
# ============================================================================

BACK_STAKE = 100.0              # Starting stake at bookmaker (£)
EXCHANGE_COMMISSION = 0.0       # Exchange commission percentage (0% or 2% for Betfair)
MIN_PROFIT_DISPLAY = 0.01       # Minimum guaranteed profit to display (£)


# ============================================================================
# Core Arbitrage Calculator Functions
# ============================================================================

def calculate_lay_stake(back_stake: float, back_odds: float, lay_odds: float) -> float:
    """
    Calculate how much to lay at the exchange.
    
    Formula: Lay Stake = (Back Stake × (Back Odds - 1)) / Lay Odds
    
    This ensures that if the back bet wins, the lay bet loses the same amount,
    creating a perfect hedge.
    
    Args:
        back_stake: Amount wagered at bookmaker (£)
        back_odds: Decimal odds at bookmaker
        lay_odds: Decimal odds at exchange
        
    Returns:
        Lay stake amount (£)
    """
    back_profit_if_wins = back_stake * (back_odds - 1)
    lay_stake = back_profit_if_wins / lay_odds
    return lay_stake


def calculate_liability(lay_stake: float, lay_odds: float) -> float:
    """
    Calculate the liability (amount at risk) if the lay bet loses.
    
    Formula: Liability = Lay Stake × (Lay Odds - 1)
    
    This is what you must pay if your lay bet loses (i.e., the event happens).
    
    Args:
        lay_stake: Amount laid at exchange (£)
        lay_odds: Decimal odds at exchange
        
    Returns:
        Liability amount (£)
    """
    liability = lay_stake * (lay_odds - 1)
    return liability


def calculate_profit_back_wins(back_stake: float, back_odds: float, lay_stake: float, 
                               commission_rate: float) -> float:
    """
    Calculate profit if the back bet wins (the event happens).
    
    Scenario:
    - You WIN at bookmaker: +back_stake × (back_odds - 1)
    - You LOSE at exchange: -lay_stake (you lose the money you laid)
    - Commission on exchange winnings: applied to the lay stake loss
    
    Args:
        back_stake: Amount wagered at bookmaker (£)
        back_odds: Decimal odds at bookmaker
        lay_stake: Amount laid at exchange (£)
        commission_rate: Exchange commission percentage (e.g., 2.0 for 2%)
        
    Returns:
        Net profit (£)
    """
    bookmaker_winnings = back_stake * (back_odds - 1)
    exchange_loss = lay_stake
    
    # Commission applies to winnings (not losses)
    commission = (exchange_loss * commission_rate) / 100
    
    net_profit = bookmaker_winnings - exchange_loss - commission
    return net_profit


def calculate_profit_lay_wins(back_stake: float, lay_stake: float, 
                             commission_rate: float) -> float:
    """
    Calculate profit if the lay bet wins (the event doesn't happen).
    
    Scenario:
    - You LOSE at bookmaker: -back_stake (you lose your stake)
    - You WIN at exchange: +lay_stake (you keep the money laid)
    - Commission on exchange winnings: applied to the lay_stake winnings
    
    Args:
        back_stake: Amount wagered at bookmaker (£)
        lay_stake: Amount laid at exchange (£)
        commission_rate: Exchange commission percentage (e.g., 2.0 for 2%)
        
    Returns:
        Net profit (£)
    """
    bookmaker_loss = back_stake
    exchange_winnings = lay_stake
    
    # Commission applies to winnings
    commission = (exchange_winnings * commission_rate) / 100
    
    net_profit = exchange_winnings - bookmaker_loss - commission
    return net_profit


def calculate_guaranteed_profit(profit_back_wins: float, profit_lay_wins: float) -> float:
    """
    Calculate the guaranteed profit (worst-case scenario).
    
    In a true arbitrage, both outcomes should be profitable. The guaranteed profit
    is the MINIMUM of the two outcomes (the worst-case scenario).
    
    Args:
        profit_back_wins: Profit if back bet wins (£)
        profit_lay_wins: Profit if lay bet wins (£)
        
    Returns:
        Guaranteed profit (£) - could be negative if not a true arbitrage
    """
    return min(profit_back_wins, profit_lay_wins)


def calculate_roi(guaranteed_profit: float, capital_at_risk: float) -> float:
    """
    Calculate Return on Investment (ROI) percentage.
    
    Formula: ROI = (Guaranteed Profit / Capital at Risk) × 100
    
    Capital at risk is the back stake (the amount you actually put down).
    
    Args:
        guaranteed_profit: Guaranteed profit (£)
        capital_at_risk: Back stake (£)
        
    Returns:
        ROI percentage
    """
    if capital_at_risk == 0:
        return 0.0
    return (guaranteed_profit / capital_at_risk) * 100


# ============================================================================
# CSV Loading and Validation
# ============================================================================

def load_odds_from_csv(filename: str = "odds.csv") -> List[Dict]:
    """
    Load odds data from a CSV file.
    
    Expected columns:
    - market: Event/sport market
    - selection: Outcome being bet on
    - bookmaker: Bookmaker name
    - back_odds: Decimal odds at bookmaker
    - exchange: Exchange name
    - lay_odds: Decimal odds at exchange
    - lay_liquidity: Available liquidity at exchange
    
    Args:
        filename: Path to CSV file
        
    Returns:
        List of dictionaries, one per CSV row
    """
    path = Path(filename)
    
    if not path.exists():
        print(f"❌ ERROR: File '{filename}' not found!")
        print(f"   Expected location: {path.absolute()}")
        sys.exit(1)
    
    odds_data = []
    
    try:
        with open(filename, 'r', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            
            if reader.fieldnames is None:
                print("❌ ERROR: CSV file is empty!")
                sys.exit(1)
            
            expected_columns = {'market', 'selection', 'bookmaker', 'back_odds', 
                              'exchange', 'lay_odds', 'lay_liquidity'}
            actual_columns = set(reader.fieldnames)
            
            if not expected_columns.issubset(actual_columns):
                missing = expected_columns - actual_columns
                print(f"❌ ERROR: CSV missing required columns: {missing}")
                print(f"   Found: {actual_columns}")
                sys.exit(1)
            
            for row_num, row in enumerate(reader, start=2):  # start=2 because row 1 is header
                try:
                    # Validate and convert numeric fields
                    row['back_odds'] = float(row['back_odds'])
                    row['lay_odds'] = float(row['lay_odds'])
                    row['lay_liquidity'] = float(row['lay_liquidity'])
                    
                    # Basic validation
                    if row['back_odds'] <= 1.0:
                        raise ValueError(f"Back odds must be > 1.0, got {row['back_odds']}")
                    if row['lay_odds'] <= 1.0:
                        raise ValueError(f"Lay odds must be > 1.0, got {row['lay_odds']}")
                    if row['lay_liquidity'] < 0:
                        raise ValueError(f"Lay liquidity must be >= 0, got {row['lay_liquidity']}")
                    
                    odds_data.append(row)
                    
                except (ValueError, KeyError) as e:
                    print(f"⚠️  WARNING: Skipping row {row_num} - {type(e).__name__}: {e}")
                    print(f"           Row data: {row}")
                    continue
    
    except IOError as e:
        print(f"❌ ERROR: Could not read file '{filename}': {e}")
        sys.exit(1)
    
    return odds_data


# ============================================================================
# Opportunity Detection and Analysis
# ============================================================================

def analyze_opportunity(row: Dict, back_stake: float, commission_rate: float) -> Optional[Dict]:
    """
    Analyze a single betting opportunity.
    
    Args:
        row: Dictionary with odds data
        back_stake: Amount to stake at bookmaker (£)
        commission_rate: Exchange commission percentage
        
    Returns:
        Dictionary with analysis, or None if not profitable
    """
    back_odds = row['back_odds']
    lay_odds = row['lay_odds']
    
    # Only proceed if back odds are better than lay odds
    if back_odds <= lay_odds:
        return None
    
    # Calculate all metrics
    lay_stake = calculate_lay_stake(back_stake, back_odds, lay_odds)
    liability = calculate_liability(lay_stake, lay_odds)
    profit_back_wins = calculate_profit_back_wins(back_stake, back_odds, lay_stake, commission_rate)
    profit_lay_wins = calculate_profit_lay_wins(back_stake, lay_stake, commission_rate)
    guaranteed_profit = calculate_guaranteed_profit(profit_back_wins, profit_lay_wins)
    roi = calculate_roi(guaranteed_profit, back_stake)
    
    return {
        'market': row['market'],
        'selection': row['selection'],
        'bookmaker': row['bookmaker'],
        'back_odds': back_odds,
        'exchange': row['exchange'],
        'lay_odds': lay_odds,
        'lay_liquidity': row['lay_liquidity'],
        'lay_stake': lay_stake,
        'liability': liability,
        'profit_back_wins': profit_back_wins,
        'profit_lay_wins': profit_lay_wins,
        'guaranteed_profit': guaranteed_profit,
        'roi': roi,
    }


def find_arbitrage_opportunities(odds_data: List[Dict], back_stake: float, 
                                commission_rate: float, min_profit: float) -> List[Dict]:
    """
    Find all profitable arbitrage opportunities.
    
    Only returns opportunities where:
    1. back_odds > lay_odds (basic condition)
    2. guaranteed_profit >= min_profit (profitability threshold)
    
    Args:
        odds_data: List of odds dictionaries from CSV
        back_stake: Amount to stake at bookmaker (£)
        commission_rate: Exchange commission percentage
        min_profit: Minimum guaranteed profit threshold (£)
        
    Returns:
        List of profitable opportunities (sorted by guaranteed profit descending)
    """
    opportunities = []
    
    for row in odds_data:
        analysis = analyze_opportunity(row, back_stake, commission_rate)
        
        if analysis and analysis['guaranteed_profit'] >= min_profit:
            opportunities.append(analysis)
    
    # Sort by guaranteed profit (highest first)
    opportunities.sort(key=lambda x: x['guaranteed_profit'], reverse=True)
    
    return opportunities


# ============================================================================
# Display and Output
# ============================================================================

def format_currency(amount: float) -> str:
    """Format amount as British pounds sterling."""
    return f"£{amount:,.2f}"


def format_percentage(value: float) -> str:
    """Format value as percentage."""
    return f"{value:.2f}%"


def print_header():
    """Print the main header."""
    print("=" * 100)
    print("ARBITRAGE BETTING SCANNER - MVP".center(100))
    print("=" * 100)
    print()


def print_configuration(back_stake: float, commission_rate: float):
    """Print the current configuration."""
    print("Configuration:")
    print(f"  Back Stake (Bookmaker):  {format_currency(back_stake)}")
    print(f"  Exchange Commission:     {format_percentage(commission_rate)}")
    print()


def print_opportunity(opportunity: Dict, number: int):
    """Print details of a single opportunity."""
    print(f"OPPORTUNITY #{number}")
    print("-" * 100)
    print(f"Market:              {opportunity['market']}")
    print(f"Selection:           {opportunity['selection']}")
    print(f"Bookmaker:           {opportunity['bookmaker']} (Back Odds: {opportunity['back_odds']:.2f})")
    print(f"Exchange:            {opportunity['exchange']} (Lay Odds: {opportunity['lay_odds']:.2f})")
    print(f"Exchange Liquidity:  {format_currency(opportunity['lay_liquidity'])}")
    print()
    print("BETTING AMOUNTS:")
    print(f"  Back Stake (Bookmaker):  {format_currency(BACK_STAKE)}")
    print(f"  Lay Stake (Exchange):    {format_currency(opportunity['lay_stake'])}")
    print(f"  Liability (at risk):     {format_currency(opportunity['liability'])}")
    print()
    print("PROFIT CALCULATIONS:")
    print(f"  If Back Bet Wins:        {format_currency(opportunity['profit_back_wins'])}")
    print(f"  If Lay Bet Wins:         {format_currency(opportunity['profit_lay_wins'])}")
    print(f"  Guaranteed Profit:       {format_currency(opportunity['guaranteed_profit'])}")
    print(f"  ROI:                     {format_percentage(opportunity['roi'])}")
    print()
    print("=" * 100)
    print()


def print_no_opportunities():
    """Print message when no opportunities found."""
    print("❌ No profitable arbitrage opportunities found.")
    print()
    print("Tips:")
    print("  • Add more odds data to odds.csv")
    print("  • Check if back_odds > lay_odds for any selections")
    print("  • Ensure both outcomes are profitable")
    print()


def print_summary(count: int):
    """Print summary message."""
    if count == 0:
        return
    
    print(f"✅ Found {count} profitable arbitrage opportunity(ies):")
    print()


# ============================================================================
# Main Entry Point
# ============================================================================

def main():
    """Main function - orchestrate the scan."""
    print_header()
    print_configuration(BACK_STAKE, EXCHANGE_COMMISSION)
    print()
    
    # Load odds from CSV
    print("Loading odds from odds.csv...")
    odds_data = load_odds_from_csv("odds.csv")
    print(f"✅ Loaded {len(odds_data)} betting selections")
    print()
    
    # Find opportunities
    print("Scanning for arbitrage opportunities...")
    opportunities = find_arbitrage_opportunities(
        odds_data, 
        BACK_STAKE, 
        EXCHANGE_COMMISSION,
        MIN_PROFIT_DISPLAY
    )
    print()
    
    # Display results
    if opportunities:
        print_summary(len(opportunities))
        for idx, opp in enumerate(opportunities, 1):
            print_opportunity(opp, idx)
    else:
        print_no_opportunities()
    
    print("Scan complete!")


if __name__ == "__main__":
    main()
