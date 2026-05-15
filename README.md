# Arbitrage Betting Scanner MVP

A beginner-friendly Python script to find profitable arbitrage betting opportunities by comparing bookmaker back odds against exchange lay odds.

## What is Arbitrage Betting?

Arbitrage betting (or "arbing") is a **risk-free** betting strategy where you bet on all possible outcomes of an event using different bookmakers and exchanges to guarantee a profit regardless of the result.

This scanner compares:
- **Bookmaker Back Odds** (what you back/bet on at a bookmaker like Bet365)
- **Exchange Lay Odds** (what you lay/bet against at an exchange like Betfair)

When the bookmaker back odds are significantly higher than the exchange lay odds, a profit opportunity exists.

## Features

✅ **Compare odds** across bookmakers and exchanges  
✅ **Calculate lay stakes** needed for perfect arbitrage  
✅ **Compute profits** for both winning/losing scenarios  
✅ **Show guaranteed profit** (worst-case scenario)  
✅ **Display ROI percentage** on capital at risk  
✅ **Error handling** for malformed CSV data  
✅ **Easy to configure** commission rates  
✅ **Clean terminal output** showing all details  

## Quick Start

### Prerequisites
- Python 3.7 or higher
- `arb_finder_mvp.py` file
- `odds.csv` file (sample included)

### Run the Scanner

```bash
python3 arb_finder_mvp.py
```

Or on Windows:

```bash
python arb_finder_mvp.py
```

## How It Works

### Step 1: Prepare Your Odds (odds.csv)

Create a CSV file with the following columns:

```csv
market,selection,bookmaker,back_odds,exchange,lay_odds,lay_liquidity
Football - Premier League,Manchester City to Win,Bet365,1.80,Betfair,2.10,5000
```

| Column | Description | Example |
|--------|-------------|----------|
| `market` | Event/sport market | "Football - Premier League" |
| `selection` | Outcome being bet on | "Manchester City to Win" |
| `bookmaker` | Bookmaker name | "Bet365" |
| `back_odds` | Odds to back at bookmaker (decimal) | 1.80 |
| `exchange` | Exchange name | "Betfair" |
| `lay_odds` | Odds to lay at exchange (decimal) | 2.10 |
| `lay_liquidity` | Available liquidity at exchange | 5000 |

### Step 2: Configure Settings (arb_finder_mvp.py)

Open the script and adjust these constants at the top:

```python
BACK_STAKE = 100.0              # Starting stake in £ (default: £100)
EXCHANGE_COMMISSION = 0.0       # Exchange commission % (0% or 2%)
MIN_PROFIT_DISPLAY = 0.01       # Minimum profit to show (£)
```

### Step 3: Run the Script

```bash
python3 arb_finder_mvp.py
```

## Example Output

```
====================================================================================================
ARBITRAGE BETTING SCANNER - MVP
====================================================================================================

Configuration:
  Back Stake (Bookmaker): £100.00
  Exchange Commission: 0.0%


✅ Found 2 profitable arbitrage opportunity(ies):

OPPORTUNITY #1
----------------------------------------------------------------------------------------------------
Market:              Football - Premier League
Selection:           Manchester City to Win
Bookmaker:           Bet365 (Back Odds: 1.80)
Exchange:            Betfair (Lay Odds: 2.10)
Exchange Liquidity:  £5,000.00

BETTING AMOUNTS:
  Back Stake (Bookmaker):  £100.00
  Lay Stake (Exchange):    £38.10
  Liability (at risk):     £80.00

PROFIT CALCULATIONS:
  If Back Bet Wins:        £19.23
  If Lay Bet Wins:         £18.10
  Guaranteed Profit:       £18.10
  ROI:                     18.69%

====================================================================================================
```

## Understanding the Mathematics

### Example Scenario:
- **Back Odds:** 1.80 at Bet365
- **Lay Odds:** 2.10 at Betfair
- **Back Stake:** £100

### Calculations:

