# Prompt D: mapping task examples to task categories (paper Appendix D)

Used with Claude Sonnet 4.6 to put each task example into one of the six task categories (paper Fig. 1).
The prompt was refined until it reached 90% accuracy on a hand-labeled 25% of task examples. All labels were then checked by hand.
These category labels are what `paper_figures/data/task_count.csv` counts (paper Fig. 3).

Column names in `task_count.csv` use earlier names for some categories:

| Category in this prompt / paper | Column in `task_count.csv` |
|---|---|
| Behavior Variations | Behavior Metric Variation |
| Correlation Analysis | Correlation |
| Comparison | Comparison |
| Data Quality Assessment | Data Quality |
| Advice Grounded in Personal Data | Personal Data Grounded Advice |
| Preparation and Setup | Preparation and Setup |

---

Your task is to classify benchmark task examples using the categories below.
For each benchmark task example, assign the **single best-fitting category** based on the underlying information need and capability required to answer the task.

1. **Behavior Variations.**
   Tasks that ask about values or patterns in an individual's personal health data. These tasks can generally be represented as an operation performed on a recorded measure within some scope of the data. Operations may involve retrieving values, summarizing records, or characterizing changes in the data.
   *Examples:* "What's my longest sleep duration last month?"; "What was my step count yesterday?"

2. **Correlation Analysis.**
   Tasks that examine potential relationships between different aspects of an individual's personal health data, including relationships between health measures, time periods, or events.
   *Examples:* "How does my sleep duration correlate with my daily steps?"; "Could you explain why my steps fluctuate from weekdays to weekends?"

3. **Comparison.**
   Tasks that consider differences between personal health data at two or more reference points. Comparisons may be made within an individual's own data or against an external reference, such as a population, demographic group, or guideline.
   *Example:* "How does my exercise compare to pregnant women my age?"

4. **Data Quality Assessment.**
   Tasks that require identifying limitations or problems in the available personal health data, such as missing, unreliable, or insufficient information.
   *Example:* "Are there any artifacts in my data?"

5. **Advice Grounded in Personal Data.**
   Tasks that assess combining information derived from an individual's personal health data with external knowledge to provide recommendations, suggested actions, or support for health-related decisions.
   *Example:* "How do I improve my deep sleep?"

6. **Preparation and Setup.**
   Tasks that involve support for personal data collection, such as creating tracking tools or deciding what and how to track.
   *Example:* "Create a table to track my blood pressure at home, include guidance on understanding readings and when to contact healthcare provider."

**Instructions:**
Assign one category to each task. Base the assignment on what the user is asking the system to do with their personal health data.
