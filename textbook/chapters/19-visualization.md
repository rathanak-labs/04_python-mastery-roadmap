# Chapter 19 — Data Visualization

**Level:** Intermediate · **Prerequisites:** Chapters 01–18 · **Python:** 3.11+

## Learning outcomes
Choose a chart that matches a question, build figures with Matplotlib, understand the Figure/Axes/Artist model, label units and uncertainty, and avoid misleading visual encodings.

## 1. Why visualize data
Tables are precise but require readers to scan many values. A chart uses visual channels—position, length, color, shape, and area—to reveal patterns, comparisons, and outliers. The goal is not decoration; it is accurate communication.

Start with the question:
- Compare categories: bars.
- Show change over ordered time: line.
- Examine relationship between numeric variables: scatter.
- Show distribution: histogram, box plot, or violin plot.
- Show composition: stacked bars or carefully justified part-to-whole chart.

## 2. Matplotlib's object model
Matplotlib organizes a visualization around:
- **Figure:** the overall canvas.
- **Axes:** a plotting area with coordinate system.
- **Axis:** controls scale, ticks, and tick labels.
- **Artist:** visible elements such as lines, text, patches, and legends.

~~~python
import matplotlib.pyplot as plt

months = ["Jan", "Feb", "Mar"]
revenue = [12, 15, 14]

fig, ax = plt.subplots()
ax.plot(months, revenue, marker="o")
ax.set_title("Monthly revenue")
ax.set_xlabel("Month")
ax.set_ylabel("Revenue (USD)")
fig.tight_layout()
fig.savefig("revenue.png", dpi=150)
~~~

Line-by-line:
1. pyplot is the user-facing plotting interface.
2. subplots creates a Figure and one Axes.
3. plot adds a line Artist to the Axes.
4. set_title and set_xlabel/set_ylabel make context explicit.
5. tight_layout adjusts spacing.
6. savefig renders the Figure to a file.

The object-oriented Axes API is preferable for reusable scripts and multiple charts because it makes ownership explicit.

## 3. Visual encoding and honesty
Position and length are generally easier to compare accurately than area or angle. Start bar charts at zero when the length encodes magnitude; if a non-zero baseline is necessary, make it obvious and explain why. Label units. Distinguish missing values from zero. Do not truncate an axis to exaggerate small differences.

Color should encode a meaningful variable, not merely decorate. Use palettes that remain distinguishable for color-vision deficiencies and maintain adequate contrast. Avoid relying on color alone; add labels or shapes.

## 4. Uncertainty and context
Averages hide spread. Add distributions, confidence intervals, sample sizes, or uncertainty bands when they affect interpretation. State whether data is sampled, filtered, estimated, or incomplete. A chart can be numerically correct yet misleading if context is omitted.

## 5. Data preparation and aggregation
Charts display the data you provide. Verify aggregation level and denominators before plotting. For rates, show the numerator and denominator or clearly define the base. Do not compare totals across groups of very different sizes without normalization when the question is about relative performance.

## 6. Static versus interactive visualization
Matplotlib is strong for static publication-quality charts and scripted reports. Plotly is useful for interactive exploration and browser-based dashboards. Interactive charts still need accessible labels, clear scales, and a meaningful default view.

## 7. Common mistakes
- Wrong chart type for the question.
- Missing title, axis labels, or units.
- Non-zero bar baseline that exaggerates differences.
- Too many colors or 3D effects.
- Aggregating away meaningful variation.
- Omitting sample size or uncertainty.
- Confusing correlation with causation.
- Saving charts without recording data/source and generation steps.

## 8. Best practices
Write the chart title as the insight or question where appropriate. Keep scales comparable across panels. Use consistent units and time zones. Make labels readable. Choose a color palette for semantic meaning and accessibility. Include a caption with source, timeframe, and important caveats. Save the plotting code with the report so the figure is reproducible.

Rendering cost depends on number of points, artists, and output resolution. For very large datasets, aggregate or sample thoughtfully and preserve important outliers. Do not discard data silently for speed.

## 9. When to use / when not to use
Use a chart when it reveals a pattern or supports a decision. Use a table when exact values matter. Do not force every dataset into a visualization. Do not use pie charts for many categories or close comparisons; a sorted bar chart is usually easier to interpret.

## 10. Language comparison
- **C:** visualization typically relies on external libraries; Python has a mature scientific plotting ecosystem.
- **Java:** libraries such as JavaFX/JFreeChart provide plotting; Matplotlib is widely used in Python analytics.
- **JavaScript:** D3/Plotly.js power browser visualizations; Python Plotly can generate interactive web outputs.
- **PHP:** charting is often delegated to browser libraries or services; Python commonly builds charts as part of analysis pipelines.

