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



## 14. The visualization pipeline: question to artifact

A reliable chart is the final stage of a data pipeline, not a substitute for data reasoning:

```text
Question
   |
   v
Define population, unit, and time window
   |
   v
Validate and transform data
   |
   v
Choose visual encoding and chart type
   |
   v
Render, label, and annotate
   |
   v
Review for accuracy and accessibility
   |
   v
Export with source and reproducible code
```

Keep transformations separate from rendering. For example, a function that calculates monthly totals can be tested without importing Matplotlib. A plotting function then receives the already-validated result. This separation makes it easier to discover whether a surprising chart comes from incorrect aggregation or from visual encoding.

Before plotting, answer:
- What does one row represent?
- What population is included or excluded?
- What is the unit of each measure?
- Are missing values absent observations, unknown values, or true zeros?
- Is the time zone and interval boundary explicit?
- Are comparisons based on equal denominators?

A percentage without its denominator can be misleading. A monthly average can hide a partial month. A daily series can contain gaps that a connected line visually disguises.

## 15. Matplotlib internals: Figure, Axes, Artist, and rendering

The Figure owns one or more Axes. Each Axes owns its Axis objects and many Artists. A line, marker, patch, tick label, title, and legend are Artists. The object graph is conceptually:

```text
Figure
  |
  +-- Axes
        |
        +-- XAxis / YAxis
        +-- Line2D Artist
        +-- Text Artists (title, labels)
        +-- Patch Artists (bars, background)
        +-- Legend Artist
```

`plt.subplots()` constructs the Figure and Axes. Calls such as `ax.plot()` create Artists and attach them to the Axes. Drawing is generally deferred until a display or save operation asks the backend to render the Figure. The backend translates the artist tree into pixels or vector instructions for a target such as PNG, SVG, or PDF.

This explains why a script can build a chart without immediately displaying it. In a notebook, an interactive backend may display the last Figure automatically. In a server or CI environment, a non-interactive backend is commonly used to render files without a desktop window.

Prefer the object-oriented interface:

```python
fig, ax = plt.subplots()
ax.plot([1, 2, 3], [2, 5, 4])
fig.savefig("chart.png")
plt.close(fig)
```

The stateful `pyplot` interface is convenient for quick exploration, but implicit “current figure/current axes” state can make larger scripts harder to reason about. In reusable functions, pass or create explicit Figure/Axes objects.

## 16. Matplotlib execution and resource lifetime

1. Python imports pyplot and resolves its plotting functions.
2. `subplots` creates a Figure and an Axes associated with the selected backend.
3. Plotting methods create Artist objects and attach them to the Axes.
4. Labels, limits, ticks, legends, and layout are configured.
5. `savefig` requests a draw and asks the backend to write the chosen format.
6. `close(fig)` unregisters the Figure from pyplot's manager.

A Figure can retain arrays and Artist objects. In a long-running process, repeatedly creating Figures without closing them can retain memory and trigger “too many open figures” warnings. Close Figures you own after saving. If returning a Figure to a caller, document that the caller owns its lifecycle.

## 17. Plotly: declarative figures and browser interaction

Plotly figures describe data traces and layout. Plotly Express offers concise high-level functions; graph objects expose lower-level trace and layout controls. Both create a Figure specification that can be rendered in a notebook or browser.

```python
import plotly.express as px

fig = px.scatter(
    data_frame=orders,
    x="quantity",
    y="revenue",
    color="region",
    hover_data=["order_id"],
    title="Order revenue by quantity",
)
fig.update_layout(xaxis_title="Quantity (items)", yaxis_title="Revenue (USD)")
fig.show()
```

The call to `px.scatter` maps columns to visual channels and returns a Figure. `update_layout` sets descriptive axis titles. `show` delegates display to the available renderer; it does not mean that Python itself is drawing pixels in the browser. For a static export, Plotly can write HTML or image formats; static image export may require an additional rendering dependency.

Interactive hover details are useful, but do not hide essential context exclusively in hover text. A static export or screen reader may not expose it. Provide visible labels, a meaningful initial view, and a textual summary.

