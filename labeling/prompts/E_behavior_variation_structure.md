# Prompt E: labeling the structure of Behavior Variations tasks (paper Appendix E)

Used with Claude Sonnet 4.6 on benchmarks with more than 5,000 task examples, to label the operation, measure and scope of each Behavior Variations task.
The prompt was refined until it reached 85% accuracy on a hand-labeled 10% of task examples. All labels were then checked by hand.
The scope types found here decide which cells are `yes` in `paper_figures/data/scope_mapping.csv` (paper Fig. 4).

---

You are helping label benchmark task example categorized as **Behavior Variations**. Behavior Variation tasks ask about values or patterns in an individual's personal health data and can be represented as `([operation], [measure], [scope])`, where *operation* specifies what is done with the data, *measure* specifies the recorded attribute being analyzed, and *scope* specifies which records are included.

For each task example, identify its **operation**, **measure**, and **scope**, then assign the corresponding variation label based on the observed values of **operation** and **scope**.

**Operation** is one of:

- **aggregate**: performs an aggregation over a set of records, such as average, sum, count, minimum, or maximum.
- **value look up**: retrieves a specific value or set of values from one or more records.

**Measure** is the recorded value of an attribute of a behavior or state that the task asks about, such as sleep duration, step count, heart rate, workout speed, or blood glucose.

**Scope** specifies which records are included in the operation. Assign one of the following:

- **global**: no scope filter is specified.
- **time window**: records are restricted to a date or time range.
  *Example:* "in the last 7 days"
- **threshold**: records are restricted according to a condition on a measure. The threshold may be numeric, categorical, or dynamically derived from the data.
  *Examples:* "on days I slept more than 7 hours"; "on days when food_meal_labels = vegetables and fruits"; "Tell me about anomalies in my active zone minutes last month." In the last example, the scope includes a dynamically derived threshold used to identify statistical outliers.
- **ordinal**: records are restricted based on order or ranking.
  *Example:* "my last five runs"
- **event-relative**: records are restricted based on their temporal relationship to an event or activity, such as occurring during, before, after, or since the event.
  *Example:* "my heart rate during the Euro Cup"
- **time window + ordinal**
  *Example:* "What was the duration of my most recent run within the last 7 days?"
- **time window + threshold**
  *Example:* "How many days in the past week did I sleep for 329 minutes or less?"

Assign exactly one of the following labels:

- Variation ([aggregate], [measure]) globally
- Variation ([aggregate], [measure]) over time window
- Variation ([aggregate], [measure]) over threshold
- Variation ([aggregate], [measure]) over ordinal
- Variation ([aggregate], [measure]) over event-relative
- Variation ([aggregate], [measure]) over time window + ordinal
- Variation ([aggregate], [measure]) over time window + threshold
- Variation ([value look up], [measure]) globally
- Variation ([value look up], [measure]) over time window
- Variation ([value look up], [measure]) over threshold
- Variation ([value look up], [measure]) over ordinal
- Variation ([value look up], [measure]) over event-relative
- Variation ([value look up], [measure]) over time window + ordinal
- Variation ([value look up], [measure]) over time window + threshold

If a task cannot be mapped to any of the listed combinations of operation and scope, label it as **Couldn't map**.