## 11. Practice lab
1. Plot monthly revenue as a line chart.
2. Compare product categories with a sorted bar chart.
3. Plot a distribution and show outliers.
4. Add units, source, timeframe, and sample size.
5. Create a deliberately misleading chart and write a critique.

**Challenge:** build a small analytical report with a question, data-quality notes, three charts selected for different analytical purposes, uncertainty/caveats, and a reproducible script.

## Interview check
- Figure versus Axes versus Axis?
- When is a line chart appropriate?
- Why do bar charts generally need a zero baseline?
- How would you communicate uncertainty?
- Why are charts not evidence of causation?

## Further reading
- [Matplotlib quick start](https://matplotlib.org/stable/users/explain/quick_start.html)
- [Matplotlib figures and axes](https://matplotlib.org/stable/users/explain/figure/index.html)
- [Seaborn tutorial](https://seaborn.pydata.org/tutorial.html)
- [Data visualization checklist](https://www.data-to-viz.com/)

## 12. Line-by-line worked lab: build and save a chart

~~~python
import matplotlib.pyplot as plt

months = ["Jan", "Feb", "Mar"]
revenue = [12, 15, 14]
fig, ax = plt.subplots()
ax.plot(months, revenue, marker="o")
ax.set(title="Monthly revenue", xlabel="Month", ylabel="Revenue (USD)")
fig.tight_layout()
fig.savefig("revenue.png", dpi=150)
~~~

1. Import Matplotlib's pyplot interface.
2. Define ordered category labels and numeric values.
3. subplots creates a Figure and an Axes.
4. plot adds a line and markers to the Axes.
5. set applies a title and explicit axis labels/units.
6. tight_layout adjusts spacing to reduce clipping.
7. savefig renders the figure to an image file.

A line chart is appropriate because the categories are ordered months. For unrelated categories, use a sorted bar chart. This example requires Matplotlib.
## Study checkpoint

**Key takeaways**
- Choose visual encodings that communicate comparisons accurately.
- Figure, Axes, Axis, and Artist are distinct Matplotlib concepts.
- Units, baselines, sample size, and uncertainty are part of the chart's meaning.

**Flashcards**
- Q: What is a Figure? A: The overall plotting canvas.
- Q: What is an Axes? A: A plotting region with coordinate system.
- Q: Why label units? A: Values without units are ambiguous and easy to misinterpret.

**Mini quiz**
1. Which chart suits an ordered time series?
2. Why do bar charts generally start at zero?
3. How can a chart hide uncertainty or sample-size differences?

## 13. Production-oriented worked lab: create a reusable chart safely

A plotting function should make its assumptions visible and define who owns the figure's lifecycle. This example saves the artifact and closes the figure because it owns the complete save operation. If callers need further customization, use a separate API that returns the figure and clearly assigns responsibility for closing it.

~~~python
from pathlib import Path

import matplotlib.pyplot as plt


def save_monthly_revenue(
    months: list[str],
    revenue: list[float],
    destination: Path,
) -> None:
    if len(months) != len(revenue):
        raise ValueError("months and revenue must have equal lengths")
    if not months:
        raise ValueError("at least one month is required")

    fig, ax = plt.subplots()
    try:
        ax.plot(months, revenue, marker="o")
        ax.set(
            title="Monthly revenue",
            xlabel="Month",
            ylabel="Revenue (USD)",
        )
        ax.grid(axis="y", alpha=0.3)
        fig.tight_layout()
        fig.savefig(destination, dpi=150)
    finally:
        plt.close(fig)
~~~

Execution walkthrough:
1. Path makes the output destination explicit and lets the caller choose where artifacts belong.
2. The length check prevents silently pairing a month with the wrong value.
3. The empty-input check avoids producing an uninformative blank chart.
4. subplots creates a Figure and its Axes; plotting operations are applied to that Axes.
5. Labels include the unit, so the y-values have a clear meaning.
6. savefig writes the artifact; close runs even if rendering or saving raises an exception.
7. The function has no hidden global output path and is suitable for a report-generation pipeline.

For production reports, also validate that values are finite, record the data source and time window, and test the generated file's existence and nonzero size. If months are not chronological, sort or validate their order before plotting. Keep chart tests focused on inputs and output artifacts rather than brittle pixel-by-pixel comparisons.

