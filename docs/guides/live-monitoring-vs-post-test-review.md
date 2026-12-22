---
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3 (ipykernel)
  language: python
  name: python3
---

# Live monitoring and post-test review

{.lead}
Live monitoring watches a test while it runs, so someone can act before it ends. Post-test review studies the recording afterward, to decide what the test showed. This guide covers how the two differ, what each needs from its data, and where software and AI assistance can help.

This guide is for test engineers and operators who watch tests from a console, and for the engineers who review the data afterward. It builds on [Alarms](alarms.md) and [Safety](safety.md).

{download}`Download this page as a notebook <live-monitoring-vs-post-test-review.md>` to run its code in JupyterLab. [Running the notebooks](notebooks/running.md) explains how to set it up.

## Two jobs, one stream of data

The same {gloss}`channels <channel>` feed both jobs. What differs is the question, who answers it, and how long they have:

| | Live monitoring | Post-test review |
| --- | --- | --- |
| Question | Is the test going as planned, right now? | What did the test show? |
| Who acts | An operator at the console, or the control software | An engineer or analyst, later |
| Time to act | Seconds to minutes | Hours to weeks |
| Data needed | The latest values, with little delay | The whole recording, with its context |
| Outcome | Continue, adjust, hold or abort | A result, a pass or fail, a design change |
| Cost of a miss | A damaged unit or a wasted test | A wrong conclusion |

A test lab needs both. Live monitoring protects the test in progress. Post-test review is where the test's value comes from.

## Live monitoring

### How much delay it tolerates

