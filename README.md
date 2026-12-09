# Kalshi Event Contract Mispricing Engine

**An ongoing quantitative research project exploring potential mispricing in prediction markets.**

## What It Does

I’m building this project to explore a simple question: **does the economic data tell a different story than the prices on Kalshi?**

The project pulls data from Kalshi, FRED, EIA, and Yahoo Finance across 7 event categories, including inflation, interest rates, and gasoline prices. Right now, I’m organizing that data into a usable dataset. Eventually, I want to estimate how likely an event is to happen and compare that estimate with what traders are paying.

## The Problem

On Kalshi, people put money behind predictions about real events. I want to investigate when those predictions might overlook something in the economic data.

The hard part is proving that my model has found something useful. Disagreeing with the market could just mean my model is wrong. I’ll need to test it on events it hasn’t seen, using only information available before the outcome was known.

## Current Stage

**Data ingestion and training-dataset preparation.**

- Implemented retrieval of contract data, daily candlesticks, and economic indicators.
- Built daily contract calendars and combined data sources.
- Currently addressing missing values, historical coverage, and feature engineering.
- Predictive models and backtesting are not yet implemented in this repository.

## Next Steps

After taking econometrics and higher-level statistics courses, I plan to:

- Build logistic regression baselines for event probabilities.
- Explore Bayesian inference and Monte Carlo simulation as additional model features.
- Evaluate neural networks against simpler approaches for identifying potential mispricing.
- Test probability calibration and out-of-sample performance using chronological validation.
- Backtest signals while accounting for fees, spreads, and liquidity.

The goal is to build a defensible research process and determine whether the models add information beyond market prices.
