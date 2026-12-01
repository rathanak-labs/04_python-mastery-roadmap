"""Runnable Matplotlib examples for Chapter 19.

Install the optional dependency with: pip install matplotlib
The script writes charts to a temporary directory and cleans it up.
"""
from math import isfinite
from pathlib import Path
from tempfile import TemporaryDirectory

import matplotlib.pyplot as plt


def validate_series(labels: list[str], values: list[float]) -> None:
    """Reject mismatched labels and non-finite measurements."""
    if not labels:
        raise ValueError("at least one label is required")
    if len(labels) != len(values):
        raise ValueError("labels and values must have equal lengths")
    if not all(isfinite(value) for value in values):
        raise ValueError("values must all be finite")


def monthly_revenue_figure(months: list[str], revenue: list[float]):
    """Build a line chart; the caller owns and must close the Figure."""
    validate_series(months, revenue)
    fig, ax = plt.subplots()
    ax.plot(months, revenue, marker="o", label="Revenue")
    ax.set(
        title="Monthly revenue",
        xlabel="Month",
        ylabel="Revenue (USD)",
    )
    ax.grid(axis="y", alpha=0.3)
    ax.legend()
    fig.tight_layout()
    return fig


def category_comparison_figure(
    categories: list[str],
    totals: list[float],
):
    """Build a sorted horizontal bar chart with a zero baseline."""
    validate_series(categories, totals)
    ordered = sorted(zip(categories, totals, strict=True), key=lambda item: item[1])
    labels, values = zip(*ordered, strict=True)
    fig, ax = plt.subplots()
    ax.barh(labels, values)
    ax.set(
        title="Revenue by category",
        xlabel="Revenue (USD)",
        ylabel="Category",
        xlim=(0, max(values) * 1.1 if max(values) > 0 else 1),
    )
    fig.tight_layout()
    return fig


def distribution_figure(values: list[float]):
    """Build a histogram and label its measurement unit."""
    if not values or not all(isfinite(value) for value in values):
        raise ValueError("values must be non-empty and finite")
    fig, ax = plt.subplots()
    ax.hist(values, bins="auto", edgecolor="black")
    ax.set(
        title="Order value distribution",
        xlabel="Order value (USD)",
        ylabel="Number of orders",
    )
    fig.tight_layout()
    return fig


def save_figure(fig, destination: Path) -> None:
    """Save a Figure to an explicit path."""
    fig.savefig(destination, dpi=150)


def main() -> None:
    months = ["Jan", "Feb", "Mar", "Apr"]
    revenue = [12.0, 15.0, 14.0, 19.0]
    categories = ["Books", "Hardware", "Services"]
    totals = [18.0, 42.0, 27.0]
    order_values = [12.0, 15.0, 15.0, 18.0, 22.0, 42.0]

    with TemporaryDirectory() as temporary_directory:
        output = Path(temporary_directory)

        figures = [
            (monthly_revenue_figure(months, revenue), "monthly-revenue.png"),
            (
                category_comparison_figure(categories, totals),
                "revenue-by-category.png",
            ),
            (distribution_figure(order_values), "order-value-distribution.png"),
        ]
        try:
            for fig, filename in figures:
                save_figure(fig, output / filename)
                assert (output / filename).stat().st_size > 0
        finally:
            for fig, _ in figures:
                plt.close(fig)

    try:
        validate_series(["Jan"], [float("nan")])
    except ValueError:
        pass
    else:
        raise AssertionError("non-finite values should be rejected")

    print("visualization examples passed")


if __name__ == "__main__":
    main()
