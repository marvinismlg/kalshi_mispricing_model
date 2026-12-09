# Kalshi Event Contract Mispricing Engine

**An ongoing quantitative research project exploring potential mispricing in prediction markets.**

## What It Does

The project combines macroeconomic indicators with Kalshi market data to prepare datasets for estimating event probabilities. The eventual goal is to compare model estimates with market-implied probabilities and flag potential pricing discrepancies.

The Python pipeline connects **4 data sources**: Kalshi, FRED, EIA, and Yahoo Finance, covering **7 event categories**, including inflation, interest rates, gasoline prices, and volatility.

## The Problem

A difference between a model estimate and a market price does not automatically indicate a trading opportunity. The challenge is determining whether that difference reflects useful predictive information, model error, or trading costs.

Reliable analysis also requires aligning economic releases with market observations without using information unavailable at the time.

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
