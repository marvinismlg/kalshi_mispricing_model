# Kalshi Event Contract Mispricing Engine

**An ongoing quantitative research project exploring potential mispricing in prediction markets.**

## What It Does

I’m building this project to explore a simple question: **does the economic data tell a different story than the prices on Kalshi?**
Or a more specific question: **Can macroeconomic data help identify when Kalshi contracts are priced too high or too low relative to the likelihood of an event occurring?**

The project pulls data from Kalshi, FRED, EIA, and Yahoo Finance across 7 event categories, including inflation, interest rates, and gasoline prices. Right now, I’m organizing that data into a usable dataset. Eventually, I want to estimate how likely an event is to happen and compare that estimate with what traders are paying. For gasoline contracts, I’m bringing together retail gas prices, gasoline futures, and Kalshi prices to explore how changes in energy markets relate to traders’ expectations.

## The Problem

On Kalshi, people put money behind predictions about real events. I want to investigate when those predictions might overlook something in the economic data.

The hard part is proving that my model has found something useful. Disagreeing with the market could just mean my model is wrong. I’ll need to test it on events it hasn’t seen, using only information available before the outcome was known.

## Current Stage

**Building the dataset before training the models.**

- Built a pipeline to collect Kalshi contracts, daily prices, and economic data.
- Created a master calendar csv file for each contract to line up the different sources.
- Working on forward-filling missing values using the latest information available on each date.
- Pivoting the data so each row represents one contract on one day, with separate columns for each economic indicator.
- Checking missing values and expanding historical coverage in order to access more training data.
- Model training and backtesting are still ahead.

## Next Steps

After taking econometrics and higher-level statistics courses, I plan to:

- Use logistic regression to estimate how likely each event is to happen.
- Integrate Bayesian inference and Monte Carlo simulation to create additional features.
- Compare neural networks with simpler models (XG Boost) to see whether they improve the results.
- Test predictions on later events the models haven’t seen, using Monte Carlo to simulate future economic conditions.
- Check whether any apparent trading opportunities hold up after fees, bid–ask spreads, and limited liquidity.

The goal is to build a defensible research process and determine whether the models add information beyond market prices.