Use Plotly when interaction materially helps users explore a dataset. Use Matplotlib when a static report, fine-grained publication layout, or lightweight image output is the goal. Avoid adding interactivity merely because it is available.

## 18. Chart selection as a mapping from question to marks

| Analytical question | Useful chart | Main caution |
|---|---|---|
| Compare categories | Sorted bar chart | Start magnitude bars at zero |
| Trend over ordered time | Line chart | Preserve gaps and time ordering |
| Relationship between numeric variables | Scatter plot | Overplotting can hide density |
| Distribution and outliers | Histogram, box plot, violin plot | Bin width and sample size matter |
| Compare distributions across groups | Faceted histograms or box plots | Keep scales comparable |
| Composition across a few groups | Stacked bar | Hard to compare interior segments |
| Two-dimensional intensity | Heatmap | Explain color scale and missing cells |

The chart type follows the analytical question and data type. A line connecting unrelated categories implies continuity that does not exist. A histogram depends on bin edges; changing the bin width can change the apparent shape. A box plot summarizes a distribution but hides individual observations and multimodality.

For scatter plots with many overlapping points, consider transparency, smaller markers, hexbin aggregation, or a density plot. State when points have been sampled or aggregated.

## 19. Scales, axes, and annotations

A scale maps data values to visual positions. Linear scales preserve additive distances. Logarithmic scales are useful for multiplicative ranges spanning orders of magnitude, but cannot directly represent zero or negative values. Explain a log scale clearly; readers may otherwise misread equal visual distances as equal absolute changes.

Set axis limits only for a defensible reason. For small multiples, use consistent limits when direct comparison is intended. If panels use different limits, make that difference explicit. Tick labels should be concise, legible, and formatted with units or appropriate precision.

Annotations should explain meaningful events, thresholds, or caveats—not compete with the data. Include a legend only when it helps decode multiple series; direct labels can be clearer for a small number of lines.

## 20. Accessibility and publication quality

- Use adequate text size and contrast.
- Choose color palettes that remain distinguishable for common color-vision deficiencies.
- Never encode an important distinction by color alone; use marker shape, line style, labels, or ordering too.
- Use descriptive titles, axis labels, units, and captions.
- Provide a short textual takeaway or table when the chart is important to a decision.
- Avoid unnecessary 3D effects, visual clutter, and decorative gradients.
- Check the chart at the size where it will actually be read.

A legend such as “blue = group A” is not enough if the chart is printed in grayscale. A good figure remains interpretable when color is unavailable.

## 21. Reproducibility, export, and testing

Record the source, extraction date, filters, aggregation logic, and units. Fix random seeds when random sampling or jitter is part of the chart, while remembering that a seed does not guarantee identical rendering across library versions and platforms. Pin dependencies for reproducible environments when the output is operationally important.

Choose output format based on use:
- PNG: widely supported raster output.
- SVG: scalable vector output for web and many design workflows.
- PDF: vector-friendly report and print output.
- HTML: interactive Plotly output; treat embedded content as an artifact with security implications.

Test data transformations directly with ordinary unit tests. For plotting functions, test validation behavior and that the expected artifact is created and non-empty. Pixel-perfect image snapshots can be brittle across fonts, backends, operating systems, and library versions. Use visual regression only with a controlled rendering environment and review diffs rather than treating every pixel change as a semantic failure.

## 22. Performance and large datasets

Rendering cost depends on the number of points, Artists, text labels, and output resolution. A chart with hundreds of thousands of individual markers may be slow and visually unreadable even if the machine can render it.

Improve performance without distorting the message:
- Aggregate to the resolution of the question (for example, hourly totals for a multi-year trend).
- Downsample time series while preserving spikes or extrema.
- Use rasterization for dense layers in vector exports where appropriate.
- Reduce redundant Artists and expensive annotations.
- Avoid repeatedly rebuilding an unchanged Figure in an interactive application.
- Benchmark the complete transformation-and-rendering path.

Do not silently drop outliers or observations to make rendering faster. Document sampling and preserve a way to inspect the underlying data.

## 23. Notebooks, scripts, dashboards, and deployment

Notebooks are excellent for exploration and communicating an analysis narrative. Scripts are useful for repeatable report generation and scheduled jobs. Dashboards are appropriate when users need recurring interaction with refreshed data.