A live display is useful only if its delay is short compared with the time the operator has to act. Delay comes from each step between the sensor and the screen. [Network performance](network-performance.md#latency) covers the links, and [Telemetry ingestion](telemetry-ingestion.md#batching) shows how batching trades delay for fewer requests.

A display that reaches the operator through a network and a data store is for watching, not for control. Anything that has to act within a fixed time belongs in the control system. These guides keep "real-time" for that deterministic case, and call a low-delay display live.

### Alarm, trip or event

An {gloss}`alarm`, a {gloss}`trip` and an {gloss}`event` can all start from the same measurement. They differ in who responds:

| | Who responds | Belongs to |
| --- | --- | --- |
| Alarm | An operator, soon | Live monitoring |
| Trip | The control software, at once | The control system |
| Event | Someone reviewing the data later | Post-test review |

The alarm management standards define an alarm as an "audible and/or visible means of indicating to the operator" a condition "requiring a timely response". If the operator doesn't need to respond promptly, the condition shouldn't be an alarm.[^exida-primer] An event is the other end of the scale: it "is recorded in a database for review / analysis, but is not presented to the operator".[^exida-notifications]

So the first design question for live monitoring is which conditions deserve an alarm. An alarm limit also has to leave the operator time: alarm levels "should be set such that the operators have sufficient time to carry out their defined response".[^hse-alarm-mgmt] [Alarms, trips and events](alarms.md#alarms-trips-and-events) and [Alarm limits and trip limits](alarms.md#alarm-limits-and-trip-limits) cover both in depth.

### What needs a rated safety function

Live monitoring isn't protection. As [Alarms](alarms.md#alarms-trips-and-events) explains, an alarm protects nothing by itself: it works only if someone notices it, understands it and acts in time. Where the consequence of a late response is damage, use a trip. Where it's harm to people, use a rated safety function, as [Safety functions and the control system](safety.md#safety-functions-and-the-control-system) describes.

The same holds for any software in the monitoring path. Ordinary control software has no safety rating, as [Safety controllers](safety.md#safety-controllers) explains, and neither does a dashboard, a script or an AI assistant. None of them should be the thing that keeps a person safe.

## Post-test review

### What it needs

Review has time, so it trades speed for completeness:

- **The whole recording, as {gloss}`raw data`.** Review often looks for something nobody thought to watch live. [Downsampling for display](engineering-data.md#downsampling-for-display) explains why to keep raw values and reduce them only for charts.
- **The context.** Which unit, which configuration, which {gloss}`run`. [Data provenance](data-provenance.md) lists what to record.
- **The events from the test.** Each alarm, trip and operator note is a place to start looking.
- **Other runs to compare with.** A result means more beside the last ten.

### Checks that run on both sides

A limit can serve both jobs. Checked live, it's a candidate for an alarm. Checked afterward, it's a pass or fail criterion, or an event that marks where to look. Writing the limit once and applying it both ways keeps the two from disagreeing about what "out of range" means.

## Worked example: one limit, checked both ways

This example uses `auto.fsae_endurance_laps`, from this site's [sample data](../reference/sample-data/index.md): three consecutive laps of a Formula SAE car in an endurance event, recorded by the car's data logger at 100 Hz.[^fsae-data] The limit is on engine coolant temperature. Its value, 158 °F, is chosen for the example and isn't the car's real limit. The logger's column for the channel is `F88_ECT1_°F`: the channel's name, `F88_ECT1`, then its unit.

Write the limit once:

```{code-cell} ipython3
import pandas as pd

from learning.data.auto import fsae_endurance_laps

# Illustrative limit for this example, not a real spec.
EXAMPLE_LIMIT_F = 158.0


def over_limit(coolant_f):
    """The one definition of out of range, for a value or a whole column."""
    return coolant_f > EXAMPLE_LIMIT_F


# One file for each lap; the files download on first use
laps = {
    f"lap {path.stem.rpartition('_')[2]}": pd.read_csv(path, index_col="Lap_Time_s")
    for path in fsae_endurance_laps.paths.values()
}
```

Checked live, the limit sees one value at a time, in the order a console receives them. It raises an alarm each time the temperature goes over:

```{code-cell} ipython3
def monitor_live(samples):
    """Return the lap time of each alarm: each time the value goes over the limit."""
    alarms, active = [], False
    for time, value in samples.items():  # one sample at a time
        now = bool(over_limit(value))
        if now and not active:
            alarms.append(time)
        active = now
    return alarms


live = {name: monitor_live(lap["F88_ECT1_°F"]) for name, lap in laps.items()}
pd.DataFrame(
    {
        "Alarms": {name: len(alarms) for name, alarms in live.items()},
        "First alarm (s)": {
            name: f"{alarms[0]:.2f}" if alarms else "none"
            for name, alarms in live.items()
        },
    }
)
```

Checked afterward, the same function runs on each whole recording, and each stretch over the limit becomes an event:

```{code-cell} ipython3
rows = []
for name, lap in laps.items():
    coolant = lap["F88_ECT1_°F"]
    over = over_limit(coolant)
    starts = over & ~over.shift(fill_value=False)  # the first sample of each stretch
    rows.append(
        {
            "Run": name,
            "Events": int(starts.sum()),
            "Time over limit (s)": over.sum() / 100,  # 100 samples a second
            "Peak (°F)": coolant.max(),
            "Same as live": int(starts.sum()) == len(live[name]),
        }
    )
pd.DataFrame(rows).set_index("Run").round(1)
```

Lap 3 never reaches the limit. Lap 4 crosses it once, in the last second of the lap. On lap 5 the temperature sits near the limit, over it for 50.6 s in all, and crosses it 27 times.

Live, that's 27 alarms in one lap for one condition, the chattering that [Fixing nuisance alarms](alarms.md#fixing-nuisance-alarms) covers. Afterward, the same 27 crossings are events, and a reviewer can read them as one finding: the coolant ran near 158 °F for most of lap 5. The two views agree on every crossing because they share one definition.

## Where software and AI assistance help

Analysis software, including AI assistants that can query a data store, can take on some of the work in each job. Treat the list below as general capabilities, not measured results. How well any tool does them depends on the tool and the data, so check its output as you would a new colleague's.

| | Assistance can help with | A person still decides |
| --- | --- | --- |
| Live monitoring | Bringing up the right display, and comparing the current run with earlier ones | Whether to continue, hold or abort |
| Post-test review | Finding the runs and channels a question needs, drafting queries and plots, and summarizing events | What the test showed, and what to change |

Assistance fits post-test review more easily than live monitoring. Review has time to check an answer before acting on it. A console operator with seconds to respond doesn't.

Three limits apply to both:

- **An assistant's answer is a draft.** Trace each number back to the channels and the run it came from before it goes in a report.
- **It can only use what's recorded.** Missing units, unnamed channels and unmarked runs limit an assistant the same way they limit a new engineer. [Self-serve telemetry access](self-serve-telemetry-access.md) covers what makes data usable without help.
- **It isn't an alarm system or a safety function.** Don't put an assistant between a measurement and the response to it.

## Where this fits in Nominal

In Nominal, a workbook can show data live while it streams into an asset or run.[^nominal-workbooks] A check evaluates channels against a condition and creates an event wherever the condition holds, and checks can be performed live or as a post-test analysis step.[^nominal-checks] A streaming checklist evaluates a published checklist against an asset's live data, and when a check fails, it can create an event and notify an integration such as Slack.[^nominal-streaming-checklists]

- [Live monitoring during a test](https://docs.nominal.io/platform/data-model/paradigms/stories/on-console/), on watching a unit's channels from a console.
- [Post-test analysis](https://docs.nominal.io/platform/data-model/paradigms/stories/post-test/), on pulling data after a run and analyzing it.
- [Automated pass/fail checks](https://docs.nominal.io/platform/data-model/paradigms/stories/automated-checks/), on checking each test against its limits.
- [Intro to Nominal MCP](https://docs.nominal.io/quickstart/mcp/), for connecting an AI agent to Nominal.
- [nominal.io](https://nominal.io), the product site.

## Further reading

- exida, [Alarm Management Primer](https://www.exida.com/Alarm-Management/Alarm-Management-Primer), on what an alarm is.
- HSE, [Alarm management](https://www.hse.gov.uk/humanfactors/topics/alarm-management.htm), on setting limits an operator can respond to.

## Related guides

- [Alarms](alarms.md), on what deserves an alarm, and alarm fatigue.
- [Safety](safety.md), on what sets a safety function apart from ordinary control.
- [Telemetry ingestion](telemetry-ingestion.md), on the path from a source to a store.

## References

[^exida-primer]: exida, ["Alarm Management Primer"](https://www.exida.com/Alarm-Management/Alarm-Management-Primer). Retrieved 2026-12-03.
[^exida-notifications]: T. Stauffer, exida, ["When is an Alarm not an Alarm?"](https://www.exida.com/Blog/when-is-an-alarm-not-an-alarm), 2019-07-18. Retrieved 2026-12-03.
[^hse-alarm-mgmt]: HSE, ["Alarm management"](https://www.hse.gov.uk/humanfactors/topics/alarm-management.htm), human factors topic page. Retrieved 2026-12-03.
[^nominal-workbooks]: Nominal, ["Workbooks"](https://docs.nominal.io/platform/workbooks/), "Live workbooks". Retrieved 2026-12-03.
[^nominal-checks]: Nominal, ["Automated pass/fail checks"](https://docs.nominal.io/platform/data-model/paradigms/stories/automated-checks/). Retrieved 2026-12-03.
[^nominal-streaming-checklists]: Nominal, ["Trigger alerts on live data"](https://docs.nominal.io/python/guides/streaming/streaming-checklists/). Retrieved 2026-12-03.
[^fsae-data]: Nominal, ["UCONN_FSAE_2016_Endurance"](https://huggingface.co/datasets/nominal-io/UCONN_FSAE_2016_Endurance), Hugging Face dataset. Data from the University of Connecticut's 2016 Formula SAE car at FSAE Michigan, recorded on an AIM data logger. MIT license. Retrieved 2026-12-04.
