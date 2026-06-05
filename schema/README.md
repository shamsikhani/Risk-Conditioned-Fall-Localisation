# Expected Private Input Schema

The original RaceDayData runner-level table is not public. The public code expects a private input file with one row per runner start.

## Required or Recommended Columns

Identity columns are not required for the public modelling code. If present in a private file, they should not be committed.

Useful race columns:

- `DateMeeting`, `Date`, or `date`
- `RaceTime` or `race_time`
- `RaceCourseName`
- `RaceType`
- `Going`
- `RaceDistance`
- `FenceCount`
- `MeetRunners`
- `RaceRunners`
- `MaximumRunners`
- `TotalValue`
- `RacecourseTrackNHGradeID`

Useful horse/runner columns:

- `HorseAge`
- `AgeFirstRun`
- `HandicapRating`
- `FirstTimeOut`
- `DaysToPrevRun`
- `ObstableChange`
- `TrackObstacleRuns`
- `P2PRuns`
- `TrackGriefs`
- `P2PGriefs`
- `TrainerChange`
- `AvgWgt_lbs`
- `Weight_lbs`
- `WeightCarried_lbs`
- `HorseSex`
- `PreviousForm`

Useful rider columns:

- `RiderAge`
- `RiderWeightAllowance`
- `DayRides`
- `RidesPrevWeek`
- `CareerRides`
- `PrevGriefs`
- `RiderFalls`
- `JockeyType`

Market/context columns:

- `StartingPrice`
- `HandicapRatingQualifying`
- `RaceWorthOverX`
- `IsFestivalMeeting`
- `Pattern`
- `IsDefaultTrack`
- `IsEasyFixHurdles`
- `StarterRace`
- `StarterCat`

Outcome column:

- `Place\Grief`, `place_grief`, or a precomputed `target_fall`

The code defines `target_fall = 1` when the outcome is one of:

```text
fell, unseated rider, brought down, slipped up
```

## Leakage Columns

The following columns are excluded if present because they contain race-day or post-race outcome information:

```text
RaceFalls, MeetFalls, RacePUs, MeetPUs, SameDayFalls, FollowingForm, Falls
```

Do not publish private row-level inputs, row-level predictions, horse/rider names, race/video IDs, or timestamp queues.