Keep the computation layer independent of the display layer. A dashboard should not run an expensive database query on every hover event. Cache or pre-aggregate where appropriate, define refresh behavior, and display when data was last updated.

Treat uploaded data, labels, and HTML as untrusted. Do not interpolate untrusted values into raw HTML or JavaScript. Avoid exposing secrets or private records in hover text, exported files, logs, or publicly hosted dashboards.

## 24. Memory and execution trace

A plotting call usually stores references to data in Artist-related structures and Figure/Axes objects; the backend later traverses these objects during rendering. Exact copying behavior depends on the library, data type, and operation—do not assume every plotting call copies all input arrays or that it never copies.

```text
months list ----+
                +--> Line2D Artist ----+
revenue list ---+                      |
                                       v
                                  Axes object
                                       |
                                       v
                                  Figure object
                                       |
                                       v
                              backend renders PNG
```

The names `fig` and `ax` are references to Python objects, not the objects themselves. Closing a Figure removes it from pyplot's manager; it does not invalidate every other Python reference to that object. Resource ownership still matters in notebooks and long-running services.

## 25. Practice progression

1. **Beginner:** create a labeled line chart and save it.
2. **Easy:** compare category totals with a sorted horizontal bar chart.
3. **Intermediate:** create a histogram and explain how bin width changes interpretation.
4. **Advanced:** build a two-panel figure with shared scales and uncertainty intervals.
5. **Interview:** critique a chart with a truncated axis, missing denominator, and misleading color encoding.
6. **Real-world project:** generate a reproducible monthly KPI report with data validation, Matplotlib static output, and an optional Plotly interactive companion.

## 26. Interview prompts, flashcards, and mini quiz

**Interview prompts**
- Explain the Figure/Axes/Axis/Artist relationship.
- Why is the object-oriented Matplotlib API preferable in reusable code?
- What happens between calling `ax.plot` and writing a PNG?
- When is a logarithmic scale appropriate, and what can it not show?
- How would you test a chart without relying on brittle pixel comparisons?
- How would you handle one million points in a time-series visualization?

**Flashcards**
- Q: What owns Axes in Matplotlib? A: A Figure.
- Q: What is an Artist? A: A visible element managed by a Figure/Axes, such as a line, text, or patch.
- Q: What does a backend do? A: Renders a Figure for a display or output format.
- Q: Why close Figures in batch jobs? A: To release pyplot's manager references and avoid retaining many open Figures.
- Q: What is overplotting? A: Overlapping marks that conceal the density or structure of observations.

**Mini quiz**
1. A bar chart compares five category totals. What baseline is normally appropriate, and why?
2. You have a multi-year daily series with millions of points. What should you investigate before rendering every point?
3. Why should transformation tests be separate from visual rendering tests?
4. What is the difference between Plotly Express and graph objects?
5. Why is color alone an insufficient accessibility strategy?

## 27. Challenge: build a decision-ready visualization report

Use a dataset with at least one time variable, one category, and two numeric measures. Write a report that:
- States one concrete decision question and the population/time window.
- Validates missing values, duplicates, units, and denominators.
- Uses a line chart, a sorted bar chart, and a distribution or relationship chart.
- Includes a sample size and uncertainty/caveat where relevant.
- Uses readable labels, accessible encodings, and appropriate scales.
- Saves reproducible static artifacts and optionally one interactive HTML figure.
- Tests data transformations and output-file creation.
- Explains one chart design you rejected and why.

## Official documentation

- [Matplotlib quick start](https://matplotlib.org/stable/users/explain/quick_start.html)
- [Matplotlib backends](https://matplotlib.org/stable/users/explain/figure/backends.html)
- [Matplotlib Artist tutorial](https://matplotlib.org/stable/users/explain/artists/index.html)
- [Matplotlib API](https://matplotlib.org/stable/api/index.html)
- [Plotly Python getting started](https://plotly.com/python/getting-started/)
- [Plotly figure structure](https://plotly.com/python/figure-structure/)
- [Plotly accessibility guidance](https://plotly.com/python/accessibility/)