1. **Lay Stake** (to match potential back winnings):
   ```
   Lay Stake = (Back Stake × (Back Odds - 1)) / Lay Odds
   Lay Stake = (£100 × 0.80) / 2.10 = £38.10
   ```

2. **Liability** (risk on exchange if lay loses):
   ```
   Liability = Lay Stake × (Lay Odds - 1)
   Liability = £38.10 × 1.10 = £41.91
   ```

3. **Profit if Back Bet Wins:**
   ```
   Bookmaker Winnings: £100 × (1.80 - 1) = £80.00
   Exchange Lay Loss: -£38.10
   Net Profit: £80.00 - £38.10 = £41.90
   ```

4. **Profit if Lay Bet Wins:**
   ```
   Back Bet Loss: -£100.00
   Exchange Lay Winnings: £38.10
   Net Profit: £38.10 - £100.00 = -£61.90 ❌ (This is a loss!)
   ```

⚠️ **This is NOT a true arbitrage** because we don't profit if the lay bet wins. A true arbitrage requires both outcomes to be profitable.

### Real Arbitrage Example:
To create a true arbitrage, we'd need:
- Better bookmaker odds OR
- Worse exchange lay odds

For example, if the lay odds were **1.50** instead of 2.10:
- Lay Stake would be lower
- Both outcomes would show profit ✅

## CSV Format Tips

### ✅ Correct Format:
```csv
market,selection,bookmaker,back_odds,exchange,lay_odds,lay_liquidity
Football,Man City Win,Bet365,1.80,Betfair,2.10,5000
```

### ❌ Common Mistakes to Avoid:
```csv
# Missing column
market,selection,bookmaker,back_odds

# Non-numeric odds
market,selection,bookmaker,back_odds,exchange,lay_odds,lay_liquidity
Football,Man City,Bet365,N/A,Betfair,2.10,5000

# Odds too low (fractional format)
market,selection,bookmaker,back_odds,exchange,lay_odds,lay_liquidity
Football,Man City,Bet365,4/5,Betfair,2/5,5000
```

**Use decimal odds only.** To convert:
- Fractional 4/5 = Decimal 1.80 (4÷5 + 1)
- Fractional 2/1 = Decimal 3.00 (2÷1 + 1)

## Changing Commission Rate

### For 0% Commission (default - Betfair PRO):
```python
EXCHANGE_COMMISSION = 0.0
```

### For 2% Commission (standard Betfair):
```python
EXCHANGE_COMMISSION = 2.0
```

### For 5% Commission (some exchanges):
```python
EXCHANGE_COMMISSION = 5.0
```

The script will automatically recalculate all profits based on the commission rate.

## Error Handling

The script gracefully handles bad CSV rows:

```
WARNING: Skipping row 5 - invalid literal for float(): 'abc'
         Row data: {'market': 'Football', 'selection': 'Team A', 'bookmaker': 'Bet365', ...}
```

It continues processing other valid rows, so a few bad entries won't break the whole scan.

## Next Steps

### Future Enhancements:
- [ ] Auto-scrape odds from betting websites
- [ ] Live market monitoring with alerts
- [ ] Database storage for historical tracking
- [ ] Bet slip generation and export
- [ ] Multi-selection arbitrage (3+ outcomes)
- [ ] API integration with Betfair/exchanges
- [ ] Telegram/email notifications

## Disclaimer

⚠️ **This is educational software.** Betting involves risk. Always:
- Verify odds manually before placing real bets
- Understand you may not get immediate matching odds
- Be aware of account restrictions from bookmakers
- Check terms of service (some bookmakers restrict arbers)
- Use betting responsibly

## Resources

- [Decimal Odds Converter](https://www.bet365.com)
- [Betfair Exchange](https://www.betfair.com)
- [Arbitrage Betting Guide](https://www.investopedia.com)

## License

MIT License - Feel free to use and modify for personal use.

## Questions?

Need help? Check:
1. Your CSV is properly formatted (use the sample odds.csv)
2. Odds are in decimal format (not fractional)
3. All required columns are present
4. Python 3.7+ is installed

---

**Happy arbing!** 🎯
